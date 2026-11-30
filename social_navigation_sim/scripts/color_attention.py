"""Short memory for sequential views of people and a colourful shared target.

Capture timestamps are kept separately for position and direction. Reading
memory never renews them; stale evidence cannot keep a social region forever.
"""
import itertools
import math

import numpy as np
from social_space_inference import (convex, directed_attention, interaction_center,
                                    pair_relation, viewing_hull)


class ColorAttention:
    def __init__(self, person_memory=75.0, object_memory=75.0, nearby_distance=2.5, target_distance=4.5,
                 tv_occupancy=False):
        self.person_memory = person_memory
        self.object_memory = object_memory
        self.nearby_distance = nearby_distance
        self.target_distance = target_distance
        self.tv_occupancy = tv_occupancy
        self.people, self.objects = {}, {}
        self.next_person = self.next_object = 0
        self.last_object_stamp = -math.inf
        self.invalidated = set()
        self.viewing_evidence = {}
        self.tv_aliases = {}
        self.retired_targets = set()
        self.tv_contradictions = {}
        self.conversation_evidence = {}
        self.observation_time = -math.inf
        self.viewer_departures = []

    def merge_people(self):
        """Retire old stationary fragments without refreshing any capture time."""
        keys = sorted(self.people)
        for index, keep in enumerate(keys):
            if keep not in self.people:
                continue
            a = self.people[keep]
            for drop in keys[index+1:]:
                if drop not in self.people:
                    continue
                b = self.people[drop]
                if np.linalg.norm(a['p']-b['p']) >= .28:
                    continue
                if b['stamp'] > a['stamp']:
                    a['p'], a['stamp'] = b['p'].copy(), b['stamp']
                if b['direction_stamp'] > a['direction_stamp']:
                    for field in ('d', 'direction_stamp', 'direction_since', 'direction_hits',
                                  'heading_source', 'heading_uncertainty_deg'):
                        if field in b:
                            a[field] = b[field]
                if 'viewing_anchor' not in a and 'viewing_anchor' in b:
                    a['viewing_anchor'] = b['viewing_anchor'].copy()
                aliases = set(a.get('camera_ids', ())) | set(b.get('camera_ids', ()))
                aliases.update(p['camera_id'] for p in (a, b) if 'camera_id' in p)
                a['camera_ids'] = aliases
                self.people.pop(drop)
                self.invalidated.add(drop)

    def prune(self, now):
        self.observation_time = now
        self.viewer_departures = [event for event in self.viewer_departures if 0 <= now-event['stamp'] < 30.]
        retained = {k: p for k, p in self.people.items()
                    if -0.1 <= now - p['stamp'] < (
                        1.0 if self.tv_occupancy and p.get('moving') else self.person_memory)}
        self.invalidated.update(self.people.keys() - retained.keys())
        self.people = retained
        for person in self.people.values():
            if not -0.1 <= now - person['direction_stamp'] < self.person_memory:
                person['d'] = None
        self.objects = {k: p for k, p in self.objects.items()
                        if -.1 <= now-p['stamp'] and (p.get('source') == 'tv'
                            or now-p['stamp'] < self.object_memory)}
        for target in self.objects.values():
            if (target.get('source') != 'tv' and target.get('geometry_stamp') is not None
                    and now-target['geometry_stamp'] >= self.object_memory):
                target['footprint'] = None
        self.viewing_evidence = {k: v for k, v in self.viewing_evidence.items()
                                 if k[0] in self.people and k[1] in self.objects
                                 and -.1 <= now-v['last'] < 8.}
        self.tv_aliases = {k: v for k, v in self.tv_aliases.items() if v in self.objects}
        self.tv_contradictions = {k: v for k, v in self.tv_contradictions.items()
                                  if k[-1] in self.objects and 0 <= now-v['last'] < 8.}

    def observe_screen_objects(self, objects, stamp):
        """Accept measured screen geometry with same-capture display evidence."""
        used = set()
        for obj in objects:
            if not obj.get('display_confirmed', False):
                continue
            p = np.asarray(obj['position'], float)
            boundary = np.asarray(obj['footprint'], float)
            if (p.shape != (3,) or boundary.shape != (2, 2)
                    or not np.isfinite(p).all() or not np.isfinite(boundary).all()
                    or not .2 < np.linalg.norm(boundary[1]-boundary[0]) < 4.
                    or np.max(np.linalg.norm(boundary-p[:2], axis=1)) > 2.):
                continue
            key = self.match_tv(p[:2], boundary)
            if key is None:
                key = ('screen', self.next_object)
                self.next_object += 1
                self.objects[key] = dict(p=p[:2], stamp=stamp, since=stamp, hits=0, source='tv')
            old = self.objects[key]
            if stamp <= old.get('geometry_stamp', -math.inf):
                continue
            front = np.asarray(obj.get('front', []), float)
            if (front.shape != (2,) or not np.isfinite(front).all()
                    or np.linalg.norm(front) < .9):
                continue
            front = front/np.linalg.norm(front)
            previous_front = old.get('front')
            # A later view of the same stationary TV cannot flip its front.
            if previous_front is not None and front @ previous_front < math.cos(math.radians(30)):
                continue
            old.update(p=boundary.mean(axis=0), footprint=boundary,
                       geometry_stamp=stamp, z=float(p[2]), display_confirmed=True)
            if previous_front is None:
                old['front'] = front
            if stamp > old['stamp'] or old['hits'] == 0:
                old.update(stamp=stamp, hits=old['hits']+1)
            used.add(key)
            self.merge_tv_fragments(key)

    def match_tv(self, point, boundary=None, exclude=()):
        """Associate partial screen centres with their measured surface segment."""
        choices = []
        for key, target in self.objects.items():
            if target['source'] != 'tv' or key in exclude:
                continue
            distance = float(np.linalg.norm(target['p']-point))
            segment = target.get('footprint')
            if segment is None:
                if distance < .55:
                    choices.append((distance, key))
                continue
            a, b = np.asarray(segment)[[0, -1]]
            axis = b-a
            length = float(np.linalg.norm(axis))
            if length < .1:
                continue
            axis /= length
            projection = float((point-a) @ axis)
            normal_distance = abs(float(np.cross(point-a, axis)))
            if not -.2 <= projection <= length+.2 or normal_distance > .2:
                continue
            if boundary is not None:
                direction = boundary[-1]-boundary[0]
                if abs(direction @ axis)/max(np.linalg.norm(direction), 1e-9) < math.cos(math.radians(20)):
                    continue
            choices.append((distance, key))
        return min(choices, default=(math.inf, None), key=lambda item: item[0])[1]

    def merge_tv_fragments(self, keep):
        if self.objects[keep].get('footprint') is None:
            return
        for drop, target in list(self.objects.items()):
            if drop == keep or target['source'] != 'tv':
                continue
            if self.match_tv(target['p'], target.get('footprint'), exclude=(drop,)) != keep:
                continue
            self.objects.pop(drop)
            self.retired_targets.add(drop)
            self.tv_aliases = {a: keep if key == drop else key for a, key in self.tv_aliases.items()}

    @staticmethod
    def motion_evidence(observed):
        return dict(capture=float(observed['stamp']),
                    raw_position=observed['p'].tolist(),
                    reference_position=observed.get('reference_p', observed['p']).tolist(),
                    speed_mps=float(np.linalg.norm(observed['velocity'])),
                    reference_height=observed.get('reference_height'),
                    raw_height=observed.get('raw_height'),
                    reference_changed_at=observed.get('reference_changed_at'))

    def viewer_departed(self, person, observed):
        """Require distinct, stable-reference captures away from a viewing anchor."""
        stamp = observed['stamp']
        point = observed.get('reference_p', observed['p'])
        distance = float(np.linalg.norm(point-person['viewing_anchor']))
        person['motion_evidence'] = self.motion_evidence(observed)
        previous = person.get('departure')
        changed = 0 <= stamp-observed.get('reference_changed_at', -math.inf) < .8
        if distance < .4 or changed:
            person['departure'] = dict(state='reference_change' if changed else 'within_anchor',
                                       hits=0, first=stamp, last=stamp, distance=distance)
            return False
        if (previous is None or previous['hits'] == 0 or stamp-previous['last'] > 1.5
                or stamp < previous['last']):
            previous = dict(state='pending', hits=1, first=stamp, last=stamp, distance=distance)
            person['departure'] = previous
        elif stamp > previous['last']:
            previous.update(hits=previous['hits']+1, last=stamp, distance=distance)
        confirmed = previous['hits'] >= 3 and stamp-previous['first'] >= .6
        previous['state'] = 'confirmed' if confirmed else 'pending'
        return confirmed

    def observe_people(self, camera_tracks, orientation_sets, now):
        """Remember camera people, including a peer whose heading is still unknown.

        No LiDAR identity quaternion and no inferred/assumed heading enters here.
        Each direction observation can belong to at most one person per update.
        """
        used_people, used_directions = set(), set()
        fresh_people = [p for p in camera_tracks.values() if -0.1 <= now - p['stamp'] < 1.0]
        # Reserve each head/body measurement for its nearest camera person
        # across all sources. A neighbour must not inherit the same person's
        # body direction after that person's head direction was already used.
        owners = {(source, ident): min(fresh_people, key=lambda p: np.linalg.norm(p['p'] - t['p']), default=None)
                  for source, measurements in enumerate(orientation_sets) for ident, t in measurements.items()}
        for camera_id, observed in camera_tracks.items():
            if (not -0.1 <= now - observed['stamp'] < 1.0
                    or observed['hits'] < (1 if self.tv_occupancy else 2)):
                continue
            position = observed.get('reference_p', observed['p'])
            choices = [(float(np.linalg.norm(p['p'] - position)), key) for key, p in self.people.items()
                       if key not in used_people]
            distance, key = min(choices, default=(math.inf, -1))
            associated = [k for k, p in self.people.items() if p.get('camera_id') == camera_id
                          or camera_id in p.get('camera_ids', ())]
            moving = np.linalg.norm(observed['velocity']) >= .2
            handled_viewer = False
            for ident in associated:
                if self.tv_occupancy:
                    continue
                prior = self.people[ident]
                if 'viewing_anchor' not in prior or (not moving and
                        np.linalg.norm(position-prior['viewing_anchor']) < .4):
                    continue
                handled_viewer = True
                if self.viewer_departed(prior, observed):
                    self.viewer_departures.append(dict(stamp=float(observed['stamp']), person=str(ident),
                        camera_id=str(camera_id), reason='confirmed_displacement',
                        anchor=prior['viewing_anchor'].tolist(), departure=dict(prior['departure']),
                        motion=dict(prior['motion_evidence'])))
                    self.viewer_departures = self.viewer_departures[-32:]
                    self.people.pop(ident)
                    self.invalidated.add(ident)
                else:
                    prior['stamp'] = max(prior['stamp'], observed['stamp'])
                    used_people.add(ident)
            if handled_viewer:
                continue
            if moving and not self.tv_occupancy:
                # An unrelated passerby cannot retire the nearest seated viewer.
                for ident in associated:
                    self.people.pop(ident, None)
                    self.invalidated.add(ident)
                continue
            if any(np.linalg.norm(self.people[k]['p']-position) < .28
                   for k in used_people if k in self.people):
                continue
            known = [(d, k) for d, k in choices if (d < .75 or self.tv_occupancy) and
                     (self.people[k].get('camera_id') == camera_id or
                      camera_id in self.people[k].get('camera_ids', ()))]
            if known:
                distance, key = min(known)
            if not self.tv_occupancy and observed['stamp'] - observed['since'] < 0.2:
                continue
            direction = None
            for source, measurements in enumerate(orientation_sets):
                options = [(float(np.linalg.norm(t['p'] - observed['p'])), ident, t)
                           for ident, t in measurements.items() if (source, ident) not in used_directions
                           and owners[(source, ident)] is observed
                           and -0.1 <= now - t['stamp'] < 2.0 and t['hits'] >= 2 and t['stamp'] - t['since'] >= 0.2]
                error, ident, estimate = min(options, default=(math.inf, -1, None), key=lambda item: item[0])
                if error < 0.65:
                    direction = dict(estimate,
                        heading_uncertainty_deg=estimate.get('heading_uncertainty_deg', 12. if source == 0 else 20.),
                        heading_source=estimate.get('measurement_source', 'head' if source == 0 else 'body'))
                    used_directions.add((source, ident))
                    break
            if distance >= 0.75 and not known:
                key = self.next_person
                self.next_person += 1
                self.people[key] = dict(p=position.copy(), stamp=observed['stamp'],
                                        d=None if direction is None else direction['d'].copy(),
                                        direction_stamp=-math.inf if direction is None else direction['stamp'],
                                        direction_since=-math.inf if direction is None else direction['since'],
                                        direction_hits=0 if direction is None else direction['hits'])
            else:
                old = self.people[key]
                if distance > 0.45:
                    self.invalidated.add(key)
                old['p'], old['stamp'] = position.copy(), observed['stamp']
                if direction is not None and direction['stamp'] >= old['direction_stamp']:
                    if old['d'] is not None and old['d'] @ direction['d'] < math.cos(math.radians(35)):
                        self.invalidated.add(key)
                    fresh_capture = direction['stamp'] > old['direction_stamp']
                    consistent = (old['d'] is not None
                                  and old['d'] @ direction['d'] >= math.cos(math.radians(35))
                                  and old.get('heading_source') == direction['heading_source']
                                  and direction['stamp']-old['direction_stamp'] <= 3.)
                    previous_hits = old.get('direction_hits', 0)
                    previous_since = old.get('direction_since', direction['since'])
                    old['d'], old['direction_stamp'] = direction['d'].copy(), direction['stamp']
                    old['direction_since'] = previous_since if consistent else direction['since']
                    old['direction_hits'] = (max(direction['hits'], previous_hits+int(fresh_capture))
                                             if consistent else direction['hits'])
            used_people.add(key)
            aliases = self.people[key].setdefault('camera_ids', set())
            if 'camera_id' in self.people[key]:
                aliases.add(self.people[key]['camera_id'])
            aliases.add(camera_id)
            self.people[key]['camera_id'] = camera_id
            self.people[key]['moving'] = moving
            self.people[key]['motion_evidence'] = self.motion_evidence(observed)
            self.people[key].pop('departure', None)
            if direction is not None:
                self.people[key]['heading_uncertainty_deg'] = direction['heading_uncertainty_deg']
                self.people[key]['heading_source'] = direction['heading_source']
        self.merge_people()

    def observe_objects(self, objects, stamp):
        if stamp <= self.last_object_stamp:
            return
        self.last_object_stamp = stamp
        used = set()
        for obj in objects:
            p = np.asarray(obj['position'], dtype=float)
            boundary = np.asarray(obj['footprint'], dtype=float)
            if (p.shape != (3,) or boundary.ndim != 2 or boundary.shape[1] != 2
                    or not 2 <= len(boundary) <= 16 or not np.all(np.isfinite(p))
                    or not np.all(np.isfinite(boundary)) or obj['hue_groups'] < 3
                    or np.max(np.linalg.norm(boundary - p[:2], axis=1)) > 3.0):
                continue
            # Associate a later measured display surface with a known TV label.
            # Colour alone cannot introduce a new TV identity.
            segment = obj.get('screen_segment')
            front = obj.get('front')
            known_tv = self.match_tv(p[:2]) if segment is not None and front is not None else None
            if known_tv is not None:
                self.observe_screen_objects([dict(position=p.tolist(), footprint=segment,
                    front=front, display_confirmed=True)], stamp)
            choices = [(float(np.linalg.norm(t['p'] - p[:2])), key) for key, t in self.objects.items()
                       if t['source'] == 'colour' and key not in used and abs(t['z'] - p[2]) < 0.65
                       and 0 <= stamp - t['stamp'] < self.object_memory]
            distance, key = min(choices, default=(math.inf, -1))
            if distance > 0.9:
                key = self.next_object
                self.next_object += 1
                self.objects[key] = dict(p=p[:2].copy(), z=p[2], footprint=boundary, source='colour',
                                         stamp=stamp, since=stamp, hits=1)
            else:
                old = self.objects[key]
                combined = convex([*old['footprint'], *boundary])
                # Preserve the previously seen whole screen if a close view
                # clips it. Bound accumulation to a single modest object.
                if np.linalg.norm(np.ptp(combined, axis=0)) <= 4.0:
                    boundary = combined
                old['footprint'] = boundary
                old['p'] = (boundary.min(axis=0) + boundary.max(axis=0)) / 2
                old['z'], old['stamp'], old['hits'] = p[2], stamp, old['hits'] + 1
            used.add(key)

    def observe_tv_objects(self, tracks, now):
        """A depth-localized YOLO TV is also evidence; keep its timestamps separate.

        A TV label does not refresh colour observations or fabricate screen width.
        """
        for ident, track in tracks.items():
            if not -0.1 <= now - track['stamp'] < 1.5:
                continue
            alias = ('tv', ident)
            key = self.tv_aliases.get(alias)
            if key not in self.objects:
                key = self.match_tv(track['p'])
            if key is None:
                key = alias
            self.tv_aliases[alias] = key
            old = self.objects.get(key)
            if old is None or track['stamp'] > old['stamp']:
                if old is None:
                    old = dict(p=track['p'].copy(), z=0., footprint=None, source='tv',
                               stamp=track['stamp'], since=track['since'], hits=track['hits'])
                    self.objects[key] = old
                else:
                    if old.get('footprint') is None:
                        old['p'] = .65*old['p']+.35*track['p']
                    old.update(stamp=track['stamp'], since=min(old['since'], track['since']),
                               hits=max(old['hits']+1, track['hits']))

    def viewing_assessment(self, person, target):
        """Assess a measured front screen against an uncertain head/body bearing."""
        if target.get('source') != 'tv':
            return math.inf, 'target_not_tv'
        if (not target.get('display_confirmed') or target.get('front') is None
                or target.get('footprint') is None):
            return math.inf, 'screen_geometry_missing'
        vector = target['p']-person['p']
        distance = float(np.linalg.norm(vector))
        if not .4 < distance <= self.target_distance:
            return math.inf, 'viewer_distance'
        normal = np.asarray(target['front'])
        if (-vector) @ normal <= .1:
            return math.inf, 'behind_screen'
        if self.tv_occupancy and target.get('source') == 'tv':
            return 0.0, 'person_in_front_tv_area'
        if person.get('d') is None:
            return math.inf, 'person_heading_missing'
        direction = person['d']/max(float(np.linalg.norm(person['d'])), 1e-9)
        if direction @ normal >= 0:
            return math.inf, 'heading_away_from_front'
        rays = np.asarray(target['footprint'])-person['p']
        base = math.atan2(vector[1], vector[0])
        bearings = np.arctan2(rays[:, 1], rays[:, 0])
        offsets = (bearings-base+math.pi) % (2*math.pi)-math.pi
        heading = (math.atan2(direction[1], direction[0])-base+math.pi) % (2*math.pi)-math.pi
        miss = max(float(offsets.min())-heading, heading-float(offsets.max()), 0.)
        # Bounded engineering uncertainty; body fallback is less precise.
        tolerance = math.radians(person.get('heading_uncertainty_deg', 12.))
        if miss > tolerance:
            return math.inf, 'heading_misses_screen'
        return miss, 'geometry_supported'

    def viewing_angle(self, person, target):
        return self.viewing_assessment(person, target)[0]

    def viewing_stamp(self, person, target):
        if self.tv_occupancy and target.get('source') == 'tv':
            return person['stamp']
        return min(person['stamp'], person['direction_stamp'])

    def relation(self, a, b):
        return pair_relation(a, b, self.nearby_distance)

    def viewers_face_target(self, members, target):
        if not members:
            return False
        return all(self.viewing_angle(p, target) <= math.radians(30) for p in members)

    def facing_target(self, a, b, target):
        return self.viewers_face_target((a, b), target)

    def conversation_groups(self, visible):
        # Confirmed screen attention takes precedence over an incidental
        # one-way person-to-person heading within the broad conversation cone.
        viewers = {ident for (ident, target_id), evidence in self.viewing_evidence.items()
                   if evidence['confirmed'] and ident in self.people and target_id in self.objects
                   and self.viewing_stamp(self.people[ident], self.objects[target_id])-evidence['last'] < 8.
                   and self.viewing_angle(self.people[ident], self.objects[target_id]) <= math.radians(40)
                   and visible(self.people[ident]['p'], self.objects[target_id]['p'])}
        now = self.observation_time
        if not math.isfinite(now):
            now = max((p['stamp'] for p in self.people.values()), default=0.)
        active = {}
        groups = []
        for (ia, a), (ib, b) in itertools.combinations(self.people.items(), 2):
            if ia in viewers or ib in viewers or a.get('moving') or b.get('moving'):
                continue
            if a.get('moving') or b.get('moving'):
                continue
            observed_directions = [p['direction_stamp'] for p, other in ((a, b), (b, a))
                                   if 0 <= now-p['direction_stamp'] < 5.
                                   and directed_attention(p, other, 45.)]
            if (not all(0 <= now-p['stamp'] < 10. for p in (a, b))
                    or not observed_directions or self.relation(a, b) != 'conversation'
                    or not visible(a['p'], b['p'])):
                continue
            # Count distinct captures of the available measured direction.
            stamp = max(observed_directions)
            pair = tuple(sorted((ia, ib)))
            evidence = self.conversation_evidence.get(pair)
            if evidence is None or set(pair) & self.invalidated or stamp-evidence['last'] > 1.5:
                evidence = dict(first=stamp, last=stamp, hits=1)
            elif stamp > evidence['last']:
                evidence.update(last=stamp, hits=evidence['hits']+1)
            active[pair] = evidence
            if (evidence['hits'] >= 3 and stamp-evidence['first'] >= .6
                    and interaction_center((a, b), now) is not None):
                groups.append(set(pair))
        self.conversation_evidence = active
        formations = []
        for pair in groups:
            merged = set(pair)
            separate = []
            for group in formations:
                union = merged | group
                focus = interaction_center([self.people[i] for i in sorted(union)], now)
                if merged & group and focus is not None:
                    merged = union
                else:
                    separate.append(group)
            formations = separate + [merged]
        return formations

    def parallel_pairs(self, visible):
        # A member of an observed conversation is not simultaneously a viewer
        # in another pair. Resolve conversation components before querying TV.
        chatting = set().union(*self.conversation_groups(visible))
        return [(ia, ib) for (ia, a), (ib, b) in itertools.combinations(self.people.items(), 2)
                if ia not in chatting and ib not in chatting and self.relation(a, b) == 'parallel']

    def viewer_candidates(self, visible):
        """Prefer shared viewing, but one measured heading can locate a TV.

        Conversation members keep their interaction space instead of starting
        an unrelated screen search. Unknown headings never become viewer cues.
        """
        chatting = set().union(*self.conversation_groups(visible))
        people = [(i, p) for i, p in self.people.items() if i not in chatting and p['d'] is not None]
        pairs = [(ia, ib) for (ia, a), (ib, b) in itertools.combinations(people, 2)
                 if self.relation(a, b) == 'parallel']
        return pairs + [(i,) for i, _ in people]

    def contradicted(self, key, visible, now=None):
        """Fresh motion/heading evidence removes an old cached region early."""
        if key[0] == 'facing_group':
            members = set(key[1:])
            if any(i in self.invalidated and i not in self.people for i in members):
                return True
            if members <= self.people.keys():
                people = [self.people[i] for i in members]
                observed_now = self.observation_time if now is None else now
                # A missing/stale direction cannot establish that a cached
                # interaction ended. Its original evidence timestamp still expires.
                if not all(p.get('d') is not None
                           and 0 <= observed_now-p['direction_stamp'] < 5. for p in people):
                    return False
                return not any(members <= group for group in self.conversation_groups(visible))
            return False
        if key[0] == 'color_attention':
            return True
        members, target_id = set(key[1:-1]), key[-1]
        if target_id in self.retired_targets:
            return True
        if key[0] == 'viewing_tv':
            # Departure retires a camera identity in observe_people. Heading
            # changes leave the identity present and require repeated evidence.
            if any(i in self.invalidated and i not in self.people for i in members):
                self.tv_contradictions.pop(key, None)
                return True
            target = self.objects.get(target_id)
            known = [self.people[i] for i in members
                     if i in self.people and (self.tv_occupancy or self.people[i].get('d') is not None)]
            if target is None or not known:
                return False
            stamp = min(self.viewing_stamp(p, target) for p in known)
            observed_now = stamp if now is None else now
            if not 0 <= observed_now-stamp < 2.:
                return False
            if all(math.isfinite(self.viewing_angle(p, target)) for p in known):
                self.tv_contradictions.pop(key, None)
                return False
            if self.tv_occupancy:
                return True
            if any(p.get('heading_source') != 'head' for p in known):
                self.tv_contradictions[key] = dict(first=stamp, last=stamp, hits=0,
                    confirmed=False, source='body', reason='head_verification_required')
                return False
            pending = self.tv_contradictions.get(key)
            if (pending is None or pending.get('source') != 'head'
                    or stamp-pending['last'] > 1.5):
                pending = dict(first=stamp, last=stamp, hits=1, source='head')
                self.tv_contradictions[key] = pending
            elif stamp > pending['last']:
                pending.update(last=stamp, hits=pending['hits']+1)
            pending['confirmed'] = pending['hits'] >= 3 and pending['last']-pending['first'] >= .6
            return pending['confirmed']
        if members & self.invalidated:
            return True
        if any(members & group for group in self.conversation_groups(visible)):
            return True
        known = [self.people[i] for i in members if i in self.people and self.people[i]['d'] is not None]
        if target_id in self.objects:
            return any(self.viewing_angle(p, self.objects[target_id]) > math.radians(40) for p in known)
        return False  # Missing data expires by time, not a claim of absence.

    def regions(self, visible, margin, group_margin=0.35, color_enabled=True):
        regions = {}
        for ids in self.conversation_groups(visible):
            members = [self.people[i] for i in sorted(ids)]
            points = [p['p'] for p in members]
            stamps = [p['stamp'] for p in members]
            # Enclose participants and their common forward interaction focus.
            # Physical/personal footprints and the declared social margin are
            # added independently by the costmap.
            center = interaction_center(members, self.observation_time)
            points.append(center)
            stamps.extend(p['direction_stamp'] for p in members
                          if p.get('d') is not None and any(
                              p is not other and directed_attention(p, other, 45.) for other in members))
            stamp = min(stamps)
            regions[('facing_group', *sorted(ids))] = dict(
                polygon=convex(points), margin=group_margin, stamp=stamp,
                source='confirmed F-formation geometry; participants and fitted O-space focus')
        if not color_enabled:
            return regions
        # Preserve individual evidence here. The costmap derives a common area
        # for viewers of the same TV after processing expiry and departure.
        for ident, person in self.people.items():
            if person.get('d') is None and not self.tv_occupancy:
                continue
            choices = []
            for target_id, target in self.objects.items():
                occupancy = self.tv_occupancy and target.get('source') == 'tv'
                if (target['hits'] < (1 if occupancy else 2)
                        or (not occupancy and target['stamp']-target['since'] < .2)
                        or not visible(person['p'], target['p'])):
                    continue
                angle = self.viewing_angle(person, target)
                evidence = self.viewing_evidence.get((ident, target_id))
                threshold = 40 if evidence is not None and evidence.get('confirmed') else 30
                if angle > math.radians(threshold):
                    self.viewing_evidence.pop((ident, target_id), None)
                    continue
                # Prefer actual screen geometry over a nearby duplicate centre
                # observation; otherwise select by alignment before distance.
                duplicate = (target['source'] == 'colour' or target.get('footprint') is None) and any(
                    t['source'] == 'tv' and t.get('footprint') is not None
                    and np.linalg.norm(t['p']-target['p']) < .75
                    for t in self.objects.values())
                if duplicate:
                    continue
                choices.append((angle, np.linalg.norm(target['p']-person['p']), target_id, target))
            if not choices:
                continue
            angle, _, target_id, target = min(choices, key=lambda item: item[:2])
            pair = (ident, target_id)
            # A timer tick or a repeated message cannot count as new evidence.
            occupancy = self.tv_occupancy and target.get('source') == 'tv'
            stamp = self.viewing_stamp(person, target)
            for other in list(self.viewing_evidence):
                if other[0] == ident and other != pair:
                    del self.viewing_evidence[other]
            evidence = self.viewing_evidence.get(pair)
            if evidence is None or stamp-evidence['last'] > 1.5 or ident in self.invalidated:
                evidence = dict(first=stamp, last=stamp, hits=1, confirmed=False)
                self.viewing_evidence[pair] = evidence
            elif stamp > evidence['last']:
                evidence.update(last=stamp, hits=evidence['hits']+1)
            evidence['confirmed'] |= evidence['hits'] >= 3 and stamp-evidence['first'] >= .6
            evidence['confirmed'] |= occupancy
            # A fixed camera cannot always see viewers and the screen together.
            # The orientation tracker already counts distinct capture stamps
            # and resets its stable window on a turn. Preserve that measured
            # history when a screen is discovered later during the same sweep.
            evidence['confirmed'] |= (
                person.get('direction_hits', 0) >= 3
                and person['direction_stamp']-person.get('direction_since', person['direction_stamp']) >= .6)
            if not evidence['confirmed']:
                continue
            is_tv = target['source'] == 'tv'
            if is_tv:
                person.setdefault('viewing_anchor', person['p'].copy())
            footprint = target.get('footprint')
            polygon = viewing_hull(person['p'], person['p'], target['p'], footprint)
            key = ('viewing_tv' if is_tv else 'color_attention', ident, target_id)
            evidence_stamp = stamp if is_tv else min(target['stamp'], stamp)
            regions[key] = dict(
                polygon=polygon, margin=margin, stamp=evidence_stamp, viewer_anchor=person['p'].copy(),
                attention_score=math.exp(-.5*(angle/math.radians(20))**2),
                source=('person in front TV area; occupancy rule + ' if occupancy else 'temporally confirmed viewer + ') + (
                    'RGB-D measured TV segment' if is_tv and footprint is not None else
                    'camera TV; estimated width 1.1m' if is_tv else
                    'RGB-D multicolour target; heuristic'))
        return regions
