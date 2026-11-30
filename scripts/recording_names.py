"""Name completed recordings using measured simulation duration."""
from datetime import datetime
import json
import math
from pathlib import Path
import re
from zoneinfo import ZoneInfo


ESCAPE_RECORDING_NAMES = {
    'ne0': 'Accel-Robust-Rejoin',
    'ne1': 'Astar',
    'ne2': 'RRTstar',
    'ne3': 'SIPP-IP',
    'ne4': 'ST-RRT-Bidir',
    'ne5': 'T-MPC-Guidance',
    'ne6': 'ORCA',
    'ne7': 'AVO',
    'ne8': 'G-MPC',
    'ne9': 'Safe-Horizon',
    'ne10': 'CBF',
    'ne11': 'CCBS',
    'ne12': 'Formation-Merge',
}


def resolve_recording(folder):
    folder = Path(folder).resolve()
    if folder.exists():
        return folder
    alias = folder.parent / '.recording_aliases' / (folder.name + '.json')
    if not alias.is_file():
        return folder
    name = json.loads(alias.read_text())['name']
    if not isinstance(name, str) or Path(name).name != name or name in ('.', '..'):
        raise ValueError('Invalid recording alias')
    return folder.parent / name


def start_recording_name(folder):
    path = folder / 'scene.json'
    scene = json.loads(path.read_text())
    scene.setdefault('recording_started_local', datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat())
    temporary = path.with_suffix('.naming.tmp')
    temporary.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(path)


def simulation_duration(path):
    duration = 0.
    previous = None
    if not path.exists():
        return duration
    with path.open() as stream:
        for line in stream:
            if not line.endswith('\n'):
                continue
            try:
                row = json.loads(line)
                stamp = float(row['t'])
                epoch = row.get('epoch', 0)
            except (ValueError, TypeError, KeyError):
                continue
            if not math.isfinite(stamp) or stamp < 0:
                continue
            if previous is not None and previous[0] == epoch and stamp >= previous[1]:
                duration += stamp - previous[1]
            previous = (epoch, stamp)
    return duration


def finish_recording_name(folder):
    folder = resolve_recording(folder)
    scene_path = folder / 'scene.json'
    scene = json.loads(scene_path.read_text())
    if scene.get('recording_final_name') == folder.name:
        return folder
    started = datetime.fromisoformat(scene['recording_started_local'])
    world = scene.get('world', '')
    mode = {'social_dynamic': 'Dynamic', 'social_static': 'Static',
            'social_walkers': 'Walkers', 'social_conversations': 'Conversations',
            'social_corridor': 'Corridor',
            'street_intersection': 'Street'}.get(world, 'Simulation')
    backend = scene.get('navigation_backend', 'baseline')
    escape_mode = scene.get('escape_mode')
    global_route = scene.get('global_route') or {}
    if backend.startswith('compare'):
        algorithm = 'Paper' + str(int(scene['comparison_method']) + 2)
    elif backend.startswith('paper'):
        algorithm = 'Paper' + str(int(backend[5:]))
    elif len(backend) == 4 and backend.startswith('sp') and backend[2:].isascii() and backend[2:].isdigit():
        algorithm = backend.upper()
    elif (isinstance(global_route, dict)
          and re.fullmatch(r'd(?:[1-9]|1[01])', str(global_route.get('mode', '')))
          and re.fullmatch(r'[A-Za-z0-9]+', str(global_route.get('label', '')))):
        algorithm = f"{global_route['mode'].upper()}-{global_route['label']}"
        if scene.get('combined_route') and escape_mode in ESCAPE_RECORDING_NAMES:
            algorithm = f'{escape_mode.upper()}-{algorithm}'
    elif escape_mode in ESCAPE_RECORDING_NAMES:
        algorithm = ESCAPE_RECORDING_NAMES[escape_mode]
    else:
        algorithm = 'RRT' if scene.get('escape_planner') == 'space_time_rrt_star' else 'Astar'
    preset = (scene.get('benchmark_goal') or {}).get('preset')
    if preset in ('goal', 'goal1', 'goal2'):
        algorithm += '_' + preset.capitalize()
    if scene.get('fixed_escape_route'):
        algorithm += '_FixedRoute'
    duration = round(simulation_duration(folder / 'world_frames.jsonl'), 3)
    seconds = f'{duration:.3f}'.rstrip('0').rstrip('.')
    base = f'{mode}_{algorithm}_{started:%d-%m-%Y_%Hh%Mm%Ss}_{seconds}s'
    index = 1
    while True:
        name = base if index == 1 else f'{base}_{index:02d}'
        target = folder.parent / name
        try:
            target.mkdir()
            break
        except FileExistsError:
            index += 1
    try:
        aliases = folder.parent / '.recording_aliases'
        aliases.mkdir(exist_ok=True)
        alias = aliases / (folder.name + '.json')
        alias.write_text(json.dumps({'name': name}) + '\n')
        folder.rename(target)
    except OSError:
        target.rmdir()
        raise
    scene.update(recording_final_name=name, simulation_duration_s=duration)
    temporary = target / 'scene.naming.tmp'
    temporary.write_text(json.dumps(scene, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(target / 'scene.json')
    return target
