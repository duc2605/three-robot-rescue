#!/usr/bin/env bash
# Shared runner: every invocation records into a fresh directory unless one is supplied.
set -eo pipefail
project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"
if [[ ! -f install/setup.bash ]]; then
  echo 'Build the two packages first; see README.md.' >&2
  exit 1
fi
source /opt/ros/humble/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-31}"
export QT_QPA_PLATFORM=xcb
# Each invocation selects its own recording; never inherit a previous session.
unset SOCIAL_REPLAY_DIRECTORY SOCIAL_STOP_DIAGNOSTICS_DIRECTORY
profile="dynamic"
launch_file="social_dynamic.launch.py"
default_scene="dynamic"
combined_route=""
if [[ "${1:-}" == "--profile" ]]; then
  profile="${2:-}"
  case "$profile" in
    dynamic) ;;
    static) launch_file="social_static.launch.py"; default_scene="static" ;;
    walkers|conversations|corridor)
      launch_file="social_navigation.launch.py"; default_scene="$profile" ;;
    *) echo 'Unknown runner profile' >&2; exit 2 ;;
  esac
  shift 2
fi
if [[ "${1:-}" == "--global-route" ]]; then
  mode="${2:-}"
  preset="${3:-}"
  if [[ "$#" -lt 3 || "$#" -gt 4 || ! "$mode" =~ ^d([1-9]|1[01])$ ||
        ! "$preset" =~ ^goal[12]?$ ]]; then
    echo 'Use run_simulation.sh d1..d11 [static|conversations] [goal|goal1|goal2]' >&2
    exit 2
  fi
  escape_code=ne0
  if [[ "$#" -eq 4 ]]; then
    escape_code="$4"
    if [[ ! "$escape_code" =~ ^ne([0-9]|1[0-2])$ ||
          ! "$profile" =~ ^(dynamic|static|walkers|conversations)$ ]]; then
      echo 'Use run_simulation.sh neN-dN-map-goal with dynamic, static, walkers or conversations.' >&2
      exit 2
    fi
    combined_route="$escape_code-$mode-$profile-$preset"
  elif [[ "$profile" != static && "$profile" != conversations ]]; then
    echo 'D benchmarks use static or conversations.' >&2
    exit 2
  fi
  if [[ "$mode" == d10 || "$mode" == d11 ]]; then
    if ! /usr/bin/python3 -c 'import scipy'; then
      echo 'Install SciPy for D10/D11 with: sudo apt install -y python3-scipy' >&2
      exit 2
    fi
  fi
  escape_method="$(/usr/bin/python3 - "$escape_code" <<'PYTHON'
import sys
from social_navigation_planner.escape_methods import METHODS
print(METHODS[sys.argv[1]])
PYTHON
)"
  scene_args=()
  if [[ "$profile" != dynamic ]]; then
    launch_file=social_navigation.launch.py
    scene_args=(social_scene:="$profile")
  fi
  recording_prefix="${combined_route:-${mode}_${profile}}"
  set -- --diagnose-stop "recordings/${recording_prefix}_$(date +%Y%m%d_%H%M%S_%N)_$$" \
    "${scene_args[@]}" global_route_mode:="$mode" escape_planner:="$escape_method" \
    fixed_escape_route:=off escape_benchmark_goal:=true auto_goal_preset:="$preset" \
    leader_camera:=true person_detection:=true head_pose_enabled:=true body_pose_enabled:=true \
    social_avoidance:=true social_observation:=true social_auto_observe:=true
fi
if [[ "${1:-}" == "--escape-experiment" ]]; then
  if [[ "$profile" != "corridor" || "$#" -lt 2 || "$#" -gt 5 ||
        ( "$#" -ge 3 && "$3" != "--auto-goal" && "$3" != "--fixed-route" ) ]]; then
    echo 'Usage: bash scripts/run_simulation.sh ne0..ne12 [--auto-goal|--fixed-route [goal|goal1|goal2] [dynamic|static|walkers|conversations]]' >&2
    exit 2
  fi
  escape_mode="$2"
  goal_preset="${4:-goal}"
  benchmark_world="${5:-dynamic}"
  escape_method="$(/usr/bin/python3 - "$escape_mode" "$goal_preset" "$benchmark_world" <<'PYTHON'
