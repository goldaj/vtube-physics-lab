"""Portable motion package for readers using the same model export."""

from .motion import CHANNELS, compose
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
                "hands",
                "atlas",
                "envelope",
            )
        },
        "meshCount": len(sample["geo"]),
        "channels": list(CHANNELS),
        "export": sample.get("sha256", ""),
        "arms": retarget(profile, sample, inventory),
        "wings": split_panels(profile, sample),
        "clips": {m["id"]: compile_motion(profile, m, sample) for m in motions},
    }
