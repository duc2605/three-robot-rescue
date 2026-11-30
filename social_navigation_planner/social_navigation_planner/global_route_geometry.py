"""Any-angle intervals, interpolated fields and convex-corridor planning."""

from collections import defaultdict
import heapq
import itertools
import math

from .global_route_grid import INF, SearchDeadline, best_first
from .global_route_incremental import route_length


def row_intervals(grid, search):
    for y in range(grid.height):
        search.check()
        x = 0
        while x < grid.width:
            if not grid.free((x, y)):
                x += 1
                continue
            left = x
            x += 1
            while x < grid.width and grid.free((x, y)):
                x += 1
            yield y, left, x-1


def interval_visibility(grid, start, goal, search):
    """Anya-inspired row intervals with obstacle-corner turning candidates."""
    turns = []
    for y, lo, hi in row_intervals(grid, search):
        for x, side in ((lo, 1), (hi, -1)):
            for dy in (-1, 1):
                # A convex obstacle corner is between two adjacent rows.
                # Enumerate the free centers next to the corner's free wedge.
                if grid.free((x, y+dy)) and grid.free((x-side, y+dy)):
                    turns.extend(((x, y), (x, y+dy), (x-side, y+dy)))
    candidates = sorted(set(turns) | {goal})
    by_row = defaultdict(list)
    for point in candidates:
        by_row[point[1]].append(point)
    visible = {}

    def steps(point, _):
        for row in by_row.values():
            search.check()
            for target in row:
                if target == point:
                    continue
                edge = (point, target) if point < target else (target, point)
                clear = visible.get(edge)
                if clear is None:
                    clear = visible[edge] = grid.visible(*edge)
                if clear:
                    yield target, math.dist(point, target)

    return best_first(start, goal, steps, lambda p: math.dist(p, goal), search)


def field_interpolation(grid, start, goal, search):
    """Propagate linearly interpolated cost across local triangular stencils."""
    values = {goal: 0.}
    exits = {}
    settled = set()
    queue = [(0., goal)]
    while queue:
        search.check()
        cost, point = heapq.heappop(queue)
        if cost != values[point] or point in settled:
            continue
        search.visit()
        settled.add(point)
        if point == start:
            path = [start]
            current = start
            while current != goal:
                crossing, current = exits[current]
                if crossing != current:
                    path.append(crossing)
                path.append(current)
            search.found()
            return path
        for neighbor, distance in grid.steps(point):
            if neighbor in settled:
                continue
            best = (cost+distance, point, point)
            x, y = neighbor
            dx, dy = point[0]-x, point[1]-y
            if dx and dy:
                pairs = [((x+dx, y), point), ((x, y+dy), point)]
            elif dx:
                pairs = [(point, (x+dx, y-1)), (point, (x+dx, y+1))]
            else:
                pairs = [(point, (x-1, y+dy)), (point, (x+1, y+dy))]
            for a, b in pairs:
                if a not in settled or b not in settled:
                    continue
                drop = values[a]-values[b]
                if not 0. < drop < math.sqrt(.5):
                    continue
                u = drop/math.sqrt(1.-drop*drop)
                exit_point = (a[0]+u*(b[0]-a[0]), a[1]+u*(b[1]-a[1]))
                estimate = math.hypot(1., u) + (1.-u)*values[a] + u*values[b]
                if (estimate < best[0] and grid.visible(neighbor, exit_point)
                        and grid.visible(exit_point, b)):
                    best = (estimate, exit_point, b)
            if best[0] < values.get(neighbor, INF)-1e-9:
                values[neighbor] = best[0]
                exits[neighbor] = best[1:]
                heapq.heappush(queue, (best[0], neighbor))
    return None


def rectangular_corridors(grid, start, goal, search):
    """Plan over convex free rectangles and optimize their portal coordinates."""
    from scipy.optimize import minimize

    # Consecutive rows with the same run share one rectangle. Portal endpoints
    # stop at cell center coordinates so they leave room at obstacle corners.
    rows = [[] for _ in range(grid.height)]
    regions = []
    last = {}
    for y, lo, hi in row_intervals(grid, search):
        match = last.get((lo, hi))
        if match is None or regions[match][3] != y-1:
            match = len(regions)
            last[lo, hi] = match
            regions.append([lo, hi, y, y])
        else:
            regions[match][3] = y
        rows[y].append((lo, hi, match))
    neighbors = [dict() for _ in regions]
    for y, (upper, lower) in enumerate(zip(rows, rows[1:])):
        search.check()
        i = j = 0
        while i < len(upper) and j < len(lower):
            lo1, hi1, a = upper[i]
            lo2, hi2, b = lower[j]
            lo, hi = max(lo1, lo2), min(hi1, hi2)
            if a != b and lo <= hi:
                neighbors[a][b] = neighbors[b][a] = (lo, hi, y+.5)
            i += hi1 <= hi2
            j += hi2 <= hi1

    def region_of(p):
        return next(index for lo, hi, index in rows[p[1]] if lo <= p[0] <= hi)

    origin, target = region_of(start), region_of(goal)
    if origin == target:
        search.found()
        return [start, goal]
    centers = [((r[0]+r[1])/2., (r[2]+r[3])/2.) for r in regions]

    def corridor(excluded=None):
        def steps(point, _):
            return ((q, math.dist(centers[point], centers[q])) for q in neighbors[point]
                    if excluded is None or (point, q) != excluded)
        # best_first records a graph result, while the benchmark counts the
        # first fully checked geometry only.
        before = search.first_solution_ms
        result = best_first(origin, target, steps, lambda p: math.dist(centers[p], centers[target]), search)
        search.first_solution_ms = before
        return result

    best = None
    try:
        primary = corridor()
        if primary is None:
            return None
        alternatives = itertools.chain([primary], (corridor(edge) for edge in itertools.islice(
            zip(primary, primary[1:]), 3)))
        seen = set()
        for candidate in alternatives:
            search.check()
            if candidate is None or tuple(candidate) in seen:
                continue
            seen.add(tuple(candidate))
            portals = [neighbors[a][b] for a, b in zip(candidate, candidate[1:])]
            bounds = [(lo, hi) for lo, hi, _ in portals]
            initial = [(lo+hi)/2. for lo, hi in bounds]

            def path(values):
                return [start, *((float(x), portal[2]) for x, portal in zip(values, portals)), goal]

            def cost(values):
                search.check()
                return route_length(path(values))

            # The portal minimization is convex for a fixed corridor.
            result = minimize(cost, initial, method='L-BFGS-B', bounds=bounds, options={'maxiter': 25})
            for values in (result.x, initial):
                points = path(values)
                if all(grid.visible(a, b) and grid.visible(b, a) for a, b in zip(points, points[1:])):
                    search.found()
                    if best is None or route_length(points) < route_length(best):
                        best = points
    except SearchDeadline:
        if best is None:
            raise
    return best
