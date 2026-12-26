"""Geometric QA for authoring data and for sampled output from a real reader."""

import math
from .motion import chain, ground, sample
from .retarget import area


def diagnose(rig, clips, step=16):
    if not isinstance(step, int) or step < 1:
        raise ValueError("positive step required")
    report = {}
    for name, clip in clips.items():
        prev, vmax, drift, jump, folds = None, 0.0, 0.0, 0.0, 0
        count = previous_time = 0
        for ms in [*range(0, clip["duration"], step), clip["duration"]]:
            pose = sample(clip, ms)
            if not all(map(math.isfinite, pose.values())):
                raise ValueError("nonfinite joint")
            if ms in (0, clip["duration"]) and any(pose.values()):
                raise ValueError(f"{name}: discontinuous rest")
            count += 1
            tips = {}
            contacts = []
            for side in "RL":
                origin, e, w = chain(rig, pose, side)
                s0, e0, w0 = rig["arms"][side]["joints"]
                drift = max(
                    drift,
                    abs(math.dist(origin, e) - math.dist(s0, e0)),
                    abs(math.dist(e, w) - math.dist(e0, w0) * (1 - pose[side + ".curl"])),
                )
                if math.dist(e, w) < 0.3 * math.dist(e0, w0):
                    folds += 1
                tips[side] = w
                toe = rig["legs"][side]["toe"]
                contacts.append(math.dist(toe, ground(rig, pose, side, toe)))
                if prev:
                    speed = math.dist(prev[side], w) / (ms - previous_time)
                    vmax = max(vmax, speed)
            jump = max(jump, min(contacts))
            prev, previous_time = tips, ms
        report[name] = dict(
            samples=count,
            lengthError=round(drift, 6),
            peakWristPxPerMs=round(vmax, 3),
            supportDrift=round(jump, 4),
            collapsed=folds,
        )
        if max(drift, jump) > 0.001 * rig["unit"] or folds:
            raise ValueError(f"{name}: invalid chain or unplanted support {report[name]}")
    return report


def mesh_quality(rest, posed, triangles, *, floor=0.005):
    """Measure signed inversion and strain against corresponding triangles, never bbox overlap."""
    if not triangles or len(rest) != len(posed) or len(triangles) % 3:
        raise ValueError("topology changed")
    if not all(math.isfinite(coord) for p in (*rest, *posed) for coord in p):
        raise ValueError("non-finite vertex")
    result = dict(flipped=0, flat=0, count=0, maxStretch=1.0, minStretch=1.0)
    for start in range(0, len(triangles), 3):
        ii = triangles[start : start + 3]
        if min(ii) < 0 or max(ii) >= len(rest):
            raise ValueError("bad vertex index")
        base = area(*(rest[i] for i in ii))
        if abs(base) < floor:
            continue
        ratio = area(*(posed[i] for i in ii)) / base
        result["count"] += 1
        result["flipped"] += ratio < 0
        result["flat"] += abs(ratio) < 0.01
        for a, b in zip(ii, ii[1:] + ii[:1]):
            length = math.dist(rest[a], rest[b])
            if length > 0.01:
                stretch = math.dist(posed[a], posed[b]) / length
                result["maxStretch"] = max(result["maxStretch"], stretch)
                result["minStretch"] = min(result["minStretch"], stretch)
    return result


def inspect_frames(frames, max_gap=2.0, max_stretch=2.2):
    """A stream of real sampled frames. Report only problems with a replay key."""
    errors, count = [], 0
    for frame in frames:
        count += 1
        key = frame["key"]
        if not key or not any(frame.get(n) for n in ("anchors", "order", "meshes")):
            raise ValueError("missing replay key or measurement")
        for seam in frame.get("anchors", []):
            gap = math.dist(seam["left"], seam["right"])
            tolerance = seam.get("tolerance", max_gap)
            if not math.isfinite(gap) or not math.isfinite(tolerance) or tolerance < 0:
                raise ValueError("invalid seam sample")
            if gap > tolerance:
                errors.append([key, seam["name"], "gap", round(gap, 4)])
        order = frame.get("order")
        if order is not None and sorted(order) != list(range(len(order))):
            errors.append([key, "order", "not a permutation"])
        for back, front in frame.get("overlaps", []):
            if not order or not (0 <= back < len(order) and 0 <= front < len(order)):
                raise ValueError("unknown overlap")
            if order[back] >= order[front]:
                errors.append([key, "occlusion", back, front])
        for item in frame.get("meshes", []):
            q = mesh_quality(item["rest"], item["posed"], item["triangles"])
            if not q["count"] or q["flipped"] or q["flat"] or q["maxStretch"] > max_stretch:
                errors.append([key, item["name"], "geometry", q])
    if not count:
        raise ValueError("no render samples")
    return {"count": count, "errors": errors}


def group_looks(looks, signature):
    """Project *after* outfit and ordering rules. Never assume a garment category suffices."""
    groups = {}
    for look in looks:
        key = signature(look)
        group = groups.setdefault(key, {"look": look, "count": 0})
        group["count"] += 1
    return list(groups.values())
