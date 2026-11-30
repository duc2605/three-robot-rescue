#!/usr/bin/env python3
"""Generate three isolated social experiments using the shared scene assets."""

import copy
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from map_geometry import collision_shapes, rasterize
from replay_plugin_config import add_replay_plugin
from scene_geometry import Scene, element, pose, values


SPAWNS = dict(robot1=[3.5, -3.8, 1.57], robot2=[3.5, -3.0, 1.57],
              robot3=[3.5, -2.2, 1.57])
BOUNDS = [-10.0, -10.0, 10.0, 10.0]


def add_talking_person(scene, loops, name, x, y, facing, group, variant):
    loop = loops[variant]
    actor = element(scene.world, 'actor', name=name)
    pose(actor, (x, y, loop['height_offset']), facing + math.pi / 2)
    filename = 'model://person_talking/' + loop['mesh']
    element(element(actor, 'skin'), 'filename', filename)
    animation = element(actor, 'animation', name='talk')
    element(animation, 'filename', filename)
    element(animation, 'interpolate_x', 'false')
    script = element(actor, 'script')
    element(script, 'loop', 'true')
    element(script, 'auto_start', 'true')
    trajectory = element(script, 'trajectory', id='0', type='talk', tension='1')
    for time in (0, loop['duration']):
        waypoint = element(trajectory, 'waypoint')
        element(waypoint, 'time', time)
        pose(waypoint)
    link = scene.model(name + '_contact', (x, y, 0))
    collision = element(link, 'collision', name='body_contact')
    pose(collision, (0, 0, 0.87))
    cylinder = element(element(collision, 'geometry'), 'cylinder')
    element(cylinder, 'radius', 0.30)
    element(cylinder, 'length', 1.74)
    scene.people.append(dict(name=name, x=x, y=y, yaw=facing, group=group,
                             activity='scripted_conversation_gestures', radius=0.30,
                             height=1.74, posture='standing', animation=variant))


def walkers(scene):
    motions = []
    loops = (
        (2.2, 0.40, 0.0), (3.7, 0.50, math.pi / 2),
        (5.2, 0.60, math.pi), (6.7, 0.70, 3 * math.pi / 2),
        (2.95, 0.45, 2.35), (4.45, 0.55, 0.30),
        (5.95, 0.65, 3.40), (7.45, 0.72, -1.20),
    )
    for index, (radius, speed, initial_angle) in enumerate(loops):
        name = f'walker_{index + 1}'
        direction = 1 if index % 2 == 0 else -1
        # Equal-length chords give a constant translational speed. The final
        # position and orientation match the first at the periodic boundary.
        segment_length = 2 * radius * math.sin(math.pi / 72)
        period = 72 * segment_length / speed
        keys = []
        for step in range(73):
            angle = initial_angle + direction * 2 * math.pi * step / 72
            yaw = angle + direction * math.pi / 2
            keys.append([period * step / 72, radius * math.cos(angle),
                         radius * math.sin(angle), 0.0, yaw])
        scene.person(name, *keys[0][1:3], keys[0][4], 'walking', name)
        motions.append(dict(model=name, start=0.0, end=period, period=period,
                            speed_mps=speed, keyframes=keys))
    return motions, [], [0.0, 7.5]


def conversations(scene, package):
    loops = json.loads((package / 'models/person_talking/loops.json').read_text())
    groups = [
        ('near_pair', (0.7, 0.5), [(0.0, 0.0), (1.4, 0.0)]),
        ('talk_group', (-2.0, 3.6), [(-3.0, 3.0), (-1.0, 3.0), (-2.0, 4.6)]),
        ('far_pair', (3.7, 4.4), [(3.0, 4.0), (4.4, 4.0)]),
        ('west_trio', (-4.1, -4.0), [(-5.0, -4.4), (-3.3, -4.4), (-4.1, -3.0)]),
        ('upper_pair', (-5.2, 1.6), [(-6.0, 1.0), (-4.4, 1.0)]),
        ('east_trio', (6.0, 1.3), [(5.2, 0.6), (6.8, 0.6), (6.0, 2.0)]),
    ]
    zones = []
    for group, focus, members in groups:
        for index, (x, y) in enumerate(members):
            facing = math.atan2(focus[1] - y, focus[0] - x)
            add_talking_person(scene, loops, f'{group}_{index + 1}', x, y,
                               facing, group, 'a' if index % 2 == 0 else 'b')
        xs, ys = zip(*members)
        zones.append(dict(name=group, center=[(min(xs) + max(xs)) / 2,
                                              (min(ys) + max(ys)) / 2],
                          activity='scripted_conversation_gestures',
                          size=[max(xs) - min(xs) + 1, max(ys) - min(ys) + 1],
                          color=[0.9, 0.5, 0.1]))
    return [], zones, [-4.0, 7.5]


