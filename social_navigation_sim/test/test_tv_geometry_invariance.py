"""Coordinate-free viewer geometry and regressions for measured pose selection."""
import math
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from body_pose_estimation import (estimate_bodies, focused_body_index, face_landmark_orientation,
                                 fit_profile_orientation, locate_joints, orientation_measurement, torso_position)
from color_attention import ColorAttention
from colorful_targets import locate_tv_screens
from social_search import SocialSearch


def transform_xy(angle, reflected):
    theta = math.radians(angle)
    rotation = np.array([[math.cos(theta), -math.sin(theta)],
                         [math.sin(theta), math.cos(theta)]])
    return rotation @ np.diag([-1. if reflected else 1., 1.])


def measured_scene(matrix, offset, swapped=False):
    memory = ColorAttention()
    endpoints = np.array([[-.8, 3.], [.8, 3.]]) @ matrix.T + offset
    target = np.array([0., 3.]) @ matrix.T + offset
    memory.objects['tv'] = dict(p=target, footprint=endpoints,
        front=matrix @ np.array([0., -1.]), display_confirmed=True,
        source='tv', stamp=1., since=0., hits=4)
    positions = [np.array([-.9, 0.]), np.array([.9, 0.])]
    if swapped:
        positions.reverse()
    for ident, p in zip(('viewer_a', 'viewer_b'), positions):
        direction = np.array([0., 3.])-p
        direction /= np.linalg.norm(direction)
        memory.people[ident] = dict(p=matrix @ p+offset, d=matrix @ direction,
            stamp=1., direction_stamp=1., heading_source='head',
            heading_uncertainty_deg=12., direction_hits=3)
    return memory


@pytest.mark.parametrize('angle', [0., 37., 90., 180., 270.])
@pytest.mark.parametrize('reflected', [False, True])
@pytest.mark.parametrize('offset', [np.zeros(2), np.array([23., -11.])])
@pytest.mark.parametrize('swapped', [False, True])
def test_swapped_viewers_rotated_reflected_and_relocated_maps(angle, reflected, offset, swapped):
    matrix = transform_xy(angle, reflected)
    memory = measured_scene(matrix, offset, swapped)
    regions = {}
    for stamp in (1., 1.35, 1.7):
        memory.prune(stamp)
        for person in memory.people.values():
            person.update(stamp=stamp, direction_stamp=stamp)
            assert memory.viewing_assessment(person, memory.objects['tv'])[1] == 'geometry_supported'
        regions = memory.regions(lambda a, b: True, .2)
    viewing = {key: zone for key, zone in regions.items() if key[0] == 'viewing_tv'}
    assert len(viewing) == 2
    for key, zone in viewing.items():
        restored = (zone['polygon']-offset) @ matrix
        # Both endpoints and this viewer remain on the corresponding boundary.
        original_person = (memory.people[key[1]]['p']-offset) @ matrix
        for point in ([-.8, 3.], [.8, 3.], original_person):
            assert np.min(np.linalg.norm(restored-np.asarray(point), axis=1)) < 1e-5
    rear = dict(p=matrix @ np.array([0., 6.])+offset, d=matrix @ np.array([0., -1.]))
    assert memory.viewing_assessment(rear, memory.objects['tv'])[1] == 'behind_screen'
    away = dict(p=offset, d=matrix @ np.array([0., -1.]))
    assert memory.viewing_assessment(away, memory.objects['tv'])[1] == 'heading_away_from_front'


@pytest.mark.parametrize('angle', [0., 37., 180., 270.])
@pytest.mark.parametrize('reflected', [False, True])
def test_measured_head_wins_over_wrong_body_after_coordinate_changes(angle, reflected):
    matrix = transform_xy(angle, reflected)
    offset = np.array([9., -6.])
    joints = {2: [-.18, 0., 1.2, .9], 5: [.18, 0., 1.2, .9],
              8: [-.15, 0., .7, .9], 11: [.15, 0., .7, .9]}
    for point in joints.values():
        point[:2] = matrix @ np.asarray(point[:2])+offset
    head = matrix @ np.array([0., 1.])
    measured = orientation_measurement(joints, math.atan2(head[1], head[0]))
    assert measured['source'] == 'head'
    np.testing.assert_allclose([math.cos(measured['heading']), math.sin(measured['heading'])], head, atol=1e-12)
    np.testing.assert_allclose(torso_position(joints)[:2], offset)


