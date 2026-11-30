"""ROS-independent registry and bounded query API for routes d2 through d11."""

from dataclasses import dataclass
import time

from .global_route_geometry import field_interpolation, interval_visibility, rectangular_corridors
from .global_route_grid import Grid, Search, SearchDeadline, jump_point_search, multi_heuristic, safe_interval_path, theta_search
from .global_route_incremental import AnytimeGrid, IncrementalAnyAngle, SampleRepair
from .global_route_methods import GLOBAL_ROUTE_WALL_BUDGET


STATIC_SEARCHES = {
    'd2': lambda grid, a, b, search: theta_search(grid, a, b, search)[0],
    'd4': interval_visibility,
    'd5': field_interpolation,
    'd7': jump_point_search,
    'd8': multi_heuristic,
    'd9': safe_interval_path,
    'd11': rectangular_corridors,
}
INCREMENTAL_SEARCHES = {'d3': AnytimeGrid, 'd6': IncrementalAnyAngle, 'd10': SampleRepair}


@dataclass(frozen=True)
class RouteResult:
    points: list | None
    status: str
    expanded: int
    first_solution_ms: float | None


class GlobalRouteSession:
    def __init__(self, mode):
        self.mode = mode
        self.key = None
        self.planner = None

    def plan(self, width, height, blocked, start, goal, budget=GLOBAL_ROUTE_WALL_BUDGET):
        now = time.perf_counter()
        search = Search(now+budget, started=now)
        grid = Grid(width, height, tuple(blocked))
        if not grid.free(start) or not grid.free(goal):
            return RouteResult(None, 'blocked_endpoint', 0, None)
        if start == goal:
            return RouteResult([start], 'found', 0, 0.)
        try:
            if self.mode in INCREMENTAL_SEARCHES:
                key = (width, height, goal)
                if self.key != key:
                    self.planner = INCREMENTAL_SEARCHES[self.mode](goal)
                    self.key = key
                points = self.planner.plan(grid, start, search)
            else:
                points = STATIC_SEARCHES[self.mode](grid, start, goal, search)
        except SearchDeadline:
            return RouteResult(None, 'timeout', search.expanded, search.first_solution_ms)
        if points and (points[0] != start or points[-1] != goal
                       or not all(grid.visible(a, b) for a, b in zip(points, points[1:]))):
            return RouteResult(None, 'grid_sweep_rejected', search.expanded, search.first_solution_ms)
        status = 'found' if points else 'no_route'
        return RouteResult(points, status, search.expanded, search.first_solution_ms)
