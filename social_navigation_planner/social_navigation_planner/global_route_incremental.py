"""Incremental global route planners with per-goal search state."""

import heapq
import itertools
import math
import random

from .global_route_grid import (
    INF, SearchDeadline, octile, theta_search,
)
from .global_route_methods import GLOBAL_ROUTE_SEED


class RepairSearch:
    """AD* OPEN/CLOSED/INCONS repair, also usable on a fixed sample graph."""

    def __init__(self, goal, heuristic):
        self.goal = goal
        self.heuristic = heuristic
        self.g = {}
        self.rhs = {goal: 0.}
        self.pending = {goal: None}
        self.closed = set()
        self.inconsistent = set()
        self.serial = itertools.count()
        self.queue = []

    def key(self, point):
        g, rhs = self.g.get(point, INF), self.rhs.get(point, INF)
        h = self.heuristic(point, self.start)
        return (rhs+self.epsilon*h, rhs) if rhs <= g else (g+h, g)

    def consistent(self, point):
        return math.isclose(self.g.get(point, INF), self.rhs.get(point, INF),
                            rel_tol=0., abs_tol=1e-9)

    def enqueue(self, point):
        key = self.key(point)
        serial = next(self.serial)
        self.pending[point] = serial
        heapq.heappush(self.queue, (key, serial, point))

    def rekey(self):
        points = self.pending.keys() | self.inconsistent
        self.pending.clear()
        self.inconsistent.clear()
        self.closed.clear()
        self.queue.clear()
        for point in sorted(points):
            self.enqueue(point)

    def update(self, point):
        if point != self.goal:
            self.rhs[point] = min((cost+self.g.get(p, INF) for p, cost in self.graph.steps(point)),
                                  default=INF)
        self.pending.pop(point, None)
        self.inconsistent.discard(point)
        if not self.consistent(point):
            if point in self.closed:
                self.inconsistent.add(point)
            else:
                self.enqueue(point)

    def minimum(self):
        while self.queue:
            key, serial, point = self.queue[0]
            if self.pending.get(point) == serial:
                return key
            heapq.heappop(self.queue)
        return INF, INF

    def extract(self):
        if not math.isfinite(self.g.get(self.start, INF)):
            return None
        path = [self.start]
        visited = {self.start}
        while path[-1] != self.goal:
            options = [(distance+self.g.get(q, INF), q) for q, distance in self.graph.steps(path[-1])]
            value, target = min(options, default=(INF, None))
            if not math.isfinite(value) or target in visited:
                return None
            visited.add(target)
            path.append(target)
        return path

    def plan(self, graph, start, changed, schedule, search):
        self.graph, self.start = graph, start
        self.epsilon = schedule[0]
        # Keep a valid frontier on interruption. All vertices picked for a
        # changed edge are enqueued before any budget check can interrupt repair.
        self.closed.clear()
        self.inconsistent.clear()
        for point in changed:
            self.update(point)
        best = None
        try:
            for epsilon in schedule:
                search.check()
                self.epsilon = epsilon
                self.rekey()
                while self.minimum() < self.key(start) or not self.consistent(start):
                    if not self.queue:
                        break
                    search.visit()
                    _, _, point = heapq.heappop(self.queue)
                    del self.pending[point]
                    rhs = self.rhs.get(point, INF)
                    if self.g.get(point, INF) > rhs:
                        self.g[point] = rhs
                        self.closed.add(point)
                    else:
                        self.g[point] = INF
                        self.update(point)
                    for predecessor in graph.adjacent(point):
                        self.update(predecessor)
                candidate = self.extract()
                if candidate is not None:
                    search.found()
                    if best is None or route_length(candidate) < route_length(best):
                        best = candidate
        except SearchDeadline:
            if best is None:
                raise
        finally:
            # Preserve INCONS between calls, including interrupted passes.
            self.pending.update(dict.fromkeys(self.inconsistent))
            self.inconsistent.clear()
        return best


