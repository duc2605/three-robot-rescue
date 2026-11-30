"""Global route benchmark catalog. The local escape catalog is independent."""

GLOBAL_ROUTES = {
    'd1': ('DStarLite', 'baseline'),
    'd2': ('ThetaStar', 'grid'),
    'd3': ('ADStar', 'grid_anytime'),
    'd4': ('AnyaIntervals', 'any_angle_visibility_variant'),
    'd5': ('FieldDStar', 'interpolation_snapshot_variant'),
    'd6': ('IncrementalPhiStar', 'incremental_any_angle_variant'),
    'd7': ('JPS', 'uniform_grid'),
    'd8': ('MHAStar', 'grid'),
    'd9': ('SIPP', 'static_interval_input'),
    'd10': ('RRTX', 'bounded_sample_graph_variant'),
    'd11': ('GCS', 'convex_portal_corridors_variant'),
}

GLOBAL_ROUTE_WALL_BUDGET = .75
GLOBAL_ROUTE_SEED = 0
