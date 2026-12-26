"""Shared kinematics, timing and gesture composition in authoring space.

The bind canvas points down. R/L are the actor's sides. Length channels are
percentages of the calibration unit, angles are in degrees. Mid-key time is
explicit, so adding a control does not shift any other joint.
"""

from bisect import bisect_right
from math import atan2, cos, degrees, dist, isfinite, radians, sin, sqrt
from re import fullmatch

ROOT = ("sway", "rise", "lean", "hips", "bend", "twist")
LIMB = ("lift", "arm", "fore", "curl", "wrist", "turn", "knee", "step", "tip", "travel")
CHANNELS = ROOT + tuple(f"{side}.{k}" for side in "RL" for k in LIMB)
RANGES = dict(
    sway=(-25, 25),
    rise=(-20, 20),
    lean=(-22, 22),
    hips=(-16, 16),
    bend=(-8, 24),
    twist=(-0.16, 0.16),
    lift=(-10, 14),
    arm=(-55, 152),
    fore=(-195, 220),
    curl=(0, 0.66),
    wrist=(-95, 95),
    turn=(0, 1),
    knee=(-17, 17),
    step=(-6, 25),
    tip=(0, 14),
    travel=(-23, 23),
)


def mix(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def rotate(v, angle):
    a = radians(angle)
    return (v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a))


def reach(root, target, upper, lower, bend):
    """Two-bone IK with a stable elbow branch, including singular/unreachable goals."""
    if (
        len(root) != 2
        or len(target) != 2
        or min(upper, lower) <= 0
        or bend not in (-1, 1)
        or not all(isfinite(x) for x in (*root, *target, upper, lower))
    ):
        raise ValueError("invalid chain")
    d = dist(root, target)
    direction = (0, 1) if d < 1e-8 else ((target[0] - root[0]) / d, (target[1] - root[1]) / d)
    length = max(abs(upper - lower) + 1e-7, min(upper + lower, d))
    x = (length**2 + upper**2 - lower**2) / (2 * length)
    h = bend * sqrt(max(0.0, upper**2 - x * x))
    elbow = (root[0] + x * direction[0] - h * direction[1], root[1] + x * direction[1] + h * direction[0])
    tip = tuple(root[k] + direction[k] * length for k in range(2))
    return elbow, tip, dist(tip, target)


def angle(a, b, out):
    return degrees(atan2((b[0] - a[0]) * out, b[1] - a[1]))


def trunk(rig, pose, point):
    """Mapping around a moving pelvis. Above the yoke the head and neck move as one."""
    scale = rig["unit"] / 100
    ox, oy = rig["root"]
    y = point[1]
    weight = ease((oy - y) / (oy - rig["yoke"]))
    dx, dy = rotate(((point[0] - ox) * (1 - weight * abs(pose["twist"])), y - oy), weight * pose["lean"])
    return (
        ox + dx + scale * (pose["hips"] + weight * pose["sway"]),
        oy + dy + scale * (pose["bend"] - weight * pose["rise"]),
    )


def chain(rig, pose, side, tight=False):
    """Position of the bind joints. Runtime also follows the current Cubism landmarks."""
    arm = rig["arms"][side]
    s, e, w = arm["joints"]
    out = arm["out"]

    def p(key):
        return pose[side + "." + key]

    a, b = trunk(rig, pose, s)
    origin = (a, b - (p("lift") + out * pose["twist"] * 15) * rig["unit"] / 100)
    elbow, wrist = [], []
    for dest, old, new, root, name, scale in (
        (elbow, s, e, origin, "arm", 1),
        (wrist, e, w, elbow, "fore", 1 - p("curl")),
    ):
        turn = p(name)
        if tight:
            arm_delta = -max(0.0, p("arm") - 7) * 0.53
            turn += arm_delta if name == "arm" else max(0.0, min(1.0, (p("fore") - 50) / 65)) * 14
        delta = rotate((new[0] - old[0], new[1] - old[1]), pose["lean"] - out * turn)
        dest.extend(root[k] + delta[k] * scale for k in range(2))
    return origin, elbow, wrist


def ground(rig, pose, side, point):
    """A planted toe is invariant under heel roll. Depth scales about it."""
    out = rig["arms"][side]["out"]
    toe = rig["legs"][side]["toe"]
    unit = rig["unit"] / 100
    step, tip, travel = [pose[side + "." + k] for k in ("step", "tip", "travel")]
    q = 1 - step * 0.006
    return (
        toe[0] + out * travel * unit + (point[0] - toe[0]) * q,
        toe[1] - step * unit + (point[1] - toe[1]) * (q + tip * 0.016),
    )


def contact(rig, pose, spec, t):
    start, stop, ramp = spec["start"], spec["stop"], spec["ramp"]
    weight = ease(min(t - start + ramp, stop + ramp - t) / ramp)
    if not weight:
        return
    side = spec["side"]
    arm = rig["arms"][side]
    out = arm["out"]
    s, e, w = arm["joints"]
    root = chain(rig, pose, side)[0]
    target = trunk(rig, pose, spec["target"])
    elbow, tip, error = reach(
        root, target, dist(s, e), dist(e, w) * (1 - pose[side + ".curl"]), spec["branch"]
    )
    if error > rig["unit"] * 0.001:
        raise ValueError(f"unreachable {side} contact at {t} ms ({error:.2f} px)")
    for name, a, b, c, d in (("arm", s, e, root, elbow), ("fore", e, w, elbow, tip)):
        key = side + "." + name
        delta = angle(c, d, out) - angle(a, b, out) + out * pose["lean"]
        delta += 360 * round((pose[key] - delta) / 360)
        pose[key] = mix(pose[key], delta, weight)