@pytest.mark.parametrize('angle', [0., 37., 90., 180., 270.])
@pytest.mark.parametrize('reflected', [False, True])
def test_body_fallback_uses_anatomical_sides_after_scene_mirroring(angle, reflected):
    matrix = transform_xy(angle, reflected)
    joints = {2: [-.18, 0., 1.2, .9], 5: [.18, 0., 1.2, .9],
              8: [-.15, 0., .7, .9], 11: [.15, 0., .7, .9]}
    for point in joints.values():
        point[:2] = matrix @ np.asarray(point[:2])+[12., -8.]
    if reflected:
        # An anatomically labelled mirrored person swaps the bilateral sides.
        joints[2], joints[5] = joints[5], joints[2]
        joints[8], joints[11] = joints[11], joints[8]
    measured = orientation_measurement(joints)
    assert measured['source'] == 'body'
    np.testing.assert_allclose([math.cos(measured['heading']), math.sin(measured['heading'])],
                               matrix @ np.array([0., -1.]), atol=1e-12)


def test_profile_with_one_ear_requires_eye_baseline_to_remove_lateral_bias():
    joints = {0: [0., .13, 1.2, .8], 14: [.04, .09, 1.2, .8], 16: [.06, 0., 1.2, .8]}
    assert face_landmark_orientation(joints)[1] < .65
    assert orientation_measurement(joints)['heading'] is None
    joints[15] = [-.04, .09, 1.2, .8]
    measured = orientation_measurement(joints)
    assert measured['source'] == 'head'
    assert measured['heading'] == pytest.approx(math.pi/2)


@pytest.mark.parametrize('reflected', [False, True])
def test_face_direction_from_depth_points_transforms_with_scene(reflected):
    joints = {0: [0., .13, 1.2, .8], 14: [.04, .09, 1.2, .8],
              15: [-.04, .09, 1.2, .8], 16: [.06, 0., 1.2, .8]}
    matrix = transform_xy(37., reflected)
    for point in joints.values():
        point[:2] = matrix @ np.asarray(point[:2])+[5., -7.]
    measured = orientation_measurement(joints)
    assert measured['source'] == 'head'
    np.testing.assert_allclose([math.cos(measured['heading']), math.sin(measured['heading'])],
                               matrix @ np.array([0., 1.]), atol=1e-12)


def test_weak_or_inconsistent_torso_is_unknown_without_head():
    joints = {2: [-.18, 0., 1.2, .9], 5: [.18, 0., 1.2, .9]}
    assert orientation_measurement(joints)['heading'] is None
    joints.update({8: [.15, 0., .7, .9], 11: [-.15, 0., .7, .9]})
    assert orientation_measurement(joints)['heading'] is None
    joints[8], joints[11] = joints[11], joints[8]
    assert orientation_measurement(joints)['source'] == 'body'
    joints[8][3] = .2
    assert orientation_measurement(joints)['heading'] is None


def test_depth_projection_records_measured_pixels_and_shoulder_anchor():
    info = SimpleNamespace(k=[100., 0., 80., 0., 100., 60., 0., 0., 1.])
    depth = np.ones((120, 160), dtype=np.float32)
    points = {2: (70., 60., .9), 5: (90., 60., .9)}
    diagnostics = {}
    joints = locate_joints(points, depth, info, True, lambda p, _: p, 1., diagnostics)
    np.testing.assert_allclose(torso_position(joints), [0., 0., 1.])
    assert diagnostics[2]['pixel'] == [70., 60.]
    assert diagnostics[2]['depth_m'] == 1.
    assert diagnostics[2]['depth_spread_m'] == 0.
    np.testing.assert_allclose(diagnostics[2]['world'], joints[2][:3])
    depth[:] = np.nan
    assert locate_joints(points, depth, info, True, lambda p, _: p, 1.) == {}


