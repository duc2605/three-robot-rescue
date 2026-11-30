"""Planar ORCA half-planes and exact projection onto the bounded feasible set."""
from dataclasses import dataclass
import math

import numpy as np


@dataclass(frozen=True)
class Agent:
    position: tuple
    velocity: tuple
    radius: float


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def orca_plane(agent, other, responsibility, horizon=3.0, step=0.1, tie=1):
    """Return (unit normal, bound) for n·v >= bound."""
    relative = np.subtract(other.position, agent.position)
    velocity = np.subtract(agent.velocity, other.velocity)
    distance2 = float(relative @ relative)
    radius = agent.radius + other.radius
    if distance2 <= radius ** 2:
        offset = velocity - relative / step
        length = np.linalg.norm(offset)
        if length > 1e-9:
            normal = offset / length
        elif distance2 > 1e-12:
            normal = -relative / math.sqrt(distance2)
        else:
            normal = np.array([0., float(tie)])
        correction = (radius / step - length) * normal
    else:
        offset = velocity - relative / horizon
        dot = float(offset @ relative)
        if dot < 0 and dot ** 2 > radius ** 2 * float(offset @ offset):
            length = np.linalg.norm(offset)
            normal = offset / length
            correction = (radius / horizon - length) * normal
        else:
            leg = math.sqrt(distance2 - radius ** 2)
            side = 1 if cross(relative, offset) > 0 else -1
            perpendicular = np.array([-relative[1], relative[0]])
            tangent = (leg * relative + side * radius * perpendicular) / distance2
            # CCW leg has the feasible region on its left, CW on its right.
            normal = side * np.array([-tangent[1], tangent[0]])
            correction = float((tangent * (velocity @ tangent) - velocity) @ normal) * normal
    return normal, float(normal @ (np.asarray(agent.velocity) + responsibility * correction))


def project_velocity(preferred, speed, planes):
    """Minimize squared velocity error over half-planes intersected with a disk.

    In two dimensions the closest point lies at the preferred point, on
    one active boundary, or at the intersection of two active boundaries.
    Return None when the intersection is empty.
    """
    preferred = np.asarray(preferred, dtype=float)
    norm = np.linalg.norm(preferred)
    candidates = [preferred * min(1., speed / max(norm, 1e-12))]
    for i, (normal, bound) in enumerate(planes):
        tangent = np.array([-normal[1], normal[0]])
        candidates.append(preferred + (bound - normal @ preferred) * normal)
        if abs(bound) <= speed:
            offset = math.sqrt(max(0., speed ** 2 - bound ** 2)) * tangent
            candidates.extend((normal * bound + offset, normal * bound - offset))
        for other, other_bound in planes[:i]:
            determinant = cross(normal, other)
            if abs(determinant) > 1e-9:
                candidates.append(np.array([
                    (bound * other[1] - normal[1] * other_bound) / determinant,
                    (normal[0] * other_bound - bound * other[0]) / determinant,
                ]))
    coordinates = np.asarray(candidates)
    valid = np.sum(coordinates ** 2, axis=1) <= speed ** 2 + 1e-9
    if planes:
        normals, bounds = zip(*planes)
        valid &= np.all(coordinates @ np.asarray(normals).T >= np.asarray(bounds) - 1e-9, axis=1)
    feasible = coordinates[valid]
    if len(feasible):
        return tuple(feasible[np.argmin(np.sum((feasible - preferred) ** 2, axis=1))])
    return None
