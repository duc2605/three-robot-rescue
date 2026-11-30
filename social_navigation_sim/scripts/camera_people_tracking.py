"""Anonymous geometric tracks and bounded constant-velocity forecasts.

Positions come only from RGB-D detections transformed at capture time. These
tracks do not recognize identities or infer a person's intent.
"""
from collections import deque
import math

import numpy as np


class CameraPeople:
    def __init__(self):
        self.tracks = {}
        self.next_id = 0
        self.last_stamp = -math.inf

    def observe(self, points, stamp):
        if stamp <= self.last_stamp:
            return
        self.last_stamp = stamp
        self.prune(stamp)
        used = set()
        observations = []
        for position in points:
            p = np.asarray(position, dtype=float)
            if p.shape not in ((2,), (3,)) or not np.all(np.isfinite(p)):
                continue
            # YOLO can output a full body and a partial crop of that same
            # person. Do not create another physical person for <25 cm jitter.
            if not any(np.linalg.norm(p[:2]-q[:2]) < .25 for q in observations):
                observations.append(p)
        # Globally order possible assignments so input order cannot steal a
        # neighbour's better match. Predict only over a bounded short dropout.
        edges = sorted((np.linalg.norm(t['p']+t['velocity']*min(.5, stamp-t['stamp'])-p[:2]), key, i)
                       for i, p in enumerate(observations) for key, t in self.tracks.items()
                       if stamp-t['stamp'] < 2.)
        assignments, matched = {}, set()
        for distance, key, index in edges:
            if distance <= .7 and key not in matched and index not in assignments:
                assignments[index] = key
                matched.add(key)
        for index, measured in enumerate(observations):
            p = measured[:2]
            key = assignments.get(index, -1)
            distance = 0. if key >= 0 else math.inf
            if distance > 0.70:
                key = self.next_id
                self.next_id += 1
                self.tracks[key] = dict(p=p.copy(), stamp=stamp, since=stamp, hits=0,
                                        history=deque(), velocity=np.zeros(2), reference_p=p.copy())
            t = self.tracks[key]
            t['stamp'], t['hits'] = stamp, t['hits'] + 1
            normalized = self.motion_point(t, measured, stamp)
            t['history'].append((stamp, normalized.copy()))
            while stamp - t['history'][0][0] > 1.6:
                t['history'].popleft()
            t['p'] = 0.5 * t['p'] + 0.5 * p
            t['reference_p'] = .5*t.get('reference_p', t['p'])+.5*normalized
            t['velocity'] = self.velocity(t['history'])
            used.add(key)

    @staticmethod
    def motion_point(track, measured, stamp):
        """Compare motion within compatible observed height references.

        Keep the raw XY point for obstacle regions. A new anatomical height
        gets a bounded cached XY offset and starts a new velocity window.
        Calibrated references share that window when switching back and forth.
        """
        p = measured[:2]
        if len(measured) == 2:
            if 'motion_reference_id' in track:
                track['history'].clear()
                track.pop('motion_reference_id')
                track['reference_changed_at'] = stamp
            track['last_motion_point'] = p.copy()
            track['last_motion_stamp'] = stamp
            return p
        height = float(measured[2])
        references = track.setdefault('motion_references', [])
        reference = min(references, key=lambda item: abs(item['height']-height), default=None)
        new_reference = reference is None or abs(reference['height']-height) > .2
        if new_reference:
            ident = track.get('next_reference_id', 0)
            track['next_reference_id'] = ident+1
            elapsed = min(.5, max(0., stamp-track.get('last_motion_stamp', stamp)))
            predicted = track.get('last_motion_point', p)+track['velocity']*elapsed
            reference = dict(id=ident, height=height, stamp=stamp,
                             offset=predicted-p)
            references.append(reference)
            if len(references) > 4:
                references.remove(min(references, key=lambda item: item['stamp']))
        if (new_reference or 'motion_reference_id' not in track) and track['history']:
            track['history'].clear()
            track['reference_changed_at'] = stamp
        reference['height'] = .95*reference['height']+.05*height
        reference['stamp'] = stamp
        track['motion_reference_id'] = reference['id']
        track['raw_height'] = height
        track['reference_height'] = reference['height']
        track['last_motion_point'] = p+reference['offset']
        track['last_motion_stamp'] = stamp
        return track['last_motion_point']

    @staticmethod
    def velocity(history):
        if len(history) < 4 or history[-1][0] - history[0][0] < 0.8:
            return np.zeros(2)
        times = np.array([item[0] for item in history])
        points = np.array([item[1] for item in history])
        times -= times.mean()
        centered = points - points.mean(axis=0)
        v = (times[:, None] * centered).sum(axis=0) / max(float(times @ times), 1e-9)
        residual = np.sqrt(np.mean(np.sum((centered - times[:, None] * v) ** 2, axis=1)))
        speed = float(np.linalg.norm(v))
        displacement = np.linalg.norm(points[-1] - points[0])
        if 0.20 <= speed <= 1.5 and displacement >= 0.25 and residual <= 0.12:
            return v
        return np.zeros(2)

    def prune(self, now):
        self.tracks = {key: t for key, t in self.tracks.items() if 0 <= now - t['stamp'] < 3.0}

    def regions(self, now, horizon):
        self.prune(now)
        result = {}
        for key, t in self.tracks.items():
            if t['hits'] < 3 or t['stamp'] - t['since'] < 0.4:
                continue
            age = now - t['stamp']
            v = t['velocity']
            speed = np.linalg.norm(v)
            # Bound extrapolation from the last measurement. A lost track is
            # held briefly, never extrapolated indefinitely across the map.
            start = t['p'] + v * min(age, horizon)
            end = t['p'] + v * horizon
            moving = speed >= 0.20
            polygon = np.array([start, end]) if moving else np.array([t['p']])
            margin = 0.40 + (0.10 * horizon if moving else 0.0)
            source = f'constant velocity {speed:.2f} m/s; <= {horizon:.1f} s' if moving else 'camera person; motion unconfirmed'
            result[('person', key)] = dict(polygon=polygon, margin=margin, source=source, stamp=now)
        return result
