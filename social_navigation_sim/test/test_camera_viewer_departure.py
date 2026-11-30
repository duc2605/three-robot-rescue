"""Regressions for anatomical reference changes and confirmed viewer departure."""
import math
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from camera_people_tracking import CameraPeople
from color_attention import ColorAttention


def viewer_memory():
    memory = ColorAttention()
    memory.people[0] = dict(p=np.zeros(2), d=np.array([0., 1.]),
        stamp=0., direction_stamp=0., camera_id=10, camera_ids={10},
        viewing_anchor=np.zeros(2), heading_source='head')
    return memory


def observed(stamp, point, velocity=(0., 0.), **extra):
    return dict(p=np.asarray(point, float), reference_p=np.asarray(point, float),
                velocity=np.asarray(velocity, float), stamp=stamp, since=0., hits=5, **extra)


@pytest.mark.parametrize('angle', [0., 37., 90., 180.])
@pytest.mark.parametrize('reflection', [1., -1.])
def test_recorded_surface_to_head_jump_is_not_translational_motion(angle, reflection):
    theta = math.radians(angle)
    matrix = np.array([[math.cos(theta), -math.sin(theta)],
                       [math.sin(theta), math.cos(theta)]]) @ np.diag([reflection, 1.])
    surface = np.array([.479162192, -3.480107039, .483579516])
    head = np.array([.394390109, -3.793962608, 1.139608210])
    for point in (surface, head):
        point[:2] = matrix @ point[:2]+[12., -8.]
    tracks = CameraPeople()
    for index in range(16):
        point = surface if index < 4 or index % 2 else head
        tracks.observe([point], index*.25)
        track = next(iter(tracks.tracks.values()))
        np.testing.assert_allclose(track['reference_p'], surface[:2], atol=1e-9)
        np.testing.assert_allclose(track['velocity'], np.zeros(2), atol=1e-9)
    assert len(tracks.tracks) == 1
    assert len(track['motion_references']) == 2


def test_height_reference_change_preserves_raw_obstacle_position():
    tracks = CameraPeople()
    tracks.observe([(0., 0., .5)], 0.)
    tracks.observe([(.3, 0., 1.2)], .25)
    track = next(iter(tracks.tracks.values()))
    assert track['p'][0] > 0.
    np.testing.assert_allclose(track['reference_p'], [0., 0.])
    assert track['reference_changed_at'] == .25


def test_real_walking_is_detected_after_anatomical_reference_changes():
    tracks = CameraPeople()
    for index in range(16):
        stamp = .2*index
        # Keep the same physical walking speed while the measured body surface
        # switches to a head point with a different XY and height offset.
        head = index >= 5
        tracks.observe([(.35*stamp+(.15 if head else 0.), 0., 1.2 if head else .5)], stamp)
    track = next(iter(tracks.tracks.values()))
    assert track['velocity'][0] == pytest.approx(.35)
    assert track['reference_p'][0] > .7


def test_walking_with_repeated_head_body_switches_still_retires_viewer():
    tracks = CameraPeople()
    memory = viewer_memory()
    for index in range(20):
        stamp = index*.2
        head = index >= 5 and index % 2 == 1
        tracks.observe([(.35*stamp+(.15 if head else 0.), 0., 1.2 if head else .5)], stamp)
        track = next(iter(tracks.tracks.values()))
        memory.observe_people({10: track}, (), stamp)
    assert track['velocity'][0] == pytest.approx(.35)
    assert len(tracks.tracks) == 1
    assert memory.viewer_departures
    assert memory.viewer_departures[0]['reason'] == 'confirmed_displacement'


def test_legacy_two_dimensional_motion_callers_keep_velocity_estimation():
    tracks = CameraPeople()
    for index in range(12):
        stamp = index*.2
        tracks.observe([(.3*stamp, 0.)], stamp)
    assert next(iter(tracks.tracks.values()))['velocity'][0] == pytest.approx(.3)


def test_one_apparent_motion_capture_does_not_retire_a_confirmed_viewer():
    memory = viewer_memory()
    memory.observe_people({10: observed(1., [.6, 0.], [.3, 0.])}, (), 1.)
    assert 0 in memory.people
    assert memory.people[0]['departure']['hits'] == 1
    assert not memory.viewer_departures


def test_duplicate_ticks_cannot_confirm_departure_but_new_captures_can():
    memory = viewer_memory()
    for _ in range(10):
        memory.observe_people({10: observed(1., [.6, 0.], [.3, 0.])}, (), 1.)
    assert memory.people[0]['departure']['hits'] == 1
    for stamp in (1.35, 1.7):
        memory.observe_people({10: observed(stamp, [.6+.3*(stamp-1.), 0.], [.3, 0.])}, (), stamp)
    assert 0 not in memory.people
    assert 0 in memory.invalidated
    assert memory.viewer_departures[-1]['reason'] == 'confirmed_displacement'
    assert memory.viewer_departures[-1]['departure']['hits'] == 3


def test_slow_relocation_can_be_confirmed_from_persistent_position_change():
    memory = viewer_memory()
    for stamp in (1., 1.35, 1.7):
        memory.observe_people({10: observed(stamp, [.5, 0.])}, (), stamp)
    assert 0 not in memory.people


def test_returning_to_anchor_resets_pending_departure():
    memory = viewer_memory()
    memory.observe_people({10: observed(1., [.6, 0.], [.3, 0.])}, (), 1.)
    memory.observe_people({10: observed(1.3, [0., 0.])}, (), 1.3)
    assert 'departure' not in memory.people[0]
    memory.observe_people({10: observed(1.7, [.6, 0.], [.3, 0.])}, (), 1.7)
    assert memory.people[0]['departure']['hits'] == 1


def test_reference_transition_and_motion_near_anchor_keep_viewer():
    memory = viewer_memory()
    sample = observed(1., [.7, 0.], [.3, 0.], reference_changed_at=.8)
    sample['reference_p'] = np.array([.05, 0.])
    memory.observe_people({10: sample}, (), 1.)
    assert 0 in memory.people
    assert memory.people[0]['departure']['state'] == 'reference_change'


def test_unrelated_moving_passersby_cannot_delete_nearest_viewer():
    memory = viewer_memory()
    for stamp in (1., 1.35, 1.7):
        memory.observe_people({20: observed(stamp, [.5, 0.], [.3, 0.])}, (), stamp)
    assert 0 in memory.people
    assert not memory.invalidated


def test_departure_of_one_viewer_does_not_retire_a_nearby_other_viewer():
    memory = viewer_memory()
    memory.people[1] = dict(memory.people[0], p=np.array([.7, 0.]), camera_id=11,
                            camera_ids={11}, viewing_anchor=np.array([.7, 0.]))
    for stamp in (1., 1.35, 1.7):
        memory.observe_people({10: observed(stamp, [.5, .3], [.3, 0.])}, (), stamp)
    assert 0 not in memory.people
    assert 1 in memory.people
