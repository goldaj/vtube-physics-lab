"""Portable motion package for readers using the same model export."""

import math
from .motion import CHANNELS, compose, ease
from .retarget import attach, retarget, split_panels
from .inspect_rig import coordinates


def compile_motion(profile, motion, sample, *, speed=1.0, reflected=False, fps=40):
    """Pin goals to a deforming donor. Compute anchors for both anatomical sides."""
    result = compose(profile, motion, speed=speed, reflected=reflected, fps=fps)
    by_name = {m["n"]: m for m in sample["geo"]}
    for c in motion.get("contacts", ()):
        if not c.get("mesh"):
            continue
        if c["mesh"] not in by_name or round(c["ramp"] / speed) < 1:
            raise ValueError("missing contact donor or sub-frame ramp")
        donor = by_name[c["mesh"]]
        points = coordinates(donor, sample["info"])
        x, y = c["target"]
        anchors = [attach(donor, points, point) for point in [(x, y), (2 * profile["root"][0] - x, y)]]
        sign = -1 if reflected else 1
        side = ("L" if c["side"] == "R" else "R") if reflected else c["side"]
        result.setdefault("contacts", []).append(
            {
                "mesh": c["mesh"],
                "side": side,
                "branch": c["branch"] * sign,
                "anchors": anchors[::-1] if reflected else anchors,
                **{name: round(c[name] / speed) for name in ("start", "stop", "ramp")},
            }
        )
    return result


def hand_strips(spec, atlas):
    """UV scan lines orthogonal to the drawn wrist, including oblique palm-up art.

    Each row stores longitudinal distance, flex weight, and the two lateral
    (offset, u, v) ends. The same row count lets either reader reuse its buffers.
    """
    left, top, right, bottom = spec["rect"]
    x, y = spec["pivot"]
    sx, sy = spec["scale"]
    edge = spec.get("edge", [0.0, 0.77])
    if len(edge) == 2:
        edge = [*edge, 0.47]
    if len(edge) != 3 or not (-1 <= edge[0] <= 1 and 0.5 <= edge[1] <= 1.25 and 0.35 <= edge[2] <= 1):
        raise ValueError("invalid edge-on palm projection")
    angle = math.radians(spec.get("axis", 0))
    c, s = math.cos(angle), math.sin(angle)
    if abs(angle) >= math.pi / 2 or not (0 < spec["rootWidth"] <= right - left):
        raise ValueError("invalid palm axis or wrist width")
    reach = max((u - x) * s - (top - y) * c for u in (left, right))
    rows = []
    for t in (-0.075, -0.035, 0, 0.035, 0.07, 0.105, 0.14, 0.175, 0.21, 0.245, 0.28, 0.33, 0.45, 0.6, 0.73, 0.85, 0.94, 0.999):
        d = reach * t
        # Intersect an oriented row with the isolated UV cell. Narrow the
        # transparent margins near the hinge to keep triangles well behaved.
        u0, v0 = x + s * d, y - c * d
        limit = spec["rootWidth"] * 0.74 + 0.56 * max(0, d)
        limit += max(0, t - 0.175) * reach * 2.85
        lo, hi = max(-limit, (left - u0) / c), min(limit, (right - u0) / c)
        if abs(s) > 1e-8:
            a, b = sorted(((top - v0) / s, (bottom - v0) / s))
            lo, hi = max(lo, a), min(hi, b)
        elif not top <= v0 <= bottom:
            raise ValueError("insufficient palm padding")
        if not lo < hi:
            raise ValueError("empty wrist section")
        w = ease(t / 0.245)
        row = [d * sy, w]
        for lateral in (lo, hi):
            row.extend([lateral * sx, (u0 + c * lateral) / atlas[0], 1 - (v0 + s * lateral) / atlas[1]])
        rows.append([round(n, 8) for n in row])
    fade = [round(a, 5) for t in (-0.072, 0.04) for a in (x + s * reach * t, y - c * reach * t)]
    return dict(spec, strips=rows, blend=fade, edge=edge)


def build(profile, motions, sample, inventory=None):
    if profile["version"] != 1 or profile["unit"] <= 0 or profile["yoke"] >= profile["root"][1]:
        raise ValueError("invalid calibration")
    zone = profile["envelope"]
    inner, edge = zone["shoulder"]
    start, top, bottom, end = zone["lift"]
    if not (0 <= inner < edge and start < top <= bottom < end and zone["skirt"] > 0 and zone["cuff"] >= 0):
        raise ValueError("invalid clothing envelope")
    if len(set(m["id"] for m in motions)) != len(motions) or not motions:
        raise ValueError("empty catalogue or duplicated gesture")
    if {a["out"] for a in profile["arms"].values()} != {-1, 1}:
        raise ValueError("invalid side convention")
    if set(profile["legs"]) != {"R", "L"}:
        raise ValueError("missing support chain")
    for leg in profile["legs"].values():
        if (
            not profile["root"][1]
            < leg["knee"][1]
            < leg["ankle"][1] - zone["cuff"]
            <= leg["ankle"][1]
            < leg["toe"][1]
        ):
            raise ValueError("invalid knee/ankle/toe")
    for hand in profile["hands"].values():
        left, top, right, bottom = hand["rect"]
        x, y = hand["pivot"]
        width, height = profile["atlas"]
        if not (
            0 <= left < x < right <= width
            and 0 <= top < y < bottom <= height
            and hand["scale"][0] > 0
            and hand["scale"][1] > 0
        ):
            raise ValueError("invalid hand atlas attachment")
    textured = any("rootWidth" in h for h in profile["hands"].values())
    if textured and any("rootWidth" not in h for h in profile["hands"].values()):
        raise ValueError("all hands must use the same deformation layout")
    return {
        **{
            k: profile[k]
            for k in (
                "version",
                "canvas",
                "prefix",
                "unit",
                "root",
                "yoke",
                "legs",
                "groups",
                "atlas",
                "envelope",
            )
        },
        "hands": {
            name: hand_strips(h, profile["atlas"]) if textured else h
            for name, h in profile["hands"].items()
        },
        "meshCount": len(sample["geo"]),
        "channels": list(CHANNELS),
        "export": sample.get("sha256", ""),
        "arms": retarget(profile, sample, inventory),
        "wings": split_panels(profile, sample),
        "clips": {m["id"]: compile_motion(profile, m, sample) for m in motions},
    }
