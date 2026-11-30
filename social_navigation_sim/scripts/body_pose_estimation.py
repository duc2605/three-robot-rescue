"""OpenPose MobileNet keypoints and RGB-D torso orientation (not Part-HOE).

Run one pose inference per YOLO crop. Never take heatmap maxima over a scene
containing multiple people, which can join shoulders from different people.
"""
import math
import cv2
import numpy as np
from vision_regions import unrotate_point


PAIRS = [(1, 2), (2, 3), (3, 4), (1, 5), (5, 6), (6, 7),
         (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13),
         (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]


def focused_body_index(boxes, locations, target):
    """Choose a measured person near the requested point, favouring its full box."""
    target = np.asarray(target, float)
    if target.shape != (2,) or not np.isfinite(target).all():
        return None
    candidates = [(float(np.linalg.norm(np.asarray(point)[:2]-target)), index)
                  for index, point in locations.items()
                  if 0 <= index < len(boxes) and np.asarray(point).shape in ((2,), (3,))
                  and np.isfinite(point).all()
                  and max(boxes[index][2]-boxes[index][0], boxes[index][3]-boxes[index][1]) >= 48
                  and min(boxes[index][2]-boxes[index][0], boxes[index][3]-boxes[index][1]) >= 16]
    distance, seed = min(candidates, default=(math.inf, -1))
    if distance > .75:
        return None
    center = [(boxes[seed][0]+boxes[seed][2])/2, (boxes[seed][1]+boxes[seed][3])/2]
    same_person = [index for error, index in candidates if error <= min(.75, distance+.5)
                   and boxes[index][0] <= center[0] <= boxes[index][2]
                   and boxes[index][1] <= center[1] <= boxes[index][3]]
    return max(same_person, key=lambda i: (boxes[i][2]-boxes[i][0])*(boxes[i][3]-boxes[i][1]))


def estimate_bodies(net, image, boxes, size=256, maximum=3, threshold=0.25, offset=0,
                    priority_index=None):
    result = {}
    # Rotate the bounded crop budget so small/occluded viewers get a turn too.
    order = sorted(range(len(boxes)), key=lambda i: (
        boxes[i][2]-boxes[i][0] > 1.3*(boxes[i][3]-boxes[i][1]),
        (boxes[i][2]-boxes[i][0])*(boxes[i][3]-boxes[i][1])), reverse=True)
    if order:
        start = offset % len(order)
        order = order[start:]+order[:start]
        if priority_index in order:
            order.remove(priority_index)
            order.insert(0, priority_index)
        order = order[:maximum]
    for index in order:
        x1, y1, x2, y2, _ = boxes[index]
        if max(y2-y1, x2-x1) < 48 or min(y2-y1, x2-x1) < 16:
            continue
        padx, pady = 0.08 * (x2 - x1), 0.04 * (y2 - y1)
        left, right = max(0, int(x1 - padx)), min(image.shape[1], int(x2 + padx + 1))
        top, bottom = max(0, int(y1 - pady)), min(image.shape[0], int(y2 + pady + 1))
        crop = image[top:bottom, left:right]
        horizontal = x2-x1 > 1.3*(y2-y1)
        rotations = (1, -1) if horizontal else (0,)
        best, best_score = {}, -1.
        for rotation in rotations:
            rotated = (cv2.rotate(crop, cv2.ROTATE_90_CLOCKWISE if rotation == 1
                                 else cv2.ROTATE_90_COUNTERCLOCKWISE) if rotation else crop)
            target_size = max(size, 256) if horizontal else size
            ratio = min(target_size/rotated.shape[1], target_size/rotated.shape[0])
            width, height = round(rotated.shape[1]*ratio), round(rotated.shape[0]*ratio)
            dx, dy = (target_size-width)//2, (target_size-height)//2
            padded = np.full((target_size, target_size, 3), 127, np.uint8)
            padded[dy:dy+height, dx:dx+width] = cv2.resize(rotated, (width, height))
            net.setInput(cv2.dnn.blobFromImage(padded, 1., (target_size, target_size),
                                              (127.5, 127.5, 127.5), swapRB=True))
            heatmaps = net.forward()
            if heatmaps.ndim != 4 or heatmaps.shape[1] < 18:
                raise ValueError('Body model must output NCHW COCO-18 heatmaps')
            points = {}
            for joint, heatmap in enumerate(heatmaps[0, :18]):
                _, confidence, _, peak = cv2.minMaxLoc(heatmap)
                if not math.isfinite(confidence) or confidence < threshold:
                    continue
                u = ((peak[0]+.5)*target_size/heatmap.shape[1]-dx)/ratio
                v = ((peak[1]+.5)*target_size/heatmap.shape[0]-dy)/ratio
                px, py = unrotate_point(u, v, crop.shape[1], crop.shape[0], rotation)
                if 0 <= px < crop.shape[1] and 0 <= py < crop.shape[0]:
                    points[joint] = (float(px+left), float(py+top), min(1., float(confidence)))
            score = sum(p[2] for p in points.values())
            if score > best_score:
                best, best_score = points, score
        result[index] = best
    return result


def locate_joints(points, depth, info, transform, transform_point, body_depth, measurements=None):
    result = {}
    if depth is None or transform is None:
        return result
    for joint, (u, v, score) in points.items():
        x, y = round(u), round(v)
        patch = depth[max(0, y - 3):y + 4, max(0, x - 3):x + 4]
        valid = patch[np.isfinite(patch) & (patch > 0.25) & (patch < 7.5)]
        if len(valid) < 9 or np.percentile(valid, 80) - np.percentile(valid, 20) > 0.25:
            continue
        z = float(np.median(valid))
        if abs(z - body_depth) > 0.75:
            continue
        optical = np.array([(u - info.k[2]) * z / info.k[0], (v - info.k[5]) * z / info.k[4], z])
        world = transform_point(optical, transform)
        if np.all(np.isfinite(world)) and 0.02 < world[2] < 2.5:
            result[joint] = [*map(float, world), score]
            if measurements is not None:
                measurements[joint] = dict(pixel=[float(u), float(v)], depth_m=z,
                    depth_spread_m=float(np.percentile(valid, 80)-np.percentile(valid, 20)),
                    confidence=float(score), world=list(map(float, world)))
    return result


def torso_position(joints):
    """Use the same anatomical shoulder midpoint across viewpoints."""
    if not all(j in joints and joints[j][3] >= .4 for j in (2, 5)):
        return None
    right, left = (np.asarray(joints[j][:3], float) for j in (2, 5))
    width = np.linalg.norm((left-right)[:2])
    if not .16 < width < .65 or abs(left[2]-right[2]) > .22:
        return None
    center = (right+left)/2
    if 1 in joints and np.linalg.norm(np.asarray(joints[1][:3])-center) > .3:
        return None
    return center


def face_landmark_orientation(joints):
    """Approximate head forward from RGB-D nose, eye and ear landmarks.

    A profile may have no detectable frontal face and no visible hips. Require
    actual facial landmarks rather than pointing an unknown person at a TV.
    One-sided profiles have lateral bias; this is a head-direction cue only.
    """
    if 0 not in joints or joints[0][3] < .4:
        return None, 0.
    nose = np.asarray(joints[0][:3])
    if not .65 < nose[2] < 2.5:
        return None, 0.
    ears, scores = [], [joints[0][3]]
    for eye, ear in ((14, 16), (15, 17)):
        if eye not in joints or ear not in joints or min(joints[eye][3], joints[ear][3]) < .4:
            continue
        e, side = np.asarray(joints[eye][:3]), np.asarray(joints[ear][:3])
        forward = nose-side
        length = np.linalg.norm(forward[:2])
        if (not .06 < length < .24 or abs(forward[2]) > .10 or abs(e[2]-nose[2]) > .10
                or (e-side)[:2] @ forward[:2] <= 0
                or np.linalg.norm(e-nose) > .16):
            continue
        ears.append(side)
        scores.extend((joints[eye][3], joints[ear][3]))
    if not ears:
        return None, 0.
    forward = nose-np.mean(ears, axis=0)
    if len(ears) == 1:
        # Remove the lateral ear-to-nose component with measured eye geometry.
        # A one-sided face without that baseline remains a low-quality cue.
        if not all(j in joints and joints[j][3] >= .4 for j in (14, 15)):
            if np.linalg.norm(forward[:2]) < .04:
                return None, 0.
            return math.atan2(forward[1], forward[0]), .55
        lateral = np.asarray(joints[14][:2])-np.asarray(joints[15][:2])
        width = np.linalg.norm(lateral)
        if not .025 < width < .12:
            return None, 0.
        lateral /= width
        forward[:2] -= (forward[:2] @ lateral)*lateral
    if np.linalg.norm(forward[:2]) < .04:
        return None, 0.
    return math.atan2(forward[1], forward[0]), min(.8, .45+min(scores))


def fit_profile_orientation(joints):
    """Fit measured nose/eye/ear points to an approximate metric head template.

    Canonical axes are right, forward, up. The template removes the lateral
    component of a one-sided ear-to-nose vector without using a target bearing.
    Dimensions and fit gates are engineering approximations for upright heads.
    """
    template = {0: [0., .10, 0.], 14: [.032, .075, .03],
                15: [-.032, .075, .03], 16: [.075, 0., 0.], 17: [-.075, 0., 0.]}
    ids = [j for j in template if j in joints and joints[j][3] >= .4
           and np.all(np.isfinite(joints[j]))]
    if (0 not in ids or not any(eye in ids and ear in ids for eye, ear in ((14, 16), (15, 17)))
            or not .65 < joints[0][2] < 2.5):
        return None
    model = np.asarray([template[j] for j in ids])
    measured = np.asarray([joints[j][:3] for j in ids])
    weights = np.asarray([joints[j][3] for j in ids], float)
    weights /= weights.sum()
    model_center = weights @ model
    measured_center = weights @ measured
    local, world = model-model_center, measured-measured_center
    # Degenerate/duplicated peaks cannot determine a 3D face orientation.
    singular = np.linalg.svd(world*np.sqrt(weights[:, None]), compute_uv=False)
    if singular[1] < .008:
        return None
    left, values, right = np.linalg.svd((local*weights[:, None]).T @ world)
    handedness = np.array([1., 1., np.linalg.det(right.T @ left.T)])
    rotation = right.T @ np.diag(handedness) @ left.T
    scale = float(values @ handedness / np.sum(weights[:, None]*local**2))
    residual = scale*local @ rotation.T-world
    rmse = float(np.sqrt(weights @ np.sum(residual**2, axis=1)))
    forward = rotation[:, 1]
    if (not .6 <= scale <= 1.6 or rmse > .025
            or rotation[2, 2] < math.cos(math.radians(45)) or np.linalg.norm(forward[:2]) < .5):
        return None
    return dict(heading=math.atan2(forward[1], forward[0]),
                quality=float(min(.75, .45+min(joints[j][3] for j in ids))),
                uncertainty_deg=20., rmse_m=rmse, scale=scale, landmarks=ids)


def orientation_measurement(joints, head_yaw=None):
    """Prefer measured head direction, then two consistent torso baselines.

    Confidence gates and angular allowances are engineering thresholds.
    No target position contributes to the estimated person direction.
    """
    if head_yaw is not None and not math.isfinite(head_yaw):
        head_yaw = None
    face_quality = .85
    method, uncertainty, profile_fit = 'pnp', 12., None
    if head_yaw is None:
        head_yaw, face_quality = face_landmark_orientation(joints)
        method = 'rgbd_face_axis'
        if face_quality < .65:
            head_yaw = None
            profile_fit = fit_profile_orientation(joints)
            if profile_fit is not None:
                head_yaw, face_quality = profile_fit['heading'], profile_fit['quality']
                method, uncertainty = 'rgbd_profile_fit', profile_fit['uncertainty_deg']
    forwards, quality = [], []
    for right, left, minimum_height in ((2, 5, 0.85), (8, 11, 0.4)):
        if right not in joints or left not in joints:
            continue
        if min(joints[right][3], joints[left][3]) < .4:
            continue
        a, b = np.asarray(joints[right][:3]), np.asarray(joints[left][:3])
        axis = b - a
        width = float(np.linalg.norm(axis[:2]))
        if not 0.16 < width < 0.65 or abs(axis[2]) > 0.22 or min(a[2], b[2]) < minimum_height:
            continue
        forwards.append(np.array([axis[1], -axis[0]]) / width)
        quality.append(min(joints[right][3], joints[left][3]))
    if head_yaw is not None:
        return dict(heading=float(head_yaw), quality=float(face_quality), source='head',
                    method=method, profile_fit=profile_fit,
                    uncertainty_deg=uncertainty, torso_heading=None if not forwards else
                    math.atan2(float(np.mean(forwards, axis=0)[1]), float(np.mean(forwards, axis=0)[0])))
    if len(forwards) < 2:
        return dict(heading=None, quality=0., source='unknown', uncertainty_deg=None, torso_heading=None)
    if len(forwards) == 2 and forwards[0] @ forwards[1] < math.cos(math.radians(35)):
        return dict(heading=None, quality=0., source='unknown', uncertainty_deg=None, torso_heading=None)
    direction = np.mean(forwards, axis=0)
    angle = math.atan2(direction[1], direction[0])
    return dict(heading=angle, quality=float(min(.75, .45+min(quality))), source='body',
                uncertainty_deg=20., torso_heading=angle)


def torso_orientation(joints, head_yaw=None):
    measured = orientation_measurement(joints, head_yaw)
    return measured['heading'], measured['quality']


def visibility(joints):
    upper = sum(j in joints for j in (1, 2, 3, 4, 5, 6, 7))
    lower = sum(j in joints for j in (8, 9, 10, 11, 12, 13))
    if upper >= 3:
        return 'full' if lower >= 3 else 'upper_body'
    return 'legs_only' if lower >= 2 else 'insufficient'
