#!/usr/bin/env bash
# Select a simulation after build. The shared runner records every invocation.
set -eo pipefail
project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

map_name() {
  case "$1" in
    map1) printf '%s\n' dynamic ;;
    map2) printf '%s\n' static ;;
    map3) printf '%s\n' conversations ;;
    map4) printf '%s\n' walkers ;;
    map5) printf '%s\n' corridor ;;
    *) printf '%s\n' "$1" ;;
  esac
}

goal_name() {
  if [[ "$1" == goal0 ]]; then
    printf '%s\n' goal
  else
    printf '%s\n' "$1"
  fi
}

mode="${1:?Usage: bash scripts/run_simulation.sh map1..map5|ne0..ne12|d1..d11|nea-db-mapc-goald [arguments]}"
shift
mode="$(map_name "$mode")"
case "$mode" in
  ne*-d*-*-*)
    if [[ "$#" -ne 0 ||
          ! "$mode" =~ ^ne([0-9]|1[0-2])-d([0-9]|1[01])-(map[1-4]|dynamic|static|walkers|conversations)-(goal[012]?)$ ]]; then
      echo 'Use nea-db-mapc-goald with map1..map4 and goal0..goal2.' >&2
      exit 2
    fi
    escape_code="ne${BASH_REMATCH[1]}"
    planner_code="d${BASH_REMATCH[2]}"
    scene="$(map_name "${BASH_REMATCH[3]}")"
    goal_code="$(goal_name "${BASH_REMATCH[4]}")"
    if [[ "$planner_code" == d0 ]]; then
      echo 'd0 is reserved for synthesis after the two-map benchmark.' >&2
      exit 2
    fi
    exec bash "$project_dir/scripts/run_dynamic.sh" --profile "$scene" \
      --global-route "$planner_code" "$goal_code" "$escape_code" ;;
  ne[0-9]|ne1[0-2])
    if [[ "$#" -ge 2 && "$#" -le 3 && ( "$1" == --auto-goal || "$1" == --fixed-route ) ]]; then
      escape_args=("$1" "$(goal_name "$2")")
      if [[ "$#" -eq 3 ]]; then
        escape_args+=("$(map_name "$3")")
      fi
      set -- "${escape_args[@]}"
    fi
    exec bash "$project_dir/scripts/run_dynamic.sh" --profile corridor --escape-experiment "$mode" "$@" ;;
  d[1-9]|d1[01])
    scene="$(map_name "${1:-map2}")"
    goal_code="$(goal_name "${2:-goal0}")"
    if [[ "$#" -gt 2 || ( "$scene" != static && "$scene" != conversations ) ||
          ( "$goal_code" != goal && "$goal_code" != goal1 && "$goal_code" != goal2 ) ]]; then
      echo 'Usage: bash scripts/run_simulation.sh d1..d11 [map2|map3] [goal0|goal1|goal2]' >&2
      exit 2
    fi
    exec bash "$project_dir/scripts/run_dynamic.sh" --profile "$scene" --global-route "$mode" "$goal_code" ;;
  d0)
    echo 'd0 is reserved for synthesis after the two-map benchmark.' >&2
    exit 2 ;;
  dynamic|static|walkers|conversations|corridor)
    exec bash "$project_dir/scripts/run_dynamic.sh" --profile "$mode" "$@" ;;
  *) echo 'Unknown mode. Available: map1..map5, ne0..ne12, d1..d11, nea-db-mapc-goald' >&2; exit 2 ;;
esac
