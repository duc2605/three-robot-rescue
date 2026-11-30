"""Regression coverage for the numbered escape adapters and timed guidance."""

import math
import random
import time

import pytest

from social_navigation_planner.escape_experiments import (
    PLANNERS, PeerForecast, Scene, experimental_escape, local_rejoin_path,
    motion_scenario_probes, peer_contact, robust_clearance, timed_guide,
)
from social_navigation_planner.escape_methods import METHODS, NE0_PLANNER
from social_navigation_planner.local_escape import EscapePlan
from social_navigation_planner.orca import Agent


def scene(**changes):
    values = dict(pose=(0., 0., 0.), now=10., speed=.28, velocity=(0., 0.),
                  radius=.15, obstacles=(), peers=(), reference=(),
                  angles=(('right', 0.),), edge_safe=lambda *_: True,
                  holding_safe=lambda *_: True, goal_score=lambda p: math.hypot(*p),
                  deadline=time.perf_counter()+1., expansions=160, rng=random.Random(0), stats={})
    return Scene(**dict(values, **changes))


@pytest.mark.parametrize('method', list(PLANNERS))
def test_numbered_adapter_returns_time_ordered_bounded_guide(method):
    trial = scene()
    plan = experimental_escape(method, trial)
    assert plan is not None
    assert plan.points[0] == (0., 0.)
    assert plan.points[-1] == plan.goal
    assert len(plan.points) == len(plan.arrival_times)
    assert plan.arrival_times[0] == 10.
    assert plan.arrival_times[-1] <= 13.+1.e-8
    for a, b, start, end in zip(plan.points, plan.points[1:],
                                plan.arrival_times, plan.arrival_times[1:]):
        assert end > start
        assert math.dist(a, b) <= trial.speed*(end-start)+1e-8


def test_numbered_modes_preserve_baseline_dispatch():
    assert METHODS['ne1'] == 'astar'
    assert METHODS['ne2'] == 'space_time_rrt_star'
    assert tuple(METHODS.values())[2:] == tuple(PLANNERS)


def test_guide_holds_before_its_timed_departure():
    plan = EscapePlan('right', (.4, 0.), ((0., 0.), (0., 0.), (.4, 0.)), 10., (10., 11., 13.))
    assert plan.scheduled_point(10.5) == (0., 0.)
    assert plan.scheduled_point(12.) == (.2, 0.)
    assert plan.scheduled_point(14.) == (.4, 0.)


def test_conflict_depends_on_arrival_time_not_only_path_geometry():
    peer = PeerForecast(Agent((.55, -.65), (0., .55), .15),
                        lambda t: (.55, -.65+.55*(t-10.)))
    trial = scene(peers=(peer,))
    same_path = [(.56, 0.)]
    assert peer_contact(trial, timed_guide(trial, same_path)) is not None
    assert peer_contact(trial, timed_guide(trial, same_path, wait=1.)) is None


def test_sipp_does_not_treat_clear_endpoint_as_safe_traversal():
    trial = scene(edge_safe=lambda a, b, *_: a == b)
    assert experimental_escape('sipp_ip', trial) is None


@pytest.mark.parametrize('side, sign', [('left', 1.), ('right', -1.)])
def test_ne0_prefers_safe_guide_near_forward_route(side, sign):
    route = local_rejoin_path(((0., -sign), (0., 0.), (0., 2.*sign)), (0., 0.))
    assert route == ((0., 0.), (0., 1.2*sign))
    trial = scene(angles=(('left', math.pi/2), ('right', -math.pi/2)),
                  rejoin_path=route)
    plan = experimental_escape(NE0_PLANNER, trial)
    assert plan.side == side
    assert trial.stats['rejoin_distance_m'] == pytest.approx(0.)


def test_ne0_checks_turns_during_terminal_hold():
    trial = scene()
    chain = [((0., 0.), 0.), ((0., 0.), 1.)]
    probes = motion_scenario_probes([Agent((.9, .55), (-.65, 0.), .13)])
    assert robust_clearance(chain, probes[:1], trial.radius, .6, trial.deadline) > 0.
    assert robust_clearance(chain, probes, trial.radius, 0., trial.deadline) > 0.
    assert robust_clearance(chain, probes, trial.radius, .6, trial.deadline) < 0.


def test_ne0_decelerates_before_waiting_at_refuge():
    trial = scene()
    plan = experimental_escape(NE0_PLANNER, trial)
    a, b, c = plan.points[-3:]
    ta, tb, tc = plan.arrival_times[-3:]
    first_speed = math.dist(a, b)/(tb-ta)
    last_speed = math.dist(b, c)/(tc-tb)
    assert first_speed == pytest.approx(3.*last_speed)
