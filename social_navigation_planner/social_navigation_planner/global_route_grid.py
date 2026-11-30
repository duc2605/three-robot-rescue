"""Shared geometry and grid searches for the global route benchmark."""

from dataclasses import dataclass
import heapq
import itertools
import math
import time


INF = math.inf
DIAGONAL = math.sqrt(2.)
MOVES = (
    (-1, 0), (1, 0), (0, -1), (0, 1),
    (-1, -1), (-1, 1), (1, -1), (1, 1),
)


def octile(a, b):
    dx, dy = abs(a[0]-b[0]), abs(a[1]-b[1])
    return max(dx, dy)+(DIAGONAL-1.)*min(dx, dy)


@dataclass(frozen=True)
class Grid:
    width: int
    height: int
    blocked: tuple

    def inside(self, p):
        return 0 <= p[0] < self.width and 0 <= p[1] < self.height

    def free(self, p):
        return self.inside(p) and not self.blocked[p[1]*self.width+p[0]]

    def adjacent(self, p):
        x, y = p
        return (q for dx, dy in MOVES if self.inside(q := (x+dx, y+dy)))

    def steps(self, p):
        if not self.free(p):
            return
        x, y = p
        for dx, dy in MOVES:
            q = (x+dx, y+dy)
            if self.free(q) and (not (dx and dy) or (self.free((x+dx, y)) and self.free((x, y+dy)))):
                yield q, DIAGONAL if dx and dy else 1.

    def visible(self, a, b):
        """Traverse crossed cells and reject a diagonal through blocked corner flanks."""
        x, y = math.floor(a[0]+.5), math.floor(a[1]+.5)
        end = math.floor(b[0]+.5), math.floor(b[1]+.5)
        if not self.free((x, y)) or not self.free(end):
            return False
        dx, dy = b[0]-a[0], b[1]-a[1]
        sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        tx = (x+.5*sx-a[0])/dx if dx else INF
        ty = (y+.5*sy-a[1])/dy if dy else INF
        ix, iy = 1./abs(dx) if dx else INF, 1./abs(dy) if dy else INF
        while (x, y) != end:
            next_x = tx if x != end[0] else INF
            next_y = ty if y != end[1] else INF
            if abs(next_x-next_y) < 1e-10:
                if not self.free((x+sx, y)) or not self.free((x, y+sy)):
                    return False
                x, y, tx, ty = x+sx, y+sy, tx+ix, ty+iy
            elif next_x < next_y:
                x, tx = x+sx, tx+ix
            else:
                y, ty = y+sy, ty+iy
            if not self.free((x, y)):
                return False
        return True


def route_from_parents(parents, goal):
    path = [goal]
    while path[-1] in parents:
        path.append(parents[path[-1]])
    return path[::-1]


class SearchDeadline(Exception):
    pass


@dataclass
class Search:
    deadline: float
    expanded: int = 0
    first_solution_ms: float | None = None
    started: float = 0.

    def check(self):
        if time.perf_counter() >= self.deadline:
            raise SearchDeadline

    def visit(self):
        self.check()
        self.expanded += 1

    def found(self):
        if self.first_solution_ms is None:
            self.first_solution_ms = (time.perf_counter()-self.started)*1000.


def best_first(start, goal, steps, heuristic, search):
    costs, parents = {start: 0.}, {}
    queue = [(heuristic(start), 0., start)]
    while queue:
        search.check()
        _, cost, point = heapq.heappop(queue)
        if cost != costs[point]:
            continue
        search.visit()
        if point == goal:
            search.found()
            return route_from_parents(parents, point)
        for target, distance in steps(point, parents.get(point)):
            new_cost = cost+distance
            if new_cost < costs.get(target, INF)-1e-9:
                costs[target], parents[target] = new_cost, point
                heapq.heappush(queue, (new_cost+heuristic(target), new_cost, target))
    return None


def theta_search(grid, root, goal, search, costs=None, parents=None):
    """Basic Theta* with optional valid upper bounds from a previous search."""
    costs = {root: 0.} if costs is None else costs.copy()
    parents = {} if parents is None else parents.copy()
    queue = [(cost+math.dist(p, goal), cost, p) for p, cost in costs.items()]
    heapq.heapify(queue)
    while queue:
        search.check()
        _, cost, point = heapq.heappop(queue)
        if cost != costs.get(point):
            continue
        search.visit()
        if point == goal:
            search.found()
            return route_from_parents(parents, goal), costs, parents
        parent = parents.get(point, point)
        for target, distance in grid.steps(point):
            source, candidate = point, cost+distance
            if parent != point and grid.visible(parent, target):
                candidate_alt = costs[parent]+math.dist(parent, target)
                if candidate_alt <= candidate+1e-10:
                    source, candidate = parent, candidate_alt
            if candidate < costs.get(target, INF)-1e-9:
                costs[target], parents[target] = candidate, source
                heapq.heappush(queue, (candidate+math.dist(target, goal), candidate, target))
    return None, costs, parents


