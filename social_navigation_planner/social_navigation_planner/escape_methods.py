"""Names shared by the numbered runner, ROS launch arguments and replay metadata."""
import math

METHODS = {
    'ne1': 'astar',
    'ne2': 'space_time_rrt_star',
    'ne3': 'sipp_ip',
    'ne4': 'bidirectional_space_time',
    'ne5': 'topology_guidance',
    'ne6': 'orca_guidance',
    'ne7': 'avo_guidance',
    'ne8': 'group_prediction',
    'ne9': 'safe_horizon_scenarios',
    'ne10': 'barrier_guidance',
    'ne11': 'conflict_intervals',
    'ne12': 'formation_merge',
    'ne0': 'acceleration_robust_rejoin',
}
NE0_PLANNER = METHODS['ne0']
ESCAPE_PLANNERS = tuple(METHODS.values())
BENCHMARK_GOAL_TIME = 1.0
BENCHMARK_GOALS = {
    'goal': (-6.010, 2.993),     # Center of the old upper A*/RRT* comparison area.
    'goal1': (-5.72, -2.99),     # Upper-left dot on the RViz image.
    'goal2': (0.09, 4.93),       # Right-hand dot on the RViz image.
}

BENCHMARK_WORLD_GOALS = {
    'dynamic': BENCHMARK_GOALS,
    'static': BENCHMARK_GOALS,
    'conversations': {'goal': (-4.0, 7.5), 'goal1': (-6.8, -6.8), 'goal2': (5.8, 7.2)},
    'walkers': {'goal': (0.0, 7.5), 'goal1': (-6.8, -6.8), 'goal2': (-6.5, 6.6)},
}
BENCHMARK_SPAWN_POSES = ((4.0, -2.9, 1.57), (3.0, -2.9, 1.57), (3.5, -2.2, 1.57))


def benchmark_reference_route(world, preset):
    from .escape_reference_routes import FIXED_ESCAPE_ROUTES

    points = FIXED_ESCAPE_ROUTES[f'{world}/{preset}']
    return dict(preset=preset, frame='map', points=points,
                length_m=sum(math.dist(a, b) for a, b in zip(points, points[1:])),
                source='shortest 8-connected grid path with swept 0.18 m clearance on the authored map')
