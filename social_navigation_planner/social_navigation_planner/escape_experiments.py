"""Bounded local guides adapted to the three-omni benchmark.

The caller supplies the same measured-map and swept collision checks used by
the baseline. Each guide proposes a timed path. The common MPC checks the
acceleration-limited commands again before publishing.
"""

from dataclasses import dataclass
import heapq
import itertools
import math
import time
from typing import Callable

import numpy as np

from .adaptive_structure import swept_separation
from .escape_methods import NE0_PLANNER
from .local_escape import EscapePlan
from .orca import Agent, orca_plane, project_velocity


HORIZON = 3.
RADIUS = .8
TICK = .3
CELL = .08
ACCELERATION = .8
SCENARIO_SAMPLES = ((0., 1.), (-.35, 1.), (.35, 1.), (0., .65), (0., 1.30))


@dataclass(frozen=True)
class PeerForecast:
    agent: Agent
    at: Callable


@dataclass(frozen=True)
class Scene:
    pose: tuple
    now: float
    speed: float
    velocity: tuple
    radius: float
    obstacles: tuple
    peers: tuple
    reference: tuple
    angles: tuple
    edge_safe: Callable
    holding_safe: Callable
    goal_score: Callable
    deadline: float
    expansions: int
    rng: object
    stats: dict
    rejoin_path: tuple = ()

    @property
    def origin(self):
        return self.pose[:2]

    def expired(self):
        return time.perf_counter() >= self.deadline

    def edge(self, a, b, start, end):
        if self.expired() or end <= start or end > HORIZON + 1e-8:
            return False
        if max(math.dist(self.origin, a), math.dist(self.origin, b)) > RADIUS + 1e-8:
            return False
        if math.dist(a, b) > self.speed * (end - start) + 1e-8:
            return False
        self.stats['edge_checks'] += 1
        return self.edge_safe(a, b, self.now + start, self.now + end)

    def segment(self, a, b, start, end):
        sections = max(1, math.ceil(math.dist(a, b) / CELL), math.ceil((end-start) / TICK))
        return all(self.edge(lerp(a, b, i / sections), lerp(a, b, (i+1) / sections),
                             start + (end-start) * i / sections,
                             start + (end-start) * (i+1) / sections)
                   for i in range(sections))

    def hold(self, point, arrival):
        return not self.expired() and self.holding_safe(point, self.now+arrival,
                                                        self.now+arrival+.6)

    def result(self, side, chain):
        points, times = zip(*chain)
        return EscapePlan(side, points[-1], points, self.now,
                          tuple(self.now + value for value in times))

    def goals(self):
        goals = [(side, step_from(self.origin, angle, distance))
                 for side, angle in self.angles for distance in (.56, .72)]
        return sorted(goals, key=lambda item: self.goal_score(item[1]))


def lerp(a, b, fraction):
    return tuple(x + (y-x)*fraction for x, y in zip(a, b))


def step_from(point, angle, distance):
    return point[0]+distance*math.cos(angle), point[1]+distance*math.sin(angle)


def segment_projection(point, a, b):
    delta = (b[0]-a[0], b[1]-a[1])
    length2 = delta[0]**2 + delta[1]**2
    fraction = 0. if length2 < 1e-12 else sum((p-x)*d for p, x, d in zip(point, a, delta))/length2
    return lerp(a, b, min(1., max(0., fraction)))


def segment_distance(point, a, b):
    return math.dist(point, segment_projection(point, a, b))


def timed_guide(scene, points, wait=0.):
    chain = [(scene.origin, 0.)]
    if wait > 0.:
        chain.append((scene.origin, wait))
    for point in points:
        previous, start = chain[-1]
        duration = math.dist(previous, point)/scene.speed
        if duration > 1e-8:
            chain.append((point, start+duration))
    return chain


def feasible(scene, chain):
    return all(scene.segment(a, b, start, end)
               for (a, start), (b, end) in zip(chain, chain[1:])) and scene.hold(*chain[-1])


def direct_plans(scene):
    for side, point in scene.goals():
        chain = timed_guide(scene, [point])
        if feasible(scene, chain):
            yield scene.result(side, chain)
        if scene.expired():
            return