import sys
from social_navigation_planner.escape_methods import BENCHMARK_WORLD_GOALS, METHODS
if sys.argv[2] not in BENCHMARK_WORLD_GOALS.get(sys.argv[3], {}):
    raise SystemExit('Select goal, goal1 or goal2 on dynamic, static, walkers or conversations.')
try:
    print(METHODS[sys.argv[1]])
except KeyError:
    raise SystemExit('Select ne0..ne12')
PYTHON
)"
  goal_options=(start_on_goal:=true)
  observation_options=(social_observation:=true social_auto_observe:=true)
  if [[ "${3:-}" == "--auto-goal" || "${3:-}" == "--fixed-route" ]]; then
    profile="$benchmark_world"
    default_scene="$benchmark_world"
    goal_options=(escape_benchmark_goal:=true auto_goal_preset:="$goal_preset")
    if [[ "$3" == "--fixed-route" ]]; then
      goal_options+=(fixed_escape_route:="$benchmark_world/$goal_preset")
      observation_options=(social_observation:=false social_auto_observe:=false)
    fi
    if [[ "$benchmark_world" == dynamic ]]; then
      launch_file=social_dynamic.launch.py
    else
      launch_file=social_navigation.launch.py
      if [[ "$benchmark_world" == static ]]; then
        goal_options+=(social_scene:=static)
      fi
    fi
  fi
  escape_args=(--diagnose-stop "recordings/${escape_mode}_${default_scene}_$(date +%Y%m%d_%H%M%S_%N)_$$"
    escape_planner:="$escape_method" escape_random_seed:=0 "${goal_options[@]}")
  set -- "${escape_args[@]}" \
    leader_camera:=true person_detection:=true head_pose_enabled:=true body_pose_enabled:=true \
    social_avoidance:=true "${observation_options[@]}"
fi

# Default path is unique, visible to the user, and never overwrites old data.
if [[ "${1:-}" != "--record-replay" && "${1:-}" != "--diagnose-stop" ]]; then
  set -- --diagnose-stop "recordings/${profile}_$(date +%Y%m%d_%H%M%S_%N)_$$" "$@"
fi
diagnose_stop=false
if [[ "${1:-}" == "--record-replay" || "${1:-}" == "--diagnose-stop" ]]; then
  [[ "$1" == "--diagnose-stop" ]] && diagnose_stop=true
  if [[ -z "${2:-}" ]]; then
    echo 'Usage: run_dynamic.sh [--record-replay|--diagnose-stop] NEW_DIRECTORY [launch arguments]' >&2
    exit 2
  fi
  replay_directory="$2"
  shift 2
  /usr/bin/python3 - "$replay_directory" "$profile" "$default_scene" "$combined_route" "$@" <<'PYTHON'
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd() / 'scripts'))
from replay_data import make_scene
folder = Path(sys.argv[1]).resolve()
args = sys.argv[5:]
world = next((a.split(':=',1)[1] for a in reversed(args) if a.startswith('social_scene:=')), sys.argv[3])
if world not in ('static', 'dynamic', 'walkers', 'conversations', 'corridor'):
    raise SystemExit('Unknown social_scene')
if world != sys.argv[3]:
    raise SystemExit('Select the baseline scene with its matching runner profile')
scene = make_scene(Path.cwd(), 'social_' + world)
scene['run_profile'] = sys.argv[2]
scene['navigation_backend'] = 'baseline'
scene['sensor_replay'] = {'version':1,'stream':'navigation.jsonl','source':'ROS scans and planner outputs; replay/evaluation only'}
scene['perception_replay'] = {'stream':'perception.jsonl','camera':'raw JPEG max10Hz, detection max2Hz; timestamped MP4 prepared after stop','social':'published social marker snapshots'}
scene['leader'] = next((arg.split(':=', 1)[1] for arg in reversed(args) if arg.startswith('leader_robot:=')), 'robot3')
from social_navigation_planner.escape_methods import (
    BENCHMARK_GOAL_TIME, BENCHMARK_WORLD_GOALS, ESCAPE_PLANNERS, METHODS, benchmark_reference_route,
)
global_mode = next((a.split(':=', 1)[1] for a in reversed(args)
                    if a.startswith('global_route_mode:=')), 'off')
