"""Regenerate the fixed benchmark routes from the authored replay map snapshots."""
import base64
import heapq
import math
from pathlib import Path
import sys

from replay_data import evaluation_map

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'social_navigation_planner'))
from social_navigation_planner.escape_methods import BENCHMARK_SPAWN_POSES, BENCHMARK_WORLD_GOALS
from social_navigation_planner.grid_clearance import GridClearance

WORLDS = {name: (f'social_{name}', BENCHMARK_SPAWN_POSES[2][:2],
                 tuple(pose[:2] for pose in BENCHMARK_SPAWN_POSES[:2]))
          for name in BENCHMARK_WORLD_GOALS}
STEPS = tuple((dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy)


def reference_grid(world):
    data = evaluation_map(ROOT, world)
    width, height, resolution = data['width'], data['height'], data['resolution']
    ox, oy, yaw = data['origin']
    if yaw != 0:
        raise ValueError('Benchmark map must be aligned with the map axes')
    raw = bytearray(base64.b64decode(data['occupied_b64']))
    for zone in data['zones']:
        cx, cy = zone['center']
        sx, sy = zone['size']
        # Occupy every cell that touches the configured social rectangle.
        for y in range(max(0, math.floor((cy - sy / 2 - oy) / resolution)),
                       min(height, math.floor((cy + sy / 2 - oy) / resolution) + 1)):
            for x in range(max(0, math.floor((cx - sx / 2 - ox) / resolution)),
                           min(width, math.floor((cx + sx / 2 - ox) / resolution) + 1)):
                raw[y * width + x] = 1
    return GridClearance(width, height, resolution, data['origin'], raw, data['clearance'])


def shortest_path(grid, start, goal):
    """A* over 8-neighbor cells with exact swept clearance at each edge."""
    if grid.segment_free(start, goal):
        return [start, goal]
    r, ox, oy = grid.resolution, grid.origin_x, grid.origin_y

    def center(cell):
        x, y = cell
        return (round(ox + (x + .5) * r, 6), round(oy + (y + .5) * r, 6))

    def adjacent(cell):
        x, y = cell
        return ((x + dx, y + dy) for dx, dy in STEPS
                if 0 <= x + dx < grid.width and 0 <= y + dy < grid.height)

    def connectors(point):
        cell = (math.floor((point[0] - ox) / r), math.floor((point[1] - oy) / r))
        return {c: math.dist(center(c), point) for c in (cell, *adjacent(cell))
                if grid.segment_free(point, center(c))}

    distance, exits = connectors(start), connectors(goal)
    previous = {cell: None for cell in distance}
    queue = [(g + math.dist(center(cell), goal), g, cell) for cell, g in distance.items()]
    heapq.heapify(queue)
    best, end = math.inf, None
    while queue:
        lower, cost, cell = heapq.heappop(queue)
        if lower >= best - 1e-9:
            break
        if cost > distance[cell] + 1e-9:
            continue
        if cell in exits and cost + exits[cell] < best:
            best, end = cost + exits[cell], cell
        a = center(cell)
        for neighbor in adjacent(cell):
            b = center(neighbor)
            candidate = cost + math.dist(a, b)
            if candidate >= distance.get(neighbor, math.inf) - 1e-9 or not grid.segment_free(a, b):
                continue
            distance[neighbor], previous[neighbor] = candidate, cell
            heapq.heappush(queue, (candidate + math.dist(b, goal), candidate, neighbor))
    if end is None:
        raise ValueError(f'No safe reference route from {start} to {goal}')
    points = [goal]
    while end is not None:
        points.append(center(end))
        end = previous[end]
    points.append(start)
    points.reverse()
    compact = []
    for point in points:
        if compact and math.dist(compact[-1], point) < 1e-9:
            continue
        if len(compact) >= 2:
            a, b = compact[-2:]
            ab, bc = (b[0] - a[0], b[1] - a[1]), (point[0] - b[0], point[1] - b[1])
            if abs(ab[0] * bc[1] - ab[1] * bc[0]) < 1e-9 and ab[0] * bc[0] + ab[1] * bc[1] > 0:
                compact.pop()
        compact.append(point)
    return compact


def main():
    output = ROOT / 'social_navigation_planner/social_navigation_planner/escape_reference_routes.py'
    lines = ['"""Fixed benchmark routes. Regenerate with scripts/generate_escape_reference_routes.py."""',
             '', 'FIXED_ESCAPE_ROUTES = {']
    for name, (world, start, followers) in WORLDS.items():
        grid = reference_grid(world)
        if not all(grid.segment_free(pose, start) for pose in followers):
            raise ValueError(f'Follower spawn connector is blocked on {world}')
        for preset, goal in BENCHMARK_WORLD_GOALS[name].items():
            points = shortest_path(grid, start, goal)
            if not all(grid.segment_free(a, b) for a, b in zip(points, points[1:])):
                raise ValueError(f'Invalid edge in {name}/{preset}')
            length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
            print(f'{name}/{preset}: {length:.3f} m')
            lines.append(f"    '{name}/{preset}': (")
            for i in range(0, len(points), 4):
                lines.append('        ' + ', '.join(map(str, points[i:i+4])) + ',')
            lines.append('    ),')
    lines.append('}')
    output.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