def stopped_edge(scene, first, last, start):
    """Check a stop-to-stop primitive along its acceleration/deceleration profile."""
    distance = math.dist(first, last)
    rise = min(scene.speed / ACCELERATION, math.sqrt(distance / ACCELERATION))
    cruise = max(0., (distance-ACCELERATION*rise**2) / (ACCELERATION*rise))
    duration = 2*rise + cruise
    slots = max(1, math.ceil(duration/TICK - 1e-9))
    stretch = slots*TICK/duration
    sections = max(4, math.ceil(distance/CELL), slots)

    def progress(t):
        if t <= rise:
            return .5*ACCELERATION*t*t
        if t >= duration-rise:
            return distance-.5*ACCELERATION*(duration-t)**2
        return .5*ACCELERATION*rise**2 + (t-rise)*ACCELERATION*rise

    chain = [(lerp(first, last, progress(duration*i/sections)/distance),
              start + duration*i*stretch/sections) for i in range(sections+1)]
    if all(scene.edge(a, b, ta, tb) for (a, ta), (b, tb) in zip(chain, chain[1:])):
        return slots, chain
    return slots, None


def sipp(scene):
    """Safe-interval projection with stopped motion primitives on a local lattice."""
    last = round(HORIZON/TICK)
    goals = scene.goals()
    lattice = {}
    for side, point in goals:
        key = tuple(round((point[i]-scene.origin[i])/CELL) for i in (0, 1))
        lattice.setdefault(key, side)

    def xy(key):
        return tuple(scene.origin[i]+CELL*key[i] for i in (0, 1))

    hold_cache = {}

    def can_wait(key, tick):
        state = key, tick
        if state not in hold_cache:
            point = xy(key)
            hold_cache[state] = scene.edge(point, point, tick*TICK, (tick+1)*TICK)
        return hold_cache[state]

    def interval_start(key, tick):
        while tick and can_wait(key, tick-1):
            tick -= 1
        return tick

    start = ((0, 0), 0)
    queue = [(0., 0, start)]
    arrivals = {start: 0}
    histories = {start: [(scene.origin, 0.)]}
    while queue and scene.stats['expanded'] < scene.expansions and not scene.expired():
        _, arrival, state = heapq.heappop(queue)
        if arrival != arrivals[state]:
            continue
        scene.stats['expanded'] += 1
        key, _ = state
        a = xy(key)
        if key in lattice and scene.hold(a, arrival*TICK):
            return scene.result(lattice[key], histories[state])
        # Include terminal connectors and short grid moves in interval projection.
        neighbors = list(lattice) + [(key[0]+dx, key[1]+dy)
                                     for dx, dy in itertools.product((-2, -1, 0, 1, 2), repeat=2)
                                     if abs(dx)+abs(dy) in (1, 2)]
        for depart in range(arrival, last):
            if depart > arrival and not can_wait(key, depart-1):
                break
            for target in dict.fromkeys(neighbors):
                if scene.expired():
                    return None
                b = xy(target)
                if target == key or math.dist(scene.origin, b) > RADIUS:
                    continue
                slots, chain = stopped_edge(scene, a, b, depart*TICK)
                reached = depart+slots
                if chain is None or reached > last:
                    continue
                next_state = (target, interval_start(target, reached))
                if reached >= arrivals.get(next_state, math.inf):
                    continue
                arrivals[next_state] = reached
                prior = histories[state].copy()
                if depart > arrival:
                    prior.append((a, depart*TICK))
                histories[next_state] = prior+chain[1:]
                estimate = min(math.dist(b, xy(goal))/scene.speed for goal in lattice)
                heapq.heappush(queue, (reached*TICK+estimate, reached, next_state))
                # Keep a fully checked terminal solution even if the budget
                # expires before its queue entry can be expanded.
                if target in lattice and scene.hold(b, reached*TICK):
                    candidate = scene.result(lattice[target], histories[next_state])
                    return candidate
    return None


