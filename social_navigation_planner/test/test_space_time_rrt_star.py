"""Pure numerical contracts for the optional space-time RRT* escape guide."""
import math
import random
import time

from social_navigation_planner.local_escape import EscapePlan, plan_escape
from social_navigation_planner.space_time_rrt_star import plan_escape_rrt_star


def test_existing_escape_plan_constructor_and_astar_remain_usable():
    old = EscapePlan('rear', (-.56, 0.), ((0., 0.), (-.56, 0.)), 0.)
    assert old.arrival_times == ()
    result = plan_escape((0., 0., 0.), 0., .28,
                         lambda *args: True, lambda *args: True)
    assert result is not None and result.arrival_times == ()


def test_direct_guide_records_arrivals_and_checks_velocity_and_holding():
    checked, holds, stats = [], [], {}

    def edge(a, b, start, end):
        checked.append((a, b, start, end))
        assert 0 < end - start <= .3 + 1e-9
        assert math.dist(a, b) <= .28 * (end - start) + 1e-9
        return True

    def holding(point, start, end):
        holds.append((point, start, end))
        return True

    plan = plan_escape_rrt_star((0., 0., 0.), 10., .28, edge, holding,
                               prefer_rear=True, stats=stats)
    assert plan is not None and plan.side == 'rear'
    assert stats['status'] == 'direct' and stats['samples'] == 0
    assert checked and holds
    assert len(plan.arrival_times) == len(plan.points)
    assert plan.arrival_times[0] == 10.
    assert plan.arrival_times[-1] <= 13. + 1e-9
    assert all(math.dist((0., 0.), p) <= .8 for p in plan.points)
    for a, b, ta, tb in zip(plan.points, plan.points[1:], plan.arrival_times, plan.arrival_times[1:]):
        assert math.dist(a, b) <= .28 * (tb - ta) + 1e-9


def test_no_safe_hold_or_expired_budget_returns_no_guide():
    assert plan_escape_rrt_star((0., 0., 0.), 0., .28,
        lambda *args: True, lambda *args: False, max_expansions=10) is None
    assert plan_escape_rrt_star((0., 0., 0.), 0., .28,
        lambda *args: True, lambda *args: True, deadline=time.perf_counter()-1.) is None
    assert plan_escape_rrt_star((0., 0., 0.), 0., 0.,
        lambda *args: True, lambda *args: True) is None


def test_tree_can_go_around_blocked_straight_connectors_with_repeatable_seed():
    # A disk blocks both straight goal connectors. Each edge checks its whole
    # swept segment; a safe bent path still fits the 0.8-m / 3-s local problem.
    center, radius = (0., .28), .07

    def edge(a, b, start, end):
        dx, dy = b[0]-a[0], b[1]-a[1]
        fraction = max(0., min(1., ((center[0]-a[0])*dx+(center[1]-a[1])*dy)
                              / max(1e-12, dx*dx+dy*dy)))
        closest = (a[0]+fraction*dx, a[1]+fraction*dy)
        return math.dist(closest, center) >= radius

    args = dict(max_expansions=3000, escape_angles=[('left', math.pi/2)])
    stats = {}
    plan = plan_escape_rrt_star((0., 0., 0.), 0., .28, edge,
        lambda *args: True, rng=random.Random(4), stats=stats, **args)
    repeated = plan_escape_rrt_star((0., 0., 0.), 0., .28, edge,
        lambda *args: True, rng=random.Random(4), **args)
    assert plan is not None and plan == repeated
    assert stats['status'] == 'tree' and stats['nodes'] > 1
    for a, b, ta, tb in zip(plan.points, plan.points[1:], plan.arrival_times, plan.arrival_times[1:]):
        assert edge(a, b, ta, tb)
        assert math.dist(a, b) <= .28*(tb-ta)+1e-9


def test_dynamic_obstacle_time_is_passed_to_every_edge():
    blocked_times = []

    def edge(a, b, start, end):
        blocked_times.append((start, end))
        return False

    plan = plan_escape_rrt_star((0., 0., 0.), 40., .28, edge,
        lambda *args: True, max_expansions=20, rng=random.Random(8))
    assert plan is None and blocked_times
    assert all(40. <= start < end <= 43. + 1e-9 for start, end in blocked_times)
