"""Shared fixed route references for the numbered avoidance experiments."""
import math

from .leader_follower import Polyline
from .peer_safety import peer_motion_free


class FixedRouteProgress:
    """Follow a common centerline with fixed spawn connectors and convoy gaps."""

    mode = 'fixed route / column'

    def __init__(self, points, spawns, order, segment_free, gap, speed, follower_speed, radius):
        self.order = order
        self.leader = order[0]
        self.routes = [Polyline(points if i == self.leader else (spawn[:2], *points))
                       for i, spawn in enumerate(spawns)]
        self.prefix = [0.0 if i == self.leader else math.dist(spawn[:2], points[0])
                       for i, spawn in enumerate(spawns)]
        self.progress = [None] * len(spawns)
        self.segment_free = segment_free
        self.gap, self.speed, self.follower_speed, self.radius = gap, speed, follower_speed, radius
        self.follower_status = {}

    def rows(self, actual, _dt, horizon, step):
        for index, route in enumerate(self.routes):
            previous = self.progress[index]
            if previous is None:
                self.progress[index], _ = route.project(actual[index], 0.0, ahead=route.length)
            else:
                self.progress[index], _ = route.project(actual[index], previous, behind=.8, ahead=.8)

        limits = [route.length for route in self.routes]
        for predecessor, index in zip(self.order, self.order[1:]):
            limits[index] = min(limits[index], self.progress[predecessor] - self.prefix[predecessor]
                                + self.prefix[index] - self.gap)

        rows = [tuple(tuple(p[:3]) for p in actual)]
        self.follower_status = {index: 'holding: fixed route gap' for index in self.order[1:]}
        for k in range(1, horizon + 1):
            before = rows[-1]
            after = list(before)
            for index in self.order:
                is_leader = index == self.leader
                progress = self.progress[index]
                if limits[index] < progress:
                    continue
                speed = self.speed if is_leader else self.follower_speed
                route = self.routes[index]
                distance = min(limits[index], progress + k * step * speed)
                x, y, _ = route.sample(distance)
                a, b = route.sample(distance - .16), route.sample(distance + .16)
                # Aim along the nearby route chord to suppress grid-step yaw oscillation.
                target = (x, y, math.atan2(b[1] - a[1], b[0] - a[0]))
                if not self.segment_free(before[index], target):
                    if not is_leader and k == 1:
                        self.follower_status[index] = 'holding: fixed route lacks map clearance'
                    continue
                if not all(peer_motion_free(before[index], target, before[j], after[j],
                                            preferred=.32, physical=2 * self.radius + .02)
                           for j in self.order if j != index):
                    if not is_leader and k == 1:
                        self.follower_status[index] = 'holding: fixed route peer clearance'
                    continue
                after[index] = target
                if not is_leader and k == 1:
                    self.follower_status[index] = 'tracking fixed route'
            rows.append(tuple(after))
        return rows

    def display_paths(self):
        return [route.points for route in self.routes]