def corridor(scene):
    color = (0.43, 0.47, 0.50, 1)
    for name, x, y, sx, sy in (
        ('wall_left', 2.15, 0.0, 0.30, 18.0),
        ('wall_right', 4.85, 0.0, 0.30, 18.0),
        ('wall_south', 3.5, -8.85, 2.4, 0.30),
        ('wall_north', 3.5, 8.85, 2.4, 0.30),
    ):
        scene.box(name, x, y, sx, sy, 1.2, color, annotate=True)
    motions = []
    for index in range(4):
        name = f'corridor_walker_{index + 1}'
        northbound = index % 2 == 0
        x = 3.15 if northbound else 3.85
        start_y, finish_y = (-8.1, 8.1) if northbound else (8.1, -8.1)
        yaw = math.pi / 2 if northbound else -math.pi / 2
        scene.person(name, x, start_y, yaw, 'walking', name)
        # Hidden people re-enter through the ends, never through the walls.
        if index:
            scene.world.find(f"model[@name='{name}']/pose").text = '0 0 -50 0 0 0'
        motions.append(dict(model=name, start=0.0, end=27.0, period=40.0,
                            delay=10.0 * index, speed_mps=0.6,
                            keyframes=[[0.0, x, start_y, 0.0, yaw],
                                       [27.0, x, finish_y, 0.0, yaw]]))
    return motions, [], [3.5, 7.0]


def generate(package, mode):
    world_name = 'social_' + mode
    scene = Scene()
    scene.world.set('name', world_name)
    scene.core()
    for size in scene.world.findall("model[@name='ground_plane']/link/*/geometry/plane/size"):
        size.text = '20 20'
    if mode == 'walkers':
        motions, zones, goal = walkers(scene)
    elif mode == 'conversations':
        motions, zones, goal = conversations(scene, package)
    elif mode == 'corridor':
        motions, zones, goal = corridor(scene)
    else:
        raise ValueError(f'Unknown isolated scene {mode}')
    if motions:
        plugin = element(scene.world, 'plugin', filename='libsocial_scenario_motion.so',
                         name='rescue::SocialScenarioMotion')
        for motion in motions:
            entry = element(plugin, 'motion')
            for field in ('model', 'start', 'end', 'period', 'delay'):
                if field in motion:
                    element(entry, field, motion[field])
            for time, x, y, z, yaw in motion['keyframes']:
                key = element(entry, 'key')
                element(key, 'time', time)
                element(key, 'pose', values((x, y, z, 0, 0, yaw)))
    add_replay_plugin(scene.world)
    ET.indent(scene.root, space='  ')
    ET.ElementTree(scene.root).write(package / f'worlds/{world_name}.sdf',
                                     encoding='utf-8', xml_declaration=True)
    physical = copy.deepcopy(scene.root)
    for entry in list(physical.find('world')):
        if entry.tag != 'model' or not entry.get('name', '').startswith('wall_'):
            physical.find('world').remove(entry)
    pixels, _ = rasterize(collision_shapes(physical), 400, 400, -10, -10, 0.05)
    (package / f'map/{world_name}.pgm').write_bytes(b'P5\n400 400\n255\n' + pixels)
    (package / f'map/{world_name}.yaml').write_text(
        f'image: {world_name}.pgm\nmode: trinary\nresolution: 0.05\n'
        'origin: [-10.0, -10.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n')
    manifest = dict(world=world_name, frame_id='map', bounds=BOUNDS,
                    annotation_source='authored_scenario_ground_truth_not_camera_detection',
                    map_contains_people=False, map_contains_social_zones=False,
                    people=scene.people, obstacles=scene.obstacles, zones=zones,
                    motions=motions, spawn_poses=SPAWNS, suggested_goal=goal)
    (package / f'config/{world_name}_scene.json').write_text(json.dumps(manifest, indent=2) + '\n')
    bridge = (package / 'config/gz_bridge/social_dynamic_bridge.yaml').read_text()
    (package / f'config/gz_bridge/{world_name}_bridge.yaml').write_text(
        bridge.replace('social_dynamic', world_name))
    print(f'Generated {world_name}: {len(scene.people)} people, {len(scene.obstacles)} walls')


if __name__ == '__main__':
    package = Path(__file__).resolve().parents[1]
    for mode in ('walkers', 'conversations', 'corridor'):
        generate(package, mode)
