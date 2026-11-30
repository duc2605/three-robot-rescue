"""Measured lying-posture candidates; stillness does not establish sleep."""
import math
import cv2
import numpy as np


def lying_body_geometry(joints):
    points = {int(k): np.asarray(v, float) for k, v in joints.items()
              if len(v) == 4 and np.isfinite(v).all() and v[3] >= .25}
    strong = {k for k, p in points.items() if p[3] >= .35}
    hips = [points[k][:3] for k in (8, 11) if k in strong]
    if len(points) < 5 or len(strong) < 4 or 1 not in strong or not hips:
        return None
    # A profile/occluded head must not invalidate an otherwise measured torso
    # and legs. Without a nose, require two strong shoulders plus a plausible
    # distal leg aligned with the torso; a flat furniture surface is insufficient.
    if 0 not in strong and not {2, 5} <= strong:
        return None
    hip = np.mean(hips, axis=0)
    torso = points[1][:3]-hip
    if np.linalg.norm(torso[:2]) < .4 or abs(torso[2]) > .25:
        return None
    legs = [points[k][:3]-hip for k in (9, 10, 12, 13) if k in points]
    if not any(.3 < np.linalg.norm(v[:2]) < 1.4 and
               v[:2] @ -torso[:2] > .65*np.linalg.norm(v[:2])*np.linalg.norm(torso[:2]) for v in legs):
        return None
    cloud = np.array([p[:3] for p in points.values()])
    if (np.ptp(cloud[:, 2]) > .45 or np.median(cloud[:, 2]) > 1.1
            or not .8 < np.linalg.norm(np.ptp(cloud[:, :2], axis=0)) < 2.4):
        return None
    polygon = cv2.convexHull(cloud[:, :2].astype(np.float32)).reshape(-1, 2).astype(float)
    return polygon, (points[1][:3], hip)


def lying_footprint(joints):
    geometry = lying_body_geometry(joints)
    return geometry[0] if geometry is not None else None


def torso_over_support(torso, occupied, resolution):
    """Use elevated torso geometry and the uninflated, measured obstacle map."""
    neck, hip = torso
    if min(neck[2], hip[2]) < .35:
        return False
    stride = resolution / 2
    steps = max(1, math.ceil(np.linalg.norm(hip[:2] - neck[:2]) / stride))
    return all(occupied(neck[:2] + (hip[:2] - neck[:2]) * (k / steps))
               for k in range(steps + 1))


def matches_supported_body(track, region, occupied):
    """Associate a second RGB-D report to the supported outline conservatively."""
    height = track.get('raw_height')
    if (height is None or abs(height - region['torso_height']) > .25
            or abs(track['stamp'] - region['stamp']) > .5
            or np.linalg.norm(track['velocity']) >= .20 or not occupied(track['p'])):
        return False
    contour = region['polygon'].astype(np.float32)
    return cv2.pointPolygonTest(contour, tuple(map(float, track['p'])), True) >= -region['margin']


class LyingPeople:
    def __init__(self):
        self.tracks, self.next_id, self.last_stamp = {}, 0, -math.inf

    def observe(self, bodies, stamp):
        if stamp <= self.last_stamp:
            return
        self.last_stamp = stamp
        used = set()
        for body in bodies:
            geometry = lying_body_geometry(body['keypoints'])
            if geometry is None:
                continue
            polygon, torso = geometry
            center = polygon.mean(axis=0)
            if any(np.linalg.norm(self.tracks[k]['center']-center) < .3 for k in used):
                continue
            choices = [(np.linalg.norm(t['center']-center), k) for k, t in self.tracks.items()
                       if k not in used and stamp-t['stamp'] < 2.]
            distance, key = min(choices, default=(math.inf, -1))
            if distance > .75:
                key = self.next_id
                self.next_id += 1
                self.tracks[key] = dict(center=center, polygon=polygon, first=stamp, stamp=stamp, hits=0)
            self.tracks[key].update(center=center, polygon=polygon, torso=torso, stamp=stamp,
                                    hits=self.tracks[key]['hits']+1)
            used.add(key)

    def regions(self, now, occupied=None, resolution=.05):
        self.tracks = {k: t for k, t in self.tracks.items() if 0 <= now-t['stamp'] < 2.}
        regions = {}
        for key, track in self.tracks.items():
            if track['hits'] < 2 or track['stamp'] - track['first'] < .2:
                continue
            torso = track['torso']
            supported = occupied is not None and torso_over_support(torso, occupied, resolution)
            regions[('lying_person', key)] = dict(
                polygon=track['polygon'], margin=.10 if supported else .55, stamp=track['stamp'],
                supported=supported, torso_height=(torso[0][2] + torso[1][2]) / 2,
                source='RGB-D lying body over mapped support' if supported else
                       'RGB-D lying body; support unconfirmed')
        return regions