@pytest.mark.parametrize('reflected', [False, True])
def test_rgbd_screen_front_follows_camera_transform_on_another_map(reflected):
    matrix = transform_xy(37., reflected)
    offset = np.array([12., -8.])
    info = SimpleNamespace(k=[100., 0., 100., 0., 100., 75., 0., 0., 1.])
    depth = np.full((150, 200), 3., dtype=np.float32)
    xx, yy = np.meshgrid(np.linspace(65., 135., 12), np.linspace(50., 100., 8))
    display = dict(uv=np.column_stack((xx.ravel(), yy.ravel())),
                   hues=np.tile([10, 60, 110], 32))

    def world(points, transform):
        result = np.column_stack((points[:, 0], points[:, 2], 1.5-points[:, 1]))
        result[:, :2] = result[:, :2] @ matrix.T+offset
        return result

    screens = locate_tv_screens([(60., 45., 140., 105., .9)], depth, info, True, world, [display])
    assert len(screens) == 1
    np.testing.assert_allclose(screens[0]['front'], matrix @ np.array([0., -1.]), atol=1e-6)
    restored = (np.asarray(screens[0]['footprint'])-offset) @ matrix
    np.testing.assert_allclose(restored[:, 1], 3., atol=1e-6)


def test_bounded_body_budget_visits_all_visible_people():
    class Net:
        calls = 0

        def setInput(self, blob):
            pass

        def forward(self):
            self.calls += 1
            heatmaps = np.zeros((1, 18, 32, 32), np.float32)
            heatmaps[:, :, 16, 16] = .8
            return heatmaps

    net = Net()
    image = np.zeros((200, 240, 3), np.uint8)
    boxes = [(10., 10., 60., 140., .9), (70., 20., 120., 150., .9), (130., 40., 170., 130., .9)]
    visited = set()
    for offset in range(3):
        result = estimate_bodies(net, image, boxes, maximum=1, offset=offset)
        assert len(result) == 1
        visited.update(result)
    assert visited == {0, 1, 2}
    assert net.calls == 3


@pytest.mark.parametrize('missing', [True, False])
def test_front_viewer_gets_new_inspection_before_any_tv_region_exists(missing):
    memory = measured_scene(np.eye(2), np.zeros(2))
    memory.people = {0: memory.people['viewer_a']}
    memory.people[0].update(d=None if missing else np.array([1., 0.]), heading_source='body', direction_hits=8)
    events = []
    search = SocialSearch(events.append)
    search.update(memory, {}, {}, {}, lambda a, b: True, np.array([0., -1.]), 1.)
    assert search.current['kind'] == 'inspect_person'
    assert search.current['verify_heading_person'] == 0
    assert events[-1]['require_evidence'] is True


def test_unrelated_conversation_cannot_complete_search_for_screen():
    memory = measured_scene(np.eye(2), np.zeros(2))
    search = SocialSearch(lambda event: None)
    center = memory.people['viewer_a']['p']
    search.begin((0, 0, 'find_screen', np.array([0., 3.]), center, ('viewer_a',), None), np.zeros(2), 1.)
    search.current['active'] = True
    search.progress(memory, {}, {('facing_group', 'viewer_a', 'viewer_b'): {}}, lambda a, b: True, 1.8)
    assert not search.current['finish_requested']


def test_new_confirmed_viewing_evidence_can_finish_heading_reinspection():
    memory = measured_scene(np.eye(2), np.zeros(2))
    memory.people['viewer_a']['heading_source'] = 'body'
    memory.viewing_evidence[('viewer_a', 'tv')] = dict(confirmed=True, last=1.8)
    search = SocialSearch(lambda event: None)
    point = memory.people['viewer_a']['p']
    search.begin((0, 0, 'inspect_person', point, point, (), None), np.zeros(2), 1.)
    search.current.update(active=True, verify_heading_person='viewer_a')
    search.progress(memory, {}, {}, lambda a, b: True, 1.8)
    assert search.current['finish_requested']