def mirror(pose):
    reflected = {}
    for key, value in pose.items():
        if "." in key:
            key = ("L" if key[0] == "R" else "R") + key[1:]
        reflected[key] = -value if key in ("hips", "sway", "lean", "twist") else value
    return reflected


def validate_keys(rig, clip):
    if clip.get("interpolation", "ease") not in ("ease", "flow"):
        raise ValueError("invalid motion interpolation")
    duration = clip["duration"]
    if (
        not isinstance(clip["id"], str)
        or not fullmatch("[a-z][a-z0-9_]{0,40}", clip["id"])
        or type(duration) is not int
        or not 320 <= duration <= 15000
    ):
        raise ValueError("invalid gesture id or duration")
    if type(clip["accent"]) is not int or not 0 < clip["accent"] < duration or not clip["tracks"]:
        raise ValueError("missing gesture accent or controls")
    if "hold" in clip and (type(clip["hold"]) is not int or not clip["accent"] <= clip["hold"] < duration):
        raise ValueError("invalid hold")
    if not set(clip["hands"]) <= set("RL") or not set(clip["hands"].values()) <= rig["hands"].keys():
        raise ValueError("unknown hand")
    for key, keys in clip["tracks"].items():
        if key not in CHANNELS or not keys:
            raise ValueError("unknown or empty track " + key)
        lo, hi = RANGES[key.split(".")[-1]]
        prev = 0
        for t, value in keys:
            if (
                not prev < t < duration
                or type(value) not in (int, float)
                or not lo <= value <= hi
                or not isfinite(value)
            ):
                raise ValueError(f"{key}: bad key {t}, {value}")
            prev = t
    for side in "RL":
        if (side in clip["hands"]) != (side + ".turn" in clip["tracks"]):
            raise ValueError("hand and turn must be authored together")
    ranges = {"R": [], "L": []}
    for goal in clip.get("contacts", ()):
        if goal.get("side") not in ranges or goal.get("branch") not in (-1, 1):
            raise ValueError("contact requires side and elbow branch")
        if len(goal["target"]) != 2 or not all(isfinite(x) for x in goal["target"]):
            raise ValueError("invalid contact target")
        a, b = goal["start"] - goal["ramp"], goal["stop"] + goal["ramp"]
        intervals = ranges[goal["side"]]
        if any(a < stop and b > start for start, stop in intervals):
            raise ValueError("competing contacts on the same wrist")
        intervals.append((a, b))
        if not (0 < goal["ramp"] <= goal["start"] <= goal["stop"] <= duration - goal["ramp"]):
            raise ValueError("invalid contact interval")


def tangent(keys, i):
    """PCHIP slope at a through-key. Keep stops, holds and both rest frames still."""
    if i == 0 or i == len(keys) - 1:
        return 0.0
    x, a = keys[i - 1]
    y, b = keys[i]
    z, c = keys[i + 1]
    h, k = y - x, z - y
    before, after = (b - a) / h, (c - b) / k
    if before * after <= 0:
        return 0.0
    return 3 * (h + k) / ((h + 2 * k) / before + (2 * h + k) / after)


def evaluate(rig, clip, t):
    duration = clip["duration"]
    pose = dict.fromkeys(CHANNELS, 0.0)
    if t <= 0 or t >= duration:
        return pose
    for key, keys in clip["tracks"].items():
        padded = [(0, 0), *keys, (duration, 0)]
        i = bisect_right(padded, t, key=lambda p: p[0])
        (x, a), (y, b) = padded[i - 1 : i + 1]
        u = (t - x) / (y - x)
        pose[key] = mix(a, b, ease(u))
        if clip.get("interpolation") == "flow":
            slopes = (1 - u) * tangent(padded, i - 1) - u * tangent(padded, i)
            pose[key] += u * (1 - u) * (y - x) * slopes
    for spec in clip.get("contacts", ()):
        contact(rig, pose, spec, t)
    return pose


def compose(rig, clip, *, fps=40, speed=1.0, reflected=False):
    validate_keys(rig, clip)
    if not 10 <= fps <= 120 or not 0.4 <= speed <= 2.5:
        raise ValueError("unsupported sampling rate or speed")
    duration = clip["duration"]
    count = max(2, round(duration * fps / (1000 * speed)))
    tracks = {}
    for n in range(count + 1):
        pose = evaluate(rig, clip, duration * n / count)
        if reflected:
            pose = mirror(pose)
        for key, v in pose.items():
            low, high = RANGES[key.split(".")[-1]]
            if not low <= v <= high or not isfinite(v):
                raise ValueError(f"{clip['id']}: {key} out of range at sample {n}")
            if abs(v) > 1e-6:
                tracks.setdefault(key, [0] * (count + 1))[n] = round(v, 5)
    times = {key: round(clip[key] / speed) for key in ("duration", "accent", "hold") if key in clip}
    hands = {("L" if k == "R" else "R") if reflected else k: v for k, v in clip["hands"].items()}
    if not tracks or not 0 < times["accent"] < times["duration"] or times.get("hold", 0) >= times["duration"]:
        raise ValueError("sampling lost gesture or timing landmark")
    if any(max(tracks.get(s + ".turn", [0])) < 0.5 for s in hands):
        raise ValueError("selected hand is never shown")
    return {**times, "frames": count + 1, "tracks": tracks, "hands": hands}


def sample(compiled, ms):
    position = min(1, max(0, ms / compiled["duration"])) * (compiled["frames"] - 1)
    i = min(int(position), compiled["frames"] - 2)
    result = dict.fromkeys(CHANNELS, 0.0)
    for k, row in compiled["tracks"].items():
        result[k] = mix(row[i], row[i + 1], position - i)
    return result
