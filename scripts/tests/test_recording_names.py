"""Recording names follow simulated duration and preserve viewer lookup."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recording_names import finish_recording_name, resolve_recording, simulation_duration


def recording(root, name, backend='baseline', **extra):
    folder = root / name
    folder.mkdir()
    scene = dict(world='social_dynamic', navigation_backend=backend,
                 escape_planner='space_time_rrt_star',
                 recording_started_local='2026-11-16T15:32:38+07:00', **extra)
    (folder / 'scene.json').write_text(json.dumps(scene))
    (folder / 'world_frames.jsonl').write_text('\n'.join(
        json.dumps(dict(t=t, epoch=0)) for t in (0., 60., 120.)) + '\n')
    return folder


def test_finished_name_and_original_viewer_path(tmp_path):
    original = recording(tmp_path, 'temporary')
    final = finish_recording_name(original)
    assert final.name == 'Dynamic_RRT_16-11-2026_15h32m38s_120s'
    assert resolve_recording(original) == final
    assert (final / 'world_frames.jsonl').exists()
    assert finish_recording_name(final) == final


def test_collision_keeps_both_recordings(tmp_path):
    first = finish_recording_name(recording(tmp_path, 'first'))
    second = finish_recording_name(recording(tmp_path, 'second'))
    assert first.exists()
    assert second.name == 'Dynamic_RRT_16-11-2026_15h32m38s_120s_02'


def test_paper_name_uses_project_number(tmp_path):
    final = finish_recording_name(recording(tmp_path, 'paper', 'compare03', comparison_method=3))
    assert final.name == 'Dynamic_Paper5_16-11-2026_15h32m38s_120s'


def test_numbered_escape_name_includes_algorithm_and_auto_goal(tmp_path):
    cases = (
        ('ne0', {'preset': 'goal'}, 'Accel-Robust-Rejoin_Goal'),
        ('ne1', {'preset': 'goal'}, 'Astar_Goal'),
        ('ne2', {'preset': 'goal1'}, 'RRTstar_Goal1'),
        ('ne2', {'preset': 'goal2'}, 'RRTstar_Goal2'),
        ('ne12', None, 'Formation-Merge'),
    )
    for index, (mode, goal, label) in enumerate(cases):
        original = recording(tmp_path, f'run_{index}', escape_mode=mode, benchmark_goal=goal)
        final = finish_recording_name(original)
        assert final.name == f'Dynamic_{label}_16-11-2026_15h32m38s_120s'
        assert resolve_recording(original) == final
        scene = json.loads((final / 'scene.json').read_text())
        assert scene['escape_mode'] == mode
        assert scene['benchmark_goal'] == goal


@pytest.mark.parametrize('combined, label', [
    ('ne7-d3-dynamic-goal2', 'NE7-D3-ADStar'),
    (None, 'D3-ADStar'),
])
def test_global_benchmark_and_combined_names(tmp_path, combined, label):
    original = recording(tmp_path, 'global', escape_mode='ne7' if combined else 'ne0',
                         global_route={'mode': 'd3', 'label': 'ADStar'},
                         combined_route=combined, benchmark_goal={'preset': 'goal2'})
    final = finish_recording_name(original)
    assert final.name == f'Dynamic_{label}_Goal2_16-11-2026_15h32m38s_120s'
    assert resolve_recording(original) == final


def test_simulated_time_reset_pause_and_incomplete_line(tmp_path):
    path = tmp_path / 'world_frames.jsonl'
    rows = [(0, 10), (0, 20), (0, 20), (1, 0), (1, 5)]
    path.write_text(''.join(json.dumps(dict(epoch=e, t=t))+'\n' for e, t in rows)
                    + '{"t":999')
    assert simulation_duration(path) == 15.


def test_live_viewer_follows_finalized_directory(tmp_path, monkeypatch):
    import view_replay
    root = tmp_path / 'recordings'
    root.mkdir()
    original = recording(root, 'live')
    monkeypatch.setattr(view_replay, 'ROOT', tmp_path)
    assert view_replay.available_recordings(original)[''] == original
    final = finish_recording_name(original)
    assert view_replay.available_recordings(original)[''] == final