def test_behind_screen_person_does_not_trigger_heading_verification():
    memory = measured_scene(np.eye(2), np.zeros(2))
    person = memory.people['viewer_a']
    person.update(p=np.array([0., 6.]), d=None, heading_source='unknown')
    memory.people = {0: person}
    search = SocialSearch(lambda event: None)
    search.update(memory, {}, {}, {}, lambda a, b: True, np.array([0., 5.]), 1.)
    assert search.current is None or search.current['kind'] != 'inspect_person'


def test_permuted_camera_people_keep_their_own_measured_directions():
    def observed(stamp, position, direction=None):
        return dict(p=np.asarray(position, float), d=direction, stamp=stamp,
                    since=0., hits=3, velocity=np.zeros(2), measurement_source='head')

    results = []
    for order in ((0, 1), (1, 0)):
        memory = ColorAttention()
        positions = [(-.9, 0.), (.9, 0.)]
        directions = [np.array([.3, 1.]), np.array([-.3, 1.])]
        cameras = {i: observed(1., positions[i]) for i in order}
        heads = {i: observed(1., positions[i], directions[i]/np.linalg.norm(directions[i])) for i in reversed(order)}
        memory.observe_people(cameras, (heads,), 1.)
        results.append({p['camera_id']: p['d'] for p in memory.people.values()})
    for ident in (0, 1):
        np.testing.assert_allclose(results[0][ident], results[1][ident])


def test_switching_body_to_head_requires_a_new_stable_window():
    memory = ColorAttention()
    camera = dict(p=np.zeros(2), stamp=1., since=0., hits=6, velocity=np.zeros(2))
    body = dict(p=np.zeros(2), d=np.array([0., 1.]), stamp=1., since=0., hits=6,
                measurement_source='body', heading_uncertainty_deg=20.)
    memory.observe_people({0: camera}, ({0: body},), 1.)
    camera['stamp'] = 1.4
    head = dict(body, stamp=1.4, since=1.1, hits=2, measurement_source='head')
    memory.observe_people({0: camera}, ({0: head},), 1.4)
    person = next(iter(memory.people.values()))
    assert person['heading_source'] == 'head'
    assert person['direction_hits'] == 2
    assert person['direction_since'] == 1.1


@pytest.mark.parametrize('angle', [0., 37., 90., 180., 270.])
@pytest.mark.parametrize('reflected', [False, True])
@pytest.mark.parametrize('side', ['right', 'left'])
def test_one_sided_metric_head_fit_recovers_forward_on_rotated_maps(angle, reflected, side):
    matrix = transform_xy(angle, reflected)
    model = {0: [0., .1, 0., .8], 14: [.032, .075, .03, .8],
             15: [-.032, .075, .03, .8], 16: [.075, 0., 0., .8], 17: [-.075, 0., 0., .8]}
    ids = (0, 14, 16) if side == 'right' else (0, 15, 17)
    mirrored = {0: 0, 14: 15, 15: 14, 16: 17, 17: 16}
    joints = {}
    for ident in ids:
        point = model[ident].copy()
        point[:2] = matrix @ np.asarray(point[:2])+[23., -11.]
        point[2] += 1.2
        joints[mirrored[ident] if reflected else ident] = point
    measured = orientation_measurement(joints)
    assert measured['method'] == 'rgbd_profile_fit'
    assert measured['quality'] >= .65
    np.testing.assert_allclose([math.cos(measured['heading']), math.sin(measured['heading'])],
                               matrix @ np.array([0., 1.]), atol=1e-9)
    assert measured['profile_fit']['rmse_m'] < 1e-9


