"""Geometry and exclusive pair classification from measured camera directions.

Proximity alone and assumed targets do not create social regions.
"""
import math

import cv2
import numpy as np


def convex(points):
    return cv2.convexHull(np.asarray(points, dtype=np.float32)).reshape(-1, 2).astype(float)


def interaction_center(people, observed_at=None):
    """Fit a common forward focus from measured positions and directions.

    This is a least-squares geometric adaptation of the F-formation O-space
    concept, not the GCFF clustering algorithm. A singular system uses the
    participants' centroid for the unconstrained component. No direction is
    synthesized for a participant whose heading is unknown.
    """
    positions = np.asarray([person['p'] for person in people], dtype=float)
    if len(positions) < 2 or positions.shape != (len(people), 2) or not np.isfinite(positions).all():
        return None
    if observed_at is None or not math.isfinite(observed_at):
        observed_at = max((person.get('stamp', 0.) for person in people), default=0.)
    origin = positions.mean(axis=0)
    matrix = np.zeros((2, 2))
    offset = np.zeros(2)
    measured = []
    for person in people:
        if not 0 <= observed_at-person.get('direction_stamp', observed_at) < 5.:
            continue
        heading = person.get('d')
        if heading is None:
            continue
        direction = np.asarray(heading, dtype=float)
        if direction.shape != (2,) or not np.isfinite(direction).all():
            continue
        length = np.linalg.norm(direction)
        if length < 1e-9:
            continue
        direction = direction / length
        normal_projection = np.eye(2) - np.outer(direction, direction)
        matrix += normal_projection
        offset += normal_projection @ (person['p'] - origin)
        measured.append((person['p'], direction))
    if not measured:
        return None
    center = origin + np.linalg.pinv(matrix, rcond=1e-6) @ offset
    if any((center - position) @ direction <= 1e-6 for position, direction in measured):
        return None
    # A participant at the proposed focus contradicts the empty O-space.
    if np.min(np.linalg.norm(positions - center, axis=1)) <= 1e-4:
        return None
    return center


def shared_viewing_regions(regions):
    """Enclose confirmed viewers of the same TV and its measured screen.

    Input entries remain independent viewer memories. This derived geometry
    is rebuilt after expiry/departure, so one viewer leaving cannot delete a
    second viewer's evidence or leave their combined boundary cached.
    """
    result = {key: zone for key, zone in regions.items() if key[0] != 'viewing_tv'}
    by_target = {}
    for key, zone in regions.items():
        if key[0] == 'viewing_tv':
            by_target.setdefault(key[-1], []).append((key, zone))
    for target, entries in by_target.items():
        if len(entries) == 1:
            key, zone = entries[0]
            result[key] = zone
            continue
        members = sorted({member for key, _ in entries for member in key[1:-1]})
        result[('viewing_tv', *members, target)] = dict(
            polygon=convex([point for _, zone in entries for point in zone['polygon']]),
            margin=max(zone['margin'] for _, zone in entries),
            stamp=min(zone['stamp'] for _, zone in entries),
            source='camera-confirmed viewers and common TV interaction area')
    return result


def viewing_hull(a, b, focus, footprint=None):
    """Protect a target band, not a zero-width ray ending at the TV center."""
    if footprint is not None:
        return convex([a, b, *footprint])
    forward = focus - (a + b) / 2
    forward = forward / max(float(np.linalg.norm(forward)), 1e-9)
    side = np.array([-forward[1], forward[0]]) * 0.55
    return convex([a, b, focus - side, focus + side])


def components(edges):
    adjacent = {}
    for a, b in edges:
        adjacent.setdefault(a, set()).add(b)
        adjacent.setdefault(b, set()).add(a)
    result = []
    while adjacent:
        pending, found = [next(iter(adjacent))], set()
        while pending:
            key = pending.pop()
            if key in found:
                continue
            found.add(key)
            pending.extend(adjacent.pop(key, ()))
        result.append(found)
    return result


def directed_attention(a, b, angle_degrees=60.0):
    """One measured heading towards another measured person; no invented heading."""
    if a.get('d') is None:
        return False
    delta = b['p'] - a['p']
    distance = float(np.linalg.norm(delta))
    return distance > 1e-6 and a['d'] @ (delta / distance) >= math.cos(math.radians(angle_degrees))


def pair_relation(a, b, nearby_distance=2.5):
    """Shared direction selects screen search; one-way attention protects a gap."""
    delta = b['p'] - a['p']
    distance = float(np.linalg.norm(delta))
    if not 0.50 <= distance <= nearby_distance:
        return 'unrelated'
    # Two viewers can be slightly staggered. Do not mistake the rear viewer's
    # forward ray for a conversation when both have a measured common heading.
    if (a.get('d') is not None and b.get('d') is not None
            and a['d'] @ b['d'] >= math.cos(math.radians(55))):
        return 'parallel'
    if directed_attention(a, b) or directed_attention(b, a):
        return 'conversation'
    return 'unrelated'