def jump_point_search(grid, start, goal, search):
    """JPS with forced neighbors for diagonals that cannot cut corners."""
    def jump(origin, dx, dy):
        x, y = origin
        while grid.free((x+dx, y+dy)):
            search.check()
            if dx and dy and not (grid.free((x+dx, y)) and grid.free((x, y+dy))):
                break
            x, y = x+dx, y+dy
            if (x, y) == goal:
                return x, y
            if dx and dy:
                if jump((x, y), dx, 0) is not None or jump((x, y), 0, dy) is not None:
                    return x, y
            elif any(grid.free((x+side*dy, y+side*dx))
                     and not grid.free((x-dx+side*dy, y-dy+side*dx)) for side in (-1, 1)):
                return x, y
        return None

    def steps(point, parent):
        if parent is None:
            directions = MOVES
        else:
            dx = (point[0] > parent[0])-(point[0] < parent[0])
            dy = (point[1] > parent[1])-(point[1] < parent[1])
            if dx and dy:
                directions = ((dx, 0), (0, dy), (dx, dy))
            elif dx:
                directions = ((dx, 0), (0, -1), (0, 1), (dx, -1), (dx, 1))
            else:
                directions = ((0, dy), (-1, 0), (1, 0), (-1, dy), (1, dy))
        for dx, dy in directions:
            target = jump(point, dx, dy)
            if target is not None:
                yield target, octile(point, target)

    return best_first(start, goal, steps, lambda p: octile(p, goal), search)


def multi_heuristic(grid, start, goal, search):
    """Shared-state MHA* with an octile anchor and two guidance queues."""
    w1, w2 = 1.25, 1.2
    costs, parents = {start: 0.}, {}
    queues = ([], [], [])
    closed = (set(), set())

    def keys(p):
        base = octile(p, goal)
        x, y = p
        walls = sum(not grid.free((x+dx, y+dy)) for dx, dy in MOVES)
        return (w1*base, w1*(base+.75*walls), w1*1.8*math.dist(p, goal))

    def insert(p, cost):
        values = keys(p)
        for index, queue in enumerate(queues):
            if (index == 0 or values[index]+cost <= w2*(values[0]+cost)) and p not in closed[bool(index)]:
                heapq.heappush(queue, (values[index]+cost, cost, p))

    def minimum(index):
        queue = queues[index]
        while queue:
            key, cost, p = queue[0]
            if cost == costs.get(p) and p not in closed[bool(index)]:
                return key
            heapq.heappop(queue)
        return INF

    insert(start, 0.)
    indexes = itertools.cycle((1, 2))
    while math.isfinite(anchor := minimum(0)):
        search.visit()
        index = next(indexes)
        limit = minimum(index)
        if limit > w2*anchor:
            index, limit = 0, anchor
        if costs.get(goal, INF) <= limit:
            search.found()
            return route_from_parents(parents, goal)
        _, cost, point = heapq.heappop(queues[index])
        closed[bool(index)].add(point)
        for target, distance in grid.steps(point):
            if cost+distance < costs.get(target, INF)-1e-9:
                costs[target], parents[target] = cost+distance, point
                insert(target, cost+distance)
    return None


def safe_interval_path(grid, start, goal, search, intervals=None):
    """SIPP states are a cell and one of its safe time intervals.

    Intervals use cell travel time at unit speed. Both benchmark scenes are
    static snapshots, so their free cells use the unbounded default interval.
    """
    intervals = {} if intervals is None else intervals
    always = ((0., INF),)

    def slots(point):
        return intervals.get(point, always)

    opening = next((i for i, (lo, hi) in enumerate(slots(start)) if lo <= 0. < hi), None)
    if opening is None:
        return None
    initial = start, opening
    arrivals, parents = {initial: 0.}, {}
    queue = [(octile(start, goal), 0., initial)]
    while queue:
        search.check()
        _, arrived, state = heapq.heappop(queue)
        if arrived != arrivals[state]:
            continue
        search.visit()
        point, index = state
        if point == goal:
            search.found()
            return [cell for cell, _ in route_from_parents(parents, state)]
        _, end = slots(point)[index]
        for target, travel in grid.steps(point):
            for i, (lo, hi) in enumerate(slots(target)):
                departure = max(arrived, lo-travel)
                reaches = departure+travel
                next_state = target, i
                if departure < end and reaches < hi and reaches < arrivals.get(next_state, INF):
                    arrivals[next_state], parents[next_state] = reaches, state
                    heapq.heappush(queue, (reaches+octile(target, goal), reaches, next_state))
    return None