def bidirectional(scene):
    """Fixed-budget two-tree space-time search inspired by ST-RRT*."""
    forward = [[(scene.origin, 0.)]]
    best = next(direct_plans(scene), None)
    backward = [[(point, arrival)] for _, point in scene.goals()
                for arrival in (2.4, HORIZON) if scene.hold(point, arrival)]
    sides = {point: side for side, point in scene.goals()}
    for k in range(scene.expansions):
        if scene.expired() or not backward:
            break
        scene.stats['expanded'] += 1
        backwards = bool(k % 2)
        active, opposite = (backward, forward) if backwards else (forward, backward)
        random_time = scene.rng.uniform(.15, HORIZON-.15)
        sample = step_from(scene.origin, scene.rng.uniform(-math.pi, math.pi),
                           RADIUS*math.sqrt(scene.rng.random()))
        nodes = [path for path in active if (path[0 if backwards else -1][1] > random_time)
                 == backwards and path[0 if backwards else -1][1] != random_time]
        if not nodes:
            continue
        end_index = 0 if backwards else -1
        parent = min(nodes, key=lambda path: math.dist(path[end_index][0], sample)
                     + abs(path[end_index][1]-random_time)*scene.speed)
        point, stamp = parent[end_index]
        delta = random_time-stamp
        fraction = min(1., .6/abs(delta))
        arrival = stamp + delta*fraction
        distance = math.dist(point, sample)
        new_point = lerp(point, sample, min(fraction, .16/max(distance, 1e-9),
                                             scene.speed*abs(arrival-stamp)/max(distance, 1e-9)))
        node = (new_point, arrival)
        first, last = (node, parent[0]) if backwards else (parent[-1], node)
        if not scene.segment(first[0], last[0], first[1], last[1]):
            continue
        path = [node]+parent if backwards else parent+[node]
        active.append(path)
        connections = []
        for other in opposite:
            left, right = (other, path) if backwards else (path, other)
            a, ta = left[-1]
            b, tb = right[0]
            if tb > ta and math.dist(a, b) <= scene.speed*(tb-ta):
                connections.append((math.dist(a, b), left, right))
        for _, left, right in sorted(connections, key=lambda row: row[0])[:3]:
            a, ta = left[-1]
            b, tb = right[0]
            if scene.segment(a, b, ta, tb):
                terminal = right[-1][0]
                candidate = scene.result(sides[terminal], left+right)
                if best is None or (scene.goal_score(candidate.goal), candidate.arrival_times[-1]) < (
                        scene.goal_score(best.goal), best.arrival_times[-1]):
                    best = candidate
                break
    return best


def corridor_candidates(scene):
    """Straight, left-bent and right-bent seeds sampled independently."""
    for side, goal in scene.goals():
        midpoint = lerp(scene.origin, goal, .5)
        angle = math.atan2(goal[1]-scene.origin[1], goal[0]-scene.origin[0])
        yield side, 'direct', [goal]
        for sign, label in ((1, 'left_bend'), (-1, 'right_bend')):
            for width in (.10, .20):
                via = step_from(midpoint, angle+sign*math.pi/2, width)
                yield side, label, [via, goal]


def topology(scene):
    best_by_class = {}
    nearest = scene.obstacles[0] if scene.obstacles else None
    for side, label, points in corridor_candidates(scene):
        if scene.expired():
            break
        scene.stats['expanded'] += 1
        chain = timed_guide(scene, points)
        if feasible(scene, chain):
            if nearest:
                closest, stamp = min(chain[1:], key=lambda row:
                                     math.dist(row[0], predicted(nearest, row[1])))
                obstacle = predicted(nearest, stamp)
                bearing = (points[-1][0]-scene.origin[0], points[-1][1]-scene.origin[1])
                cross = bearing[0]*(closest[1]-obstacle[1])-bearing[1]*(closest[0]-obstacle[0])
                label = side, 'left' if cross > 0. else 'right'
            else:
                label = side, label
            length = sum(math.dist(a[0], b[0]) for a, b in zip(chain, chain[1:]))
            score = (scene.goal_score(points[-1]), length)
            incumbent = best_by_class.get(label)
            if incumbent is None or score < incumbent[0]:
                best_by_class[label] = score, scene.result(side, chain)
    scene.stats['feasible_classes'] = sorted(best_by_class)
    best = min(best_by_class.values(), key=lambda row: row[0], default=None)
    return best[1] if best else None


def local_agents(scene):
    return tuple((other, 1.) for other in scene.obstacles[:6]) + tuple(
        (peer.agent, .5) for peer in scene.peers)


def barrier_plane(scene, other):
    delta = np.subtract(scene.origin, other.position)
    distance = float(np.linalg.norm(delta))
    if distance < 1e-8:
        return None
    normal = delta/distance
    radius = scene.radius+other.radius
    return normal, float(normal @ other.velocity)-2.*(distance**2-radius**2)/(2.*distance)


