"""Common interaction geometry and the explicit TV occupancy rule."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from color_attention import ColorAttention
from social_space_inference import interaction_center, shared_viewing_regions


def occupied_tv():
    memory = ColorAttention(tv_occupancy=True)
    memory.objects['tv'] = dict(p=np.array([0., 3.]),
        footprint=np.array([[-.7, 3.], [.7, 3.]]), front=np.array([0., -1.]),
        display_confirmed=True, source='tv', stamp=1., since=1., hits=1)
    memory.people[7] = dict(p=np.array([0., 0.]), d=None, stamp=1., direction_stamp=-np.inf)
    return memory


def test_first_located_person_activates_tv_without_heading():
    memory = occupied_tv()
    region = memory.regions(lambda a, b: True, .4)[('viewing_tv', 7, 'tv')]
    assert region['stamp'] == 1.
    assert 'occupancy rule' in region['source']
    assert memory.people[7]['d'] is None


@pytest.mark.parametrize('point', [[0., 4.], [0., -2.]])
def test_behind_or_out_of_range_person_does_not_activate(point):
    memory = occupied_tv()
    memory.people[7]['p'] = np.array(point)
    assert not memory.regions(lambda a, b: True, .4)


def test_turning_head_keeps_area_but_leaving_front_area_removes_it():
    memory = occupied_tv()
    key = ('viewing_tv', 7, 'tv')
    memory.regions(lambda a, b: True, .4)
    memory.people[7].update(d=np.array([0., -1.]), stamp=1.2, direction_stamp=1.2)
    assert not memory.contradicted(key, lambda a, b: True, 1.2)
    memory.people[7].update(p=np.array([0., 4.]), stamp=1.4)
    assert memory.contradicted(key, lambda a, b: True, 1.4)


def test_shared_screen_encloses_gap_and_rebuilds_after_one_viewer_leaves():
    screen = np.array([[-.7, 3.], [.7, 3.]])
    regions = {('viewing_tv', ident, 'tv'): dict(
        polygon=np.vstack(([x, 0.], screen)), margin=.4, stamp=1., source='measured TV')
        for ident, x in [(1, -2.), (2, 2.)]}
    combined = shared_viewing_regions(regions)
    assert list(combined) == [('viewing_tv', 1, 2, 'tv')]
    assert combined[('viewing_tv', 1, 2, 'tv')]['polygon'][:, 0].min() == -2.
    assert len(regions) == 2
    del regions[('viewing_tv', 1, 'tv')]
    assert set(shared_viewing_regions(regions)) == {('viewing_tv', 2, 'tv')}


@pytest.mark.parametrize('angle', [0., .7, 1.5, 3.1])
@pytest.mark.parametrize('reflection', [1., -1.])
def test_focus_follows_rotated_reflected_and_relocated_map(angle, reflection):
    matrix = np.array([[np.cos(angle), -np.sin(angle)],
                       [np.sin(angle), np.cos(angle)]]) @ np.diag([reflection, 1.])
    offset = np.array([12., -9.])
    people = [dict(p=matrix @ point + offset, d=matrix @ heading)
              for point, heading in [(np.array([-1., 0.]), np.array([1., 0.])),
                                     (np.array([0., -1.]), np.array([0., 1.]))]]
    np.testing.assert_allclose(interaction_center(people), offset, atol=1e-7)


def test_same_camera_track_moving_behind_screen_replaces_old_position():
    memory = occupied_tv()
    memory.people[7].update(camera_id=42, camera_ids={42})
    memory.regions(lambda a, b: True, .4)
    observed = dict(p=np.array([0., 4.]), stamp=1.4, since=1., hits=2,
                    velocity=np.array([0., .5]))
    memory.observe_people({42: observed}, (), 1.4)
    assert 7 in memory.people
    np.testing.assert_allclose(memory.people[7]['p'], [0., 4.])
    assert memory.contradicted(('viewing_tv', 7, 'tv'), lambda a, b: True, 1.4)
