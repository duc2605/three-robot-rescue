"""Global route safety and route-repair regressions, without ROS."""

import math

import pytest

from social_navigation_planner.global_route_grid import Grid
from social_navigation_planner.global_route_methods import GLOBAL_ROUTES
from social_navigation_planner.global_routes import GlobalRouteSession


def occupancy(width, height, cells):
    return [((x, y) in cells) for y in range(height) for x in range(width)]


@pytest.mark.parametrize('mode', list(GLOBAL_ROUTES)[1:])
def test_route_bends_through_wall_gap(mode):
    width = height = 18
    start, goal = (2, 5), (15, 7)
    blocked = occupancy(width, height, {(8, y) for y in range(18) if y not in (11, 12, 13)})
    result = GlobalRouteSession(mode).plan(width, height, blocked, start, goal, budget=3.)
    assert result.status == 'found'
    assert result.points[0] == start and result.points[-1] == goal
    assert all(math.isfinite(value) for point in result.points for value in point)
    grid = Grid(width, height, tuple(blocked))
    assert all(grid.visible(a, b) for a, b in zip(result.points, result.points[1:]))


@pytest.mark.parametrize('mode', ['d3', 'd6', 'd10'])
def test_repair_after_gap_moves_and_reopens(mode):
    size = 15
    start, goal = (2, 4), (12, 4)
    planner = GlobalRouteSession(mode)
    for gap in (range(3, 6), range(9, 12), range(3, 6)):
        blocked = occupancy(size, size, {(7, y) for y in range(size) if y not in gap})
        result = planner.plan(size, size, blocked, start, goal, budget=3.)
        assert result.status == 'found'
        grid = Grid(size, size, tuple(blocked))
        assert all(grid.visible(a, b) for a, b in zip(result.points, result.points[1:]))


def test_fractional_portal_and_corner_flanks():
    grid = Grid(4, 4, tuple(occupancy(4, 4, {(1, 0), (0, 1)})))
    assert not grid.visible((0, 0), (1, 1))
    assert grid.visible((2, 0), (1.5, .5))
    assert grid.visible((1.5, .5), (2, 0))
