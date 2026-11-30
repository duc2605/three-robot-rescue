"""Pure numerical camera watchdog and bounded viewer-dwell regressions."""
import math

from social_navigation_planner.social_observation import ObservationSweep, camera_frame_fresh


def test_recorded_slow_clock_frame_is_fresh_despite_three_wall_seconds():
    # The coordinator aborted at 15.601s, age_sim=.827, age_wall=3.1159.
    assert camera_frame_fresh(15.601, 103.1159, 14.774, 100., wall_per_sim=5.)
    assert not camera_frame_fresh(15.601, 103.1159, 14.774, 100., wall_per_sim=1.)


def test_old_capture_and_wall_outage_still_expire():
    assert not camera_frame_fresh(12.1, 105., 10., 100., wall_per_sim=5.)
    assert not camera_frame_fresh(10.2, 116., 10., 100., wall_per_sim=10.)
    assert not camera_frame_fresh(10.2, 101., -math.inf, -math.inf)
    assert not camera_frame_fresh(10.2, 101., 10.3, 100.)


def test_start_requires_a_more_recent_processed_capture():
    assert camera_frame_fresh(10.8, 103., 10., 100., 5., starting=True)
    assert not camera_frame_fresh(11.1, 103., 10., 100., 5., starting=True)


def test_person_glance_holds_long_enough_for_distinct_pose_captures():
    actual = ((0., 0., 0.), (1., 0., 0.), (2., 0., 0.))
    sweep = ObservationSweep(actual, 2, 0., .5, .4, bearing=0., search_kind='inspect_person')
    assert sweep.rows(actual, 0., 8, .1) is not None
    assert sweep.rows(actual, .9, 8, .1) is not None
    assert sweep.rows(actual, 1.81, 8, .1) is None


def test_focused_viewer_waits_for_evidence_within_original_timeout():
    actual = ((0., 0., 0.), (1., 0., 0.), (2., 0., 0.))
    sweep = ObservationSweep(actual, 2, 0., .5, .4, bearing=0., search_kind='find_viewers')
    deadline = sweep.deadline
    assert sweep.focus_on(0.)
    assert sweep.rows(actual, 0., 8, .1) is not None
    assert sweep.rows(actual, .9, 8, .1) is not None
    assert sweep.focus is not None
    assert sweep.rows(actual, 1.81, 8, .1) is not None
    assert sweep.focus is not None
    assert sweep.deadline == deadline
    assert sweep.rows(actual, deadline+.01, 8, .1) is None


def test_tv_heading_verification_does_not_finish_from_dwell_alone():
    actual = ((0., 0., 0.), (1., 0., 0.), (2., 0., 0.))
    sweep = ObservationSweep(actual, 2, 0., .5, .4, bearing=0.,
                             search_kind='inspect_person', require_evidence=True)
    assert sweep.rows(actual, 0., 8, .1) is not None
    assert sweep.rows(actual, 1.81, 8, .1) is not None
    assert sweep.rows(actual, 5., 8, .1) is not None
    assert not sweep.finished
    assert sweep.rows(actual, 8.01, 8, .1) is None