if global_mode != 'off':
    from social_navigation_planner.global_route_methods import (
        GLOBAL_ROUTES, GLOBAL_ROUTE_SEED, GLOBAL_ROUTE_WALL_BUDGET,
    )
    label, adaptation = GLOBAL_ROUTES[global_mode]
    scene['global_route'] = dict(mode=global_mode, label=label, adaptation=adaptation,
                                 wall_budget_s=GLOBAL_ROUTE_WALL_BUDGET,
                                 seed=GLOBAL_ROUTE_SEED if global_mode == 'd10' else None,
                                 stream='navigation.jsonl', kind='global_plan')
scene['escape_planner'] = next((a.split(':=',1)[1] for a in reversed(args) if a.startswith('escape_planner:=')), 'astar')
if scene['escape_planner'] not in ESCAPE_PLANNERS:
    raise SystemExit('Unknown escape_planner')
scene['escape_random_seed'] = int(next((a.split(':=',1)[1] for a in reversed(args) if a.startswith('escape_random_seed:=')), '0'))
manual_start = 'start_on_goal:=true' in args
benchmark = 'escape_benchmark_goal:=true' in args and not manual_start
if manual_start or benchmark or scene['escape_planner'] not in ('astar', 'space_time_rrt_star'):
    scene['escape_mode'] = next(name for name, method in METHODS.items()
                                if method == scene['escape_planner'])
if benchmark:
    preset = next((a.split(':=', 1)[1] for a in reversed(args)
                   if a.startswith('auto_goal_preset:=')), 'goal')
    if preset not in BENCHMARK_WORLD_GOALS.get(world, {}):
        raise SystemExit(f'Unknown auto goal preset: {preset}')
    x, y = BENCHMARK_WORLD_GOALS[world][preset]
    scene['benchmark_goal'] = dict(preset=preset, x=x, y=y, yaw=0.,
                                   simulation_seconds=BENCHMARK_GOAL_TIME, frame='map')
    if scene['leader'] == 'robot3':
        scene['benchmark_reference_route'] = benchmark_reference_route(world, preset)
fixed_route = next((a.split(':=', 1)[1] for a in reversed(args)
                    if a.startswith('fixed_escape_route:=')), 'off')
if fixed_route != 'off':
    if not benchmark or fixed_route != f'{world}/{preset}' or 'benchmark_reference_route' not in scene:
        raise SystemExit('Fixed route requires the robot3 benchmark with a matching map and auto goal')
    scene['fixed_escape_route'] = fixed_route
if manual_start:
    scene['start_on_goal'] = True
if sys.argv[4]:
    scene['combined_route'] = sys.argv[4]

# Refuse to overwrite any existing recording.
folder.mkdir(parents=True, exist_ok=False)
(folder / 'scene.json').write_text(json.dumps(scene, ensure_ascii=False, indent=2) + '\n')
PYTHON
  export SOCIAL_REPLAY_DIRECTORY="$(realpath "$replay_directory")"
  echo "Pose replay recording: $SOCIAL_REPLAY_DIRECTORY"
  printf 'Open this recording in another terminal: python3 scripts/view_replay.py --session %q\n' "$SOCIAL_REPLAY_DIRECTORY"
  if [[ "$diagnose_stop" == true ]]; then
    export SOCIAL_STOP_DIAGNOSTICS_DIRECTORY="$SOCIAL_REPLAY_DIRECTORY"
    /usr/bin/python3 - "$SOCIAL_STOP_DIAGNOSTICS_DIRECTORY" "$profile" "$@" <<'PYTHON'
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
args = sys.argv[3:]
sources = {}
names = ['dstar_mpc_controller', 'stop_diagnostics', 'moving_obstacles', 'local_escape', 'space_time_rrt_star', 'scan_pose_history', 'robot_motion',
         'escape_methods', 'escape_experiments', 'orca']