def route_length(points):
    return math.fsum(math.dist(a, b) for a, b in zip(points, points[1:]))


class AnytimeGrid:
    def __init__(self, goal):
        self.engine = RepairSearch(goal, octile)
        self.previous = None

    def plan(self, grid, start, search):
        changed = set()
        if self.previous is not None:
            for index, (old, new) in enumerate(zip(self.previous, grid.blocked)):
                if old != new:
                    p = index % grid.width, index // grid.width
                    changed.add(p)
                    changed.update(grid.adjacent(p))
        self.previous = grid.blocked
        return self.engine.plan(grid, start, sorted(changed), (2.5, 1.5, 1.), search)


class IncrementalAnyAngle:
    """Reuse a Theta* suffix tree and invalidate blocked parent segments."""

    def __init__(self, goal):
        self.goal = goal
        self.previous = None
        self.costs = {goal: 0.}
        self.parents = {}

    def plan(self, grid, start, search):
        if grid.blocked == self.previous:
            costs, parents = self.costs, self.parents
        else:
            costs, parents = {self.goal: 0.}, {}
            children = {}
            for child, parent in self.parents.items():
                children.setdefault(parent, []).append(child)
            agenda = [self.goal]
            while agenda:
                search.check()
                parent = agenda.pop()
                for child in children.get(parent, ()):
                    if grid.visible(parent, child):
                        parents[child] = parent
                        costs[child] = costs[parent]+math.dist(parent, child)
                        agenda.append(child)
        path, self.costs, self.parents = theta_search(grid, self.goal, start, search, costs, parents)
        self.previous = grid.blocked
        return path[::-1] if path else None


class SampleGraph:
    def __init__(self, grid, start, goal, search):
        from scipy.spatial import cKDTree

        self.grid = grid
        rng = random.Random(GLOBAL_ROUTE_SEED)
        indices = rng.sample(range(grid.width*grid.height), min(2300, grid.width*grid.height))
        nodes = {(i % grid.width, i // grid.width) for i in indices}
        points = sorted(nodes | {start, goal})
        self.tree = cKDTree(points)
        self.points = points
        self.neighbors = {point: set() for point in points}
        _, nearest = self.tree.query(points, k=min(10, len(points)))
        for point, row in zip(points, nearest):
            search.check()
            for i in row[1:]:
                target = points[i]
                self.neighbors[point].add(target)
                self.neighbors[target].add(point)
        self.edges = {}

    def add_start(self, start):
        if start in self.neighbors:
            return ()
        _, nearest = self.tree.query(start, k=min(10, len(self.points)))
        targets = {self.points[i] for i in nearest}
        self.neighbors[start] = targets
        for point in targets:
            self.neighbors[point].add(start)
        return (start, *sorted(targets))

    def adjacent(self, point):
        return sorted(self.neighbors[point])

    def steps(self, point):
        for target in self.adjacent(point):
            key = (point, target) if point < target else (target, point)
            if key not in self.edges:
                self.edges[key] = self.grid.visible(point, target)
            if self.edges[key]:
                yield target, math.dist(point, target)


class SampleRepair:
    """RRT^X-style bounded sample graph with queue-based cost repair."""

    def __init__(self, goal):
        self.goal = goal
        self.graph = None
        self.engine = RepairSearch(goal, math.dist)

    def plan(self, grid, start, search):
        if self.graph is None or len(self.graph.neighbors) > len(self.graph.points)+128:
            self.graph = SampleGraph(grid, start, self.goal, search)
            self.engine = RepairSearch(self.goal, math.dist)
        graph = self.graph
        changed = set()
        if graph.grid.blocked != grid.blocked:
            edge_costs = {}
            for edge, was_clear in graph.edges.items():
                search.check()
                is_clear = edge_costs[edge] = grid.visible(*edge)
                if is_clear != was_clear:
                    changed.update(edge)
            graph.grid = grid
            graph.edges = edge_costs
        changed.update(graph.add_start(start))
        return self.engine.plan(graph, start, sorted(changed), (1.,), search)
