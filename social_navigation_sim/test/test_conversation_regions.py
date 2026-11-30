"""Conversation boundaries require fresh reciprocal, distinct captures."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from color_attention import ColorAttention


def memory_with_people(points, headings):
    memory = ColorAttention()
    for ident, (point, heading) in enumerate(zip(points, headings)):
        direction = None if heading is None else np.asarray(heading, dtype=float)
        if direction is not None:
            direction /= np.linalg.norm(direction)
        memory.people[ident] = dict(p=np.asarray(point, dtype=float), d=direction,
                                    stamp=1., direction_stamp=1.)
    return memory


def capture(memory, stamp):
    for person in memory.people.values():
        person.update(stamp=stamp, direction_stamp=stamp)
    memory.prune(stamp)
    return memory.regions(lambda a, b: True, .4)


def test_repeated_timer_calls_do_not_confirm_pair():
    memory = memory_with_people([(0., 0.), (1., 0.)], [(1., 0.), (-1., 0.)])
    for _ in range(20):
        assert not capture(memory, 1.)
    assert not capture(memory, 1.3)
    assert capture(memory, 1.7)


def test_one_measured_heading_can_confirm_pair_without_inventing_peer_heading():
    memory = memory_with_people([(0., 0.), (1., 0.)], [(1., 0.), None])
    assert not capture(memory, 1.)
    assert not capture(memory, 1.4)
    assert capture(memory, 1.8)
    assert memory.people[1]['d'] is None


def test_old_directions_cannot_hold_conversation_group():
    memory = memory_with_people([(0., 0.), (1., 0.)], [(1., 0.), (-1., 0.)])
    for stamp in (1., 1.4, 1.8):
        regions = capture(memory, stamp)
    assert regions
    memory.prune(7.)
    assert not memory.conversation_groups(lambda a, b: True)


def test_three_nearby_people_have_one_enclosing_interaction_region():
    memory = memory_with_people([(-1., 0.), (1., 0.), (0., 1.5)],
                                [(1., .8), (-1., .8), (0., -1.)])
    for stamp in (1., 1.4, 1.8):
        regions = capture(memory, stamp)
    assert len(regions) == 1
    key, zone = next(iter(regions.items()))
    assert key == ('facing_group', 0, 1, 2)
    assert len(zone['polygon']) >= 3
    assert zone['polygon'][:, 0].min() <= -1.
    assert zone['polygon'][:, 0].max() >= 1.
    assert zone['polygon'][:, 1].max() >= 1.5


def test_chain_of_people_does_not_create_an_unbounded_group():
    memory = memory_with_people([(0., 0.), (2., 0.), (4., 0.)],
                                [(1., 0.), None, (-1., 0.)])
    for stamp in (1., 1.4, 1.8):
        regions = capture(memory, stamp)
    assert len(regions) == 2
    assert all(len(key) == 3 for key in regions)


def test_missing_peer_heading_does_not_immediately_delete_cached_pair():
    memory = memory_with_people([(0., 0.), (1., 0.)], [(1., 0.), None])
    for stamp in (1., 1.4, 1.8):
        regions = capture(memory, stamp)
    key = next(iter(regions))
    memory.prune(7.)
    assert not memory.contradicted(key, lambda a, b: True, 7.)
    assert regions[key]['stamp'] == 1.8


def test_shared_focus_group_is_not_clipped_to_a_fixed_diameter():
    memory = memory_with_people([(-1.6, 0.), (1.6, 0.), (0., 1.4)],
                                [(1.6, .5), (-1.6, .5), (0., -.9)])
    for stamp in (1., 1.4, 1.8):
        regions = capture(memory, stamp)
    assert set(regions) == {('facing_group', 0, 1, 2)}
    polygon = regions[('facing_group', 0, 1, 2)]['polygon']
    assert polygon[:, 0].max() - polygon[:, 0].min() > 3.