def accelerate(scene, velocity, duration):
    """Transition to the sampled velocity under the same translational limit."""
    origin = scene.origin
    current = np.asarray(scene.velocity)
    target = np.asarray(velocity)
    ramp = np.linalg.norm(target-current)/ACCELERATION
    end = max(duration, ramp)
    times = sorted({0., float(ramp), end, *(end*k/8 for k in range(1, 8))})

    def position(t):
        first = min(t, ramp)
        return tuple(np.asarray(origin) + current*first
                     + (target-current)*(.5*first**2/max(ramp, 1e-9))
                     + target*max(0., t-ramp))

    return [(position(t), t) for t in times]


def velocity_guide(scene, method):
    own = Agent(scene.origin, scene.velocity, scene.radius)
    nearby = local_agents(scene)
    if method == 'barrier_guidance':
        planes = [barrier_plane(scene, other) for other, _ in nearby]
        if any(plane is None for plane in planes):
            return None
    elif method == 'orca_guidance':
        planes = [orca_plane(own, other, responsibility) for other, responsibility in nearby]
    else:
        planes = []
    horizon = 1.8
    best = None
    for _, endpoint in scene.goals():
        if scene.expired():
            break
        angle = math.atan2(endpoint[1]-scene.origin[1], endpoint[0]-scene.origin[0])
        preferred = step_from((0., 0.), angle, scene.speed)
        if method == 'avo_guidance':
            velocities = [step_from((0., 0.), angle+offset, scene.speed*scale)
                          for offset in (0., .30, -.30, .60, -.60) for scale in (1., .65)]
        else:
            proposed = project_velocity(preferred, scene.speed, planes)
            velocities = [] if proposed is None else [proposed]
        for velocity in velocities:
            if scene.expired():
                break
            scene.stats['expanded'] += 1
            if method == 'avo_guidance':
                chain = accelerate(scene, velocity, horizon)
            else:
                end = tuple(p+v*horizon for p, v in zip(scene.origin, velocity))
                chain = [(scene.origin, 0.), (end, horizon)]
            target = chain[-1][0]
            if math.dist(scene.origin, target) < .09 or not feasible(scene, chain):
                continue
            cost = (scene.goal_score(target), math.dist(velocity, preferred))
            if best is None or cost < best[0]:
                bearing = math.atan2(target[1]-scene.origin[1], target[0]-scene.origin[0])
                lateral = math.sin(bearing-scene.pose[2])
                side = ('left' if lateral > .5 else 'right' if lateral < -.5 else
                        'rear' if math.cos(bearing-scene.pose[2]) < 0. else 'front')
                best = cost, scene.result(side, chain)
    return best[1] if best else None


def predicted(agent, t):
    return tuple(p+t*v for p, v in zip(agent.position, agent.velocity))


def group_guide(scene):
    """Approximate group envelopes with capsules between co-moving tracks."""
    groups = [(a, b) for a, b in itertools.combinations(scene.obstacles[:6], 2)
              if math.dist(a.position, b.position) < 1.25 and
              math.dist(a.velocity, b.velocity) < .35 and
              math.hypot(*a.velocity) > .12 and math.hypot(*b.velocity) > .12]
    scene.stats['co_moving_pairs'] = len(groups)
    best = None
    for side, _, points in corridor_candidates(scene):
        if scene.expired():
            break
        chain = timed_guide(scene, points)
        scene.stats['expanded'] += 1
        if not feasible(scene, chain):
            continue
        penalty = 0.
        held_chain = chain+[(chain[-1][0], chain[-1][1]+.6)]
        for (a, start), (b, end) in zip(held_chain, held_chain[1:]):
            for fraction in (.25, .5, .75, 1.):
                point = lerp(a, b, fraction)
                t = start+(end-start)*fraction
                for p, q in groups:
                    radius = max(p.radius, q.radius)+scene.radius+.12
                    gap = segment_distance(point, predicted(p, t), predicted(q, t))
                    penalty += max(0., radius-gap)
        if penalty > 1e-9:
            continue
        score = scene.goal_score(points[-1]), chain[-1][1]
        if best is None or score < best[0]:
            best = score, scene.result(side, chain)
    return best[1] if best else None


