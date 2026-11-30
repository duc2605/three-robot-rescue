"""Focused coverage for the isolated scenes and staggered motion timing."""

import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / 'scripts'))
from scenario_motion import sample_motion


def scene(mode):
    return json.loads((PACKAGE / f'config/social_{mode}_scene.json').read_text())


def test_delay_defaults_to_legacy_periodic_behavior():
    motion = dict(start=1.0, end=3.0, period=5.0,
                  keyframes=[[1.0, 0.0, 0.0, 0.0, 0.0], [3.0, 2.0, 0.0, 0.0, 0.0]])
    assert sample_motion(motion, 0.0) is None
    assert sample_motion(motion, 2.0) == [1.0, 0.0, 0.0, 0.0]
    assert sample_motion(motion, 7.0) == sample_motion(motion, 2.0)
    assert sample_motion(motion, 3.0) is None


def test_corridor_admits_one_person_every_ten_simulation_seconds():
    motions = scene('corridor')['motions']
    for index in range(13):
        now = index * 10.0
        entering = [m for m in motions if sample_motion(m, now) == m['keyframes'][0][1:]]
        assert len(entering) == 1
        assert entering[0]['keyframes'][0][2] == (-8.1 if index % 2 == 0 else 8.1)
    assert sample_motion(motions[1], 9.99) is None
    assert sample_motion(motions[1], 10.0) is not None
    assert sample_motion(motions[1], 37.0) is None
    assert sample_motion(motions[1], 50.0) is not None


def test_open_maps_contain_only_people_and_floor():
    for mode, count in [('walkers', 8), ('conversations', 15)]:
        manifest = scene(mode)
        assert len(manifest['people']) == count
        assert manifest['obstacles'] == []
        assert not manifest['map_contains_people']
        assert not manifest['map_contains_social_zones']
        pgm = (PACKAGE / f'map/social_{mode}.pgm').read_bytes().split(b'\n', 3)
        assert pgm[:3] == [b'P5', b'400 400', b'255']
        assert pgm[3] == bytes([255]) * 160000
        world = ET.parse(PACKAGE / f'worlds/social_{mode}.sdf').getroot().find('world')
        people = {p['name'] for p in manifest['people']}
        for model in world.findall('model'):
            name = model.get('name')
            assert name == 'ground_plane' or name.removesuffix('_contact') in people


def test_walkers_have_closed_routes_and_forward_headings():
    for motion in scene('walkers')['motions']:
        first, last = motion['keyframes'][0], motion['keyframes'][-1]
        assert math.dist(first[1:4], last[1:4]) < 1e-8
        assert math.cos(first[4] - last[4]) > 0.999999
        for a, b in zip(motion['keyframes'], motion['keyframes'][1:]):
            dt = b[0] - a[0]
            speed = math.dist(a[1:4], b[1:4]) / dt
            assert abs(speed - motion['speed_mps']) < 1e-8
            bearing = math.atan2(b[2] - a[2], b[1] - a[1])
            assert math.cos(bearing - a[4]) > 0.99


def test_corridor_walls_enclose_actual_robot_spawns():
    manifest = scene('corridor')
    assert len(manifest['obstacles']) == 4
    for x, y, _ in manifest['spawn_poses'].values():
        assert 2.3 + 0.15 < x < 4.7 - 0.15
        assert -8.7 + 0.15 < y < 8.7 - 0.15
