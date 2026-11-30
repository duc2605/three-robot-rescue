"""Regression cases for fixed screens and bounded viewing uncertainty."""
import sys
from pathlib import Path
import math
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from color_attention import ColorAttention


def screen():
    return dict(p=np.array([0., 3.]), stamp=1., since=0., hits=4, source='tv',
                footprint=np.array([[-.7, 3.], [.7, 3.]]), front=np.array([0., -1.]),
                display_confirmed=True, geometry_stamp=1.)


def test_fixed_screen_retains_geometry_without_refreshing_capture():
    memory = ColorAttention()
    memory.objects['tv'] = screen()
    memory.prune(200.)
    assert memory.objects['tv']['stamp'] == 1.
    assert memory.objects['tv']['footprint'] is not None


def test_heading_cone_accepts_small_error_but_rejects_backside():
    memory = ColorAttention()
    person = dict(p=np.array([0., 0.]), d=np.array([.3, 1.]), heading_uncertainty_deg=12.)
    assert math.isfinite(memory.viewing_angle(person, screen()))
    person.update(p=np.array([0., 6.]), d=np.array([0., -1.]))
    assert memory.viewing_assessment(person, screen())[1] == 'behind_screen'


def test_missing_heading_remains_explicit():
    assert ColorAttention().viewing_assessment(dict(p=np.zeros(2), d=None), screen())[1] == 'person_heading_missing'


def viewer_memory():
    memory = ColorAttention()
    memory.objects['tv'] = screen()
    memory.people[0] = dict(p=np.zeros(2), d=np.array([1., 0.]),
                            stamp=1., direction_stamp=1., heading_source='head')
    return memory, ('viewing_tv', 0, 'tv')


def test_repeated_timer_ticks_and_one_heading_outlier_keep_cached_region():
    memory, key = viewer_memory()
    memory.invalidated.add(0)  # A changed heading retains the person identity.
    for now in (1., 1.1, 1.3, 1.6):
        assert not memory.contradicted(key, lambda a, b: True, now)
    assert memory.tv_contradictions[key]['hits'] == 1


def test_three_distinct_contradictory_captures_over_six_tenths_remove_region():
    memory, key = viewer_memory()
    for stamp, expected in ((1., False), (1.3, False), (1.7, True)):
        memory.people[0].update(stamp=stamp, direction_stamp=stamp)
        assert memory.contradicted(key, lambda a, b: True, stamp) is expected


def test_supported_heading_resets_pending_verification():
    memory, key = viewer_memory()
    assert not memory.contradicted(key, lambda a, b: True, 1.)
    memory.people[0].update(d=np.array([0., 1.]), stamp=1.4, direction_stamp=1.4)
    assert not memory.contradicted(key, lambda a, b: True, 1.4)
    assert key not in memory.tv_contradictions
    memory.people[0].update(d=np.array([1., 0.]), stamp=1.8, direction_stamp=1.8)
    assert not memory.contradicted(key, lambda a, b: True, 1.8)
    assert memory.tv_contradictions[key]['hits'] == 1


def test_stale_heading_cannot_confirm_removal_and_departure_still_retires_region():
    memory, key = viewer_memory()
    assert not memory.contradicted(key, lambda a, b: True, 5.)
    assert key not in memory.tv_contradictions
    memory.people.clear()
    memory.invalidated.add(0)
    assert memory.contradicted(key, lambda a, b: True, 5.)


def test_body_heading_cannot_delete_confirmed_viewing_region():
    memory, key = viewer_memory()
    memory.people[0]['heading_source'] = 'body'
    for stamp in (1., 1.4, 1.8, 2.2):
        memory.people[0].update(stamp=stamp, direction_stamp=stamp)
        assert not memory.contradicted(key, lambda a, b: True, stamp)
    assert memory.tv_contradictions[key]['reason'] == 'head_verification_required'