def scenarios(scene):
    """Stress-test each path under constant velocity, heading and speed changes."""
    moving = tuple(o for o in scene.obstacles[:4] if math.hypot(*o.velocity) > .08)
    samples = SCENARIO_SAMPLES
    scene.stats['motion_scenarios'] = len(samples)
    best = None
    for side, _, points in corridor_candidates(scene):
        if scene.expired():
            break
        chain = timed_guide(scene, points)
        scene.stats['expanded'] += 1
        if not feasible(scene, chain):
            continue
        safe = True
        for turn, scale in samples:
            if scene.expired():
                return best[1] if best else None
            for obstacle in moving:
                vx, vy = obstacle.velocity
                velocity = (scale*(vx*math.cos(turn)-vy*math.sin(turn)),
                            scale*(vx*math.sin(turn)+vy*math.cos(turn)))
                probe = Agent(obstacle.position, velocity, obstacle.radius)
                held_chain = chain+[(chain[-1][0], chain[-1][1]+.6)]
                if any(swept_separation(a, b, predicted(probe, ta), predicted(probe, tb))
                       < scene.radius+probe.radius for (a, ta), (b, tb) in zip(held_chain, held_chain[1:])):
                    safe = False
                    break
            if not safe:
                break
        if safe:
            score = scene.goal_score(points[-1]), chain[-1][1]
            if best is None or score < best[0]:
                best = score, scene.result(side, chain)
    return best[1] if best else None


def peer_contact(scene, chain):
    """Return the first conflicting traversal against the published peer intent."""
    for (a, start), (b, end) in zip(chain, chain[1:]):
        sections = max(1, math.ceil((end-start)/TICK))
        for i in range(sections):
            ta, tb = start+(end-start)*i/sections, start+(end-start)*(i+1)/sections
            for peer in scene.peers:
                if swept_separation(lerp(a, b, i/sections), lerp(a, b, (i+1)/sections),
                                    peer.at(scene.now+ta), peer.at(scene.now+tb)) < .42:
                    return ta, tb
    return None


def conflicts(scene):
    """Retiming around peer reservations, a local adaptation of CCBS."""
    best = None
    for side, _, points in corridor_candidates(scene):
        wait = 0.
        for _ in range(4):
            if scene.expired():
                return best[1] if best else None
            chain = timed_guide(scene, points, wait)
            scene.stats['expanded'] += 1
            if chain[-1][1] > HORIZON:
                break
            conflict = peer_contact(scene, chain)
            if conflict is None:
                if feasible(scene, chain):
                    rank = chain[-1][1], scene.goal_score(chain[-1][0])
                    if best is None or rank < best[0]:
                        best = rank, scene.result(side, chain)
                break
            # Waiting cannot resolve a conflict in the occupied starting pocket.
            if conflict[1] <= wait+1e-8:
                break
            wait += max(TICK, conflict[1]-conflict[0])
    return best[1] if best else None


def merge(scene):
    """Rank temporary pockets by a feasible reconnect to the shared reference."""
    best = None
    for side, _, points in corridor_candidates(scene):
        if scene.expired():
            break
        chain = timed_guide(scene, points)
        scene.stats['expanded'] += 1
        if not feasible(scene, chain):
            continue
        point, arrival = chain[-1]
        reconnect = []
        for target, end in scene.reference:
            distance = math.dist(point, target)
            if end-arrival >= max(TICK, distance/scene.speed)-1e-9 and scene.segment(point, target, arrival, end):
                reconnect.append(end)
        rank = min(reconnect, default=math.inf), scene.goal_score(point), arrival
        if best is None or rank < best[0]:
            best = rank, scene.result(side, chain)
    if best:
        scene.stats['reconnect_found'] = math.isfinite(best[0][0])
        return best[1]
    return None


def local_rejoin_path(points, origin, reach=1.2):
    """Keep a forward slice of the current route near the measured robot."""
    if len(points) < 2:
        return ()
    projections = ((segment_projection(origin, a, b), i)
                   for i, (a, b) in enumerate(zip(points, points[1:])))
    start, index = min(projections, key=lambda item: math.dist(origin, item[0]))
    if math.dist(origin, start) > .55:
        return ()

    local = [start]
    for point in points[index+1:]:
        length = math.dist(local[-1], point)
        if length < 1e-9:
            continue
        if length >= reach:
            local.append(lerp(local[-1], point, reach / length))
            break
        local.append(point)
        reach -= length
    return tuple(local)