if 'escape_benchmark_goal:=true' in args:
    names += ['escape_benchmark_goal']
if any(a.startswith('fixed_escape_route:=') and a != 'fixed_escape_route:=off' for a in args):
    names += ['fixed_route_progress']
if 'escape_benchmark_goal' in names:
    names += ['escape_reference_routes']
if any(a.startswith('global_route_mode:=d') for a in args):
    names += ['global_route_methods', 'global_route_grid', 'global_route_geometry',
              'global_route_incremental', 'global_routes']
if 'start_on_goal:=true' in args:
    names += ['simulation_goal_start']
for name in names:
    spec = importlib.util.find_spec('social_navigation_planner.' + name)
    if spec is None or spec.origin is None:
        raise SystemExit('Build social_navigation_planner before enabling diagnostics')
    source = Path(spec.origin).resolve()
    sources[name] = {'path': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}
config = {'mode': 'manual_stop_diagnostics', 'sources': sources,
          'pre_wall_seconds': 3, 'post_recovery_wall_seconds': 5,
          'maximum_samples_per_wall_second': 10, 'maximum_bytes_per_stream': 20*1024*1024,
          'raw_camera_pixels_saved': False, 'full_lidar_ranges_saved': True,
          'stop_streams_full_lidar_ranges_saved': False,
          'raw_lidar_replay_stream': 'navigation.jsonl'}
config['run_profile'] = sys.argv[2]
config['navigation_backend'] = 'baseline'
config['escape_planner'] = next((a.split(':=',1)[1] for a in reversed(args) if a.startswith('escape_planner:=')), 'astar')
config['escape_random_seed'] = int(next((a.split(':=',1)[1] for a in reversed(args) if a.startswith('escape_random_seed:=')), '0'))
config['escape_search_limits'] = dict(radius_m=.8,horizon_s=3.,wall_budget_s=.015,max_expansions_per_pass=160)
scene = json.loads((Path(sys.argv[1]) / 'scene.json').read_text())
if 'escape_mode' in scene:
    config['escape_mode'] = scene['escape_mode']
if 'benchmark_goal' in scene:
    config['benchmark_goal'] = scene['benchmark_goal']
if 'global_route' in scene:
    config['global_route'] = scene['global_route']
if 'combined_route' in scene:
    config['combined_route'] = scene['combined_route']
if 'fixed_escape_route' in scene:
    config['fixed_escape_route'] = scene['fixed_escape_route']
if 'start_on_goal' in scene:
    config['start_on_goal'] = scene['start_on_goal']

(Path(sys.argv[1]) / 'diagnostics_config.json').write_text(json.dumps(config, indent=2) + '\n')
PYTHON
    echo "Stop diagnosis enabled: $SOCIAL_STOP_DIAGNOSTICS_DIRECTORY/stop_*.jsonl"
  fi
fi
# The supervisor forwards Ctrl+C to ROS, finalizes window/camera videos, and
# uses a separate process; no screen capture or encoding runs in control ticks.
run_launch() {
  if [[ -n "${SOCIAL_REPLAY_DIRECTORY:-}" ]]; then
    exec /usr/bin/python3 scripts/record_replay_media.py --session "$SOCIAL_REPLAY_DIRECTORY" -- "$@"
  fi
  exec "$@"
}
if [[ "$profile" == "walkers" || "$profile" == "conversations" || "$profile" == "corridor" ]]; then
  run_launch ros2 launch social_navigation_sim "$launch_file" \
    social_scene:="$default_scene" rviz_rendering:=intel gazebo_rendering:=intel "$@"
fi
run_launch ros2 launch social_navigation_sim "$launch_file" \
  rviz_rendering:=intel gazebo_rendering:=intel "$@"
