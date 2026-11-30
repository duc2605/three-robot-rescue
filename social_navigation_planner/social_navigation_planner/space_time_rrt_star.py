"""Bounded, forward space-time RRT* escape guide for the existing local MPC.

Project adaptation, not the bidirectional ST-RRT* algorithm from ICRA 2022.
Nodes retain their arrival times during rewiring, so previously checked edges
and obstacle predictions remain valid. MPC checks its own timed rollout again.
"""
from dataclasses import dataclass, field
import math
import random
import time

from .local_escape import EscapePlan


@dataclass
class _Node:
    point: tuple
    arrival: float
    parent: int | None
    cost: float
    children: set = field(default_factory=set)


def plan_escape_rrt_star(pose, now, max_speed, edge_safe, holding_safe,
                         max_expansions=1200, deadline=None, escape_angles=None,
                         goal_score=None, prefer_rear=False, rng=None, stats=None):
    """Same goal lattice, 0.8-m disk and 3-s horizon as the A* comparison.

    Sampling is continuous in x/y/time. All edges, including waits, are checked
    in <=0.3-s/0.08-m pieces. Cost is path length + 0.15 * arrival time.
    Endpoint preference is applied before this cost, as in the existing escape
    policy. Runtime and iteration limits make this an experimental anytime
    planner; no finite-budget optimality or success guarantee is asserted.
    """
    started = time.perf_counter()
    report = stats if stats is not None else {}
    report.update(samples=0, nodes=1, edge_checks=0, rewires=0,
                  status='no_plan', elapsed_ms=0.)
    if not math.isfinite(max_speed) or max_speed <= 0:
        report['status'] = 'invalid_speed'
        return None
    generator = rng if rng is not None else random.Random(0)
    origin = tuple(pose[:2])
    horizon, radius, cell, tick = 3., .8, .08, .3
    directions = escape_angles or [
        ('rear', pose[2] + math.pi), ('left', pose[2] + math.pi / 2),
        ('right', pose[2] - math.pi / 2)]
    goals = {}
    for side, angle in directions:
        for distance in (.56, .72):
            key = (round(distance * math.cos(angle) / cell),
                   round(distance * math.sin(angle) / cell))
            goals[key] = side
    endpoints = [(side, (origin[0] + key[0] * cell, origin[1] + key[1] * cell))
                 for key, side in goals.items()]
    endpoints.sort(key=lambda item: item[0] != 'rear' if prefer_rear else item[0] == 'rear')
    nodes = [_Node(origin, 0., None, 0.)]
    solutions = []

    def expired():
        return deadline is not None and time.perf_counter() >= deadline

    def edge_free(a, ta, b, tb):
        distance = math.dist(a, b)
        if tb <= ta or distance > max_speed * (tb - ta) + 1e-9:
            return False
        pieces = max(1, math.ceil((tb - ta) / tick), math.ceil(distance / cell))
        previous = a
        for k in range(1, pieces + 1):
            if expired():
                return False
            point = tuple(a[j] + (b[j] - a[j]) * k / pieces for j in (0, 1))
            report['edge_checks'] += 1
            if not edge_safe(previous, point, now + ta + (tb - ta) * (k - 1) / pieces,
                             now + ta + (tb - ta) * k / pieces):
                return False
            previous = point
        return True

    def connect_goal(parent, side, point):
        node = nodes[parent]
        duration = max(tick, math.ceil(math.dist(node.point, point) / (max_speed * tick) - 1e-9) * tick)
        arrival = node.arrival + duration
        if arrival > horizon + 1e-9 or expired():
            return
        if (edge_free(node.point, node.arrival, point, arrival) and not expired()
                and holding_safe(point, now + arrival, now + arrival + .6)):
            solutions.append((parent, side, point, arrival))

    def finish():
        report['nodes'] = len(nodes)
        report['elapsed_ms'] = (time.perf_counter() - started) * 1000.
        if not solutions:
            report['status'] = 'deadline' if expired() else 'no_plan'
            return None
        def rank(solution):
            parent, _, point, arrival = solution
            path_cost = nodes[parent].cost + math.dist(nodes[parent].point, point)
            path_cost += .15 * (arrival - nodes[parent].arrival)
            preference = goal_score(point) if goal_score is not None else 0.
            return preference, path_cost, arrival
        parent, side, point, arrival = min(solutions, key=rank)
        chain, times = [point], [arrival]
        while parent is not None:
            node = nodes[parent]
            chain.append(node.point)
            times.append(node.arrival)
            parent = node.parent
        chain.reverse()
        times.reverse()
        # Existing EscapePlan.heading uses a two-point lookahead. Keep the
        # spatial sampling comparable with the A* guide before passing to MPC.
        points, arrivals = [chain[0]], [times[0]]
        for a, b, ta, tb in zip(chain, chain[1:], times, times[1:]):
            pieces = max(1, math.ceil(math.dist(a, b) / cell))
            for k in range(1, pieces + 1):
                points.append(tuple(a[j] + (b[j] - a[j]) * k / pieces for j in (0, 1)))
                arrivals.append(now + ta + (tb - ta) * k / pieces)
        arrivals[0] = now + times[0]
        report['status'] = 'direct' if len(nodes) == 1 else 'tree'
        report['arrival_seconds'] = arrival
        report['path_length_m'] = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        return EscapePlan(side, point, tuple(points), now, tuple(arrivals))

    # Apply the same inexpensive straight-connector shortcut as the A* backend.
    for side, point in endpoints:
        connect_goal(0, side, point)
    if solutions or expired():
        return finish()

    for _ in range(max_expansions):
        if expired():
            break
        report['samples'] += 1
        if generator.random() < .3:
            _, target = generator.choice(endpoints)
        else:
            angle = generator.uniform(-math.pi, math.pi)
            distance = radius * math.sqrt(generator.random())
            target = (origin[0] + distance * math.cos(angle), origin[1] + distance * math.sin(angle))
        earliest = math.dist(origin, target) / max_speed
        if earliest >= horizon:
            continue
        target_time = generator.uniform(earliest, horizon)
        parents = [i for i, node in enumerate(nodes)
                   if target_time > node.arrival + 1e-6
                   and math.dist(node.point, target) <= max_speed * (target_time - node.arrival) + 1e-9]
        if not parents:
            continue
        nearest = min(parents, key=lambda i: math.dist(nodes[i].point, target)
                      + max_speed * (target_time - nodes[i].arrival))
        node = nodes[nearest]
        distance = math.dist(node.point, target)
        fraction = min(1., .16 / max(distance, 1e-9), .6 / (target_time - node.arrival))
        point = tuple(node.point[j] + fraction * (target[j] - node.point[j]) for j in (0, 1))
        arrival = node.arrival + fraction * (target_time - node.arrival)
        # Shrinking RRT* neighbourhood in the three-dimensional space-time metric.
        neighbour_radius = min(.4, max(.16, .8 * (math.log(len(nodes) + 1) / len(nodes)) ** (1. / 3.)))
        neighbours = [i for i, other in enumerate(nodes)
                      if math.hypot(math.dist(other.point, point),
                                    max_speed * (other.arrival - arrival)) <= neighbour_radius]
        if nearest not in neighbours:
            neighbours.append(nearest)
        options = sorted((nodes[i].cost + math.dist(nodes[i].point, point)
                          + .15 * (arrival - nodes[i].arrival), i)
                         for i in neighbours if nodes[i].arrival < arrival - 1e-6)
        parent = None
        for cost, i in options:
            if edge_free(nodes[i].point, nodes[i].arrival, point, arrival):
                parent = i
                break
        if parent is None:
            continue
        index = len(nodes)
        nodes.append(_Node(point, arrival, parent, cost))
        nodes[parent].children.add(index)
        for i in neighbours:
            other = nodes[i]
            new_cost = cost + math.dist(point, other.point) + .15 * (other.arrival - arrival)
            if (other.arrival <= arrival + 1e-6 or new_cost >= other.cost - 1e-9
                    or not edge_free(point, arrival, other.point, other.arrival)):
                continue
            nodes[other.parent].children.remove(i)
            other.parent = index
            nodes[index].children.add(i)
            delta = new_cost - other.cost
            stack = [i]
            while stack:
                child = stack.pop()
                nodes[child].cost += delta
                stack.extend(nodes[child].children)
            report['rewires'] += 1
        for side, goal in endpoints:
            if math.dist(point, goal) <= .32:
                connect_goal(index, side, goal)
    return finish()