def test_recorded_right_viewer_profile_has_a_measured_head_direction():
    # Capture 13.778s in Dynamic_RRT_16-11-2026_22h42m43s_188.6s.
    joints = {0: [.308700416, -3.689311670, 1.169869151, .62748456],
              14: [.349696952, -3.718469899, 1.205562606, .69272822],
              16: [.399673910, -3.780797140, 1.183381807, .60425758]}
    measured = orientation_measurement(joints)
    assert measured['method'] == 'rgbd_profile_fit'
    assert math.radians(85) < measured['heading'] < math.radians(115)
    assert measured['profile_fit']['rmse_m'] < .025
    assert measured['uncertainty_deg'] == 20.


def test_degenerate_and_implausible_one_sided_faces_remain_unknown():
    joints = {0: [0., .1, 1.2, .8], 14: [.032, .075, 1.23, .8], 16: [.075, 0., 1.2, .8]}
    joints[14] = joints[0].copy()
    assert fit_profile_orientation(joints) is None
    for point in joints.values():
        point[3] = .2
    assert fit_profile_orientation(joints) is None


def test_heading_verification_cannot_be_preempted_by_an_unrelated_viewer():
    memory = measured_scene(np.eye(2), np.zeros(2))
    point = memory.people['viewer_a']['p']
    memory.people['viewer_a'].update(d=None, heading_source='unknown')
    search = SocialSearch(lambda event: None)
    search.begin((0, 0, 'inspect_person', point, point, (), None), np.zeros(2), 1.)
    search.current.update(active=True, verify_heading_person='viewer_a')
    ident = search.current['id']
    search.update(memory, {}, {}, {}, lambda a, b: True, np.zeros(2), 1.2)
    assert search.current['id'] == ident
    assert search.current['kind'] == 'inspect_person'


@pytest.mark.parametrize('reflected', [False, True])
@pytest.mark.parametrize('reversed_order', [False, True])
def test_targeted_crop_prefers_full_person_over_a_duplicate_head_box(reflected, reversed_order):
    boxes = [(10., 20., 90., 190., .9), (20., 20., 55., 80., .9), (160., 20., 310., 190., .9)]
    points = [np.array([.3, 0.]), np.array([.02, 0.]), np.array([1.6, 0.])]
    matrix = transform_xy(37., reflected)
    points = [matrix @ p+[12., -8.] for p in points]
    if reflected:
        boxes = [(400.-x2, y1, 400.-x1, y2, score) for x1,y1,x2,y2,score in boxes]
    if reversed_order:
        boxes.reverse()
        points.reverse()
    index = focused_body_index(boxes, dict(enumerate(points)), np.array([12., -8.]))
    assert index == (2 if reversed_order else 0)
    assert focused_body_index(boxes, dict(enumerate(points)), np.array([30., 30.])) is None


def test_focused_pose_crop_keeps_the_configured_network_budget():
    class Net:
        calls = 0

        def setInput(self, blob):
            pass

        def forward(self):
            self.calls += 1
            maps = np.zeros((1, 18, 32, 32), np.float32)
            maps[:, :, 16, 16] = .8
            return maps

    net = Net()
    image = np.zeros((200, 240, 3), np.uint8)
    boxes = [(10., 10., 60., 140., .9), (70., 20., 120., 150., .9), (130., 40., 170., 130., .9)]
    for offset in range(3):
        result = estimate_bodies(net, image, boxes, maximum=1, offset=offset, priority_index=2)
        assert set(result) == {2}
    assert net.calls == 3


def test_two_supported_heading_captures_require_a_third_before_completion():
    memory = measured_scene(np.eye(2), np.zeros(2))
    person = memory.people['viewer_a']
    person.update(stamp=1.8, direction_stamp=1.8, direction_hits=2)
    events = []
    search = SocialSearch(events.append)
    point = person['p']
    search.begin((0, 0, 'inspect_person', point, point, (), None), np.zeros(2), 1.,
                 verify_heading_person='viewer_a')
    search.current['active'] = True
    search.progress(memory, {}, {}, lambda a, b: True, 1.8)
    assert not search.current['finish_requested']
    person.update(stamp=2.1, direction_stamp=2.1, direction_hits=3)
    search.progress(memory, {}, {}, lambda a, b: True, 2.1)
    assert search.current['finish_requested']
    assert events[-1]['command'] == 'complete'