def motion_scenario_probes(agents):
    """Perturb only the two highest-priority translating tracks."""
    moving = [agent for agent in agents if math.hypot(*agent.velocity) > .08][:2]
    probes = []
    for agent in moving:
        vx, vy = agent.velocity
        for turn, scale in SCENARIO_SAMPLES:
            velocity = (scale*(vx*math.cos(turn)-vy*math.sin(turn)),
                        scale*(vx*math.sin(turn)+vy*math.cos(turn)))
            probes.append(Agent(agent.position, velocity, agent.radius))
    return tuple(probes)


def robust_clearance(chain, probes, radius, hold, deadline):
    """Return a negative witness, the minimum safe gap, or None on timeout."""
    point, arrival = chain[-1]
    held = (*chain, (point, arrival+hold))
    margin = math.inf
    for probe in probes:
        if time.perf_counter() >= deadline:
            return None
        before = predicted(probe, held[0][1])
        for (a, _), (b, end) in zip(held, held[1:]):
            after = predicted(probe, end)
            gap = swept_separation(a, b, before, after) - radius - probe.radius
            margin = min(margin, gap)
            if margin < 0.:
                return margin
            before = after
    return margin if time.perf_counter() < deadline else None


def acceleration_robust_rejoin(scene):
    """Generate, validate, then rank local guides under the shared time budget."""
    probes = motion_scenario_probes(scene.obstacles)
    scene.stats.update(motion_scenarios=len(SCENARIO_SAMPLES),
                       scenario_tracks=len(probes)//len(SCENARIO_SAMPLES),
                       reference_available=bool(scene.rejoin_path), scenario_rejections=0)
    best = None
    # Try each direction at full speed before testing slower alternatives.
    for scale, (side, angle) in itertools.product((1., .65), scene.angles):
        if scene.expired() or scene.stats['expanded'] >= scene.expansions:
            break
        scene.stats['expanded'] += 1
        speed = scene.speed*scale
        velocity = step_from((0., 0.), angle, speed)
        chain = accelerate(scene, velocity, 1.8)
        point, start = chain[-1]
        brake = speed/ACCELERATION
        for fraction in (.5, 1.):
            elapsed = fraction*brake
            stopped = tuple(p + v*elapsed*(1. - .5*fraction) for p, v in zip(point, velocity))
            chain.append((stopped, start + elapsed))
        target, arrival = chain[-1]
        if arrival + .6 > HORIZON or math.dist(scene.origin, target) < .09:
            continue
        if not feasible(scene, chain):
            continue
        margin = robust_clearance(chain, probes, scene.radius, .6, scene.deadline)
        if margin is None:
            break
        if margin < 0.:
            scene.stats['scenario_rejections'] += 1
            continue

        rejoin = None
        if scene.rejoin_path:
            rejoin = min((segment_distance(target, a, b)
                          for a, b in zip(scene.rejoin_path, scene.rejoin_path[1:])),
                         default=math.dist(target, scene.rejoin_path[0]))
        lower_bound = rejoin/scene.speed if rejoin is not None else None
        # The join estimate influences ranking only. Actual recovery is still
        # planned and checked by the coordinator and MPC after the threat clears.
        score = arrival + (lower_bound or 0.) + .1*scene.goal_score(target)
        rank = (score, -margin)
        if best is None or rank < best:
            best = rank
            plan = scene.result(side, chain)
            scene.stats.update(robust_margin_m=margin if math.isfinite(margin) else None,
                               rejoin_distance_m=rejoin, rejoin_lower_bound_s=lower_bound)
    return plan if best is not None else None


PLANNERS = {
    'sipp_ip': sipp,
    'bidirectional_space_time': bidirectional,
    'topology_guidance': topology,
    'orca_guidance': lambda scene: velocity_guide(scene, 'orca_guidance'),
    'avo_guidance': lambda scene: velocity_guide(scene, 'avo_guidance'),
    'group_prediction': group_guide,
    'safe_horizon_scenarios': scenarios,
    'barrier_guidance': lambda scene: velocity_guide(scene, 'barrier_guidance'),
    'conflict_intervals': conflicts,
    'formation_merge': merge,
    NE0_PLANNER: acceleration_robust_rejoin,
}


def experimental_escape(method, scene):
    scene.stats.update(edge_checks=0, expanded=0)
    plan = PLANNERS[method](scene)
    scene.stats['status'] = 'found' if plan is not None else 'deadline' if scene.expired() else 'no_plan'
    return plan
