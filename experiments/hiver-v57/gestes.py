"""Entrées aux temps physiques, sans tirage aléatoire ni écoute du poste."""

import math

import numpy as np


def cosine(t, points):
    for (a, x), (b, y) in zip(points, points[1:]):
        if t <= b:
            return x + (y - x) * (0.5 - 0.5 * math.cos(math.pi * max(0, t - a) / (b - a)))
    return points[-1][1]


def bezier(curve, t):
    """Cubism Motion3, cubic restricted to one third between the control times."""
    data = curve["Segments"]
    a, x = data[:2]
    for i in range(2, len(data), 7):
        typ, b, y, c, z, d, w = data[i : i + 7]
        if typ != 1 or abs(b - (2 * a + d) / 3) > 0.00001 or abs(c - (a + 2 * d) / 3) > 0.00001:
            raise ValueError("Le témoin ne contient plus seulement des cubiques restreintes")
        if t <= d:
            u = max(0, (t - a) / (d - a))
            return (1 - u) ** 3 * x + 3 * u * (1 - u) ** 2 * y + 3 * u * u * (1 - u) * z + u**3 * w
        a, x = d, w
    return x


# The calibration has two isolated steps then a reversal. Leave >2 s
# after the last movement to measure the return to equilibrium.
CAL = [
    (0, 0),
    (0.65, 0),
    (1.2, 0.73),
    (2.2, 0.73),
    (2.95, -0.75),
    (3.8, -0.75),
    (4.38, 0.68),
    (4.62, 0.68),
    (5.05, 0),
    (8, 0),
]
TEST = [
    (0, 0),
    (0.35, 0),
    (1.3, -0.48),
    (1.55, -0.48),
    (2.25, 0.67),
    (2.64, 0.67),
    (3.31, -0.62),
    (3.51, -0.62),
    (4.04, 0.45),
    (4.86, 0.45),
    (5.64, -0.25),
    (6.14, 0),
    (7.22, 0),
    (8.05, 0.78),
    (8.2, 0.78),
    (8.89, -0.53),
    (9.3, -0.53),
    (9.83, 0.3),
    (10.45, 0),
    (13, 0),
]
LENGTH = {"cal": 8, "test": 13, "idle": 36}


def pose(kind, t, curves):
    if kind == "cal":
        w = cosine(t, CAL)
        return dict(ParamJadeWeightShift=w, ParamBodyAngleZ=4 * w, ParamBodyAngleX=5 * w)
    raw = {c["Id"]: bezier(c, t) for c in curves}
    if kind == "idle":
        return raw
    if kind != "test":
        raise KeyError(kind)
    # A prescribed weight shift with a small delayed tilt, gaze, blink, and
    # breathing. The final stop is a hold for all three physical inputs.
    w = cosine(t, TEST)
    u = cosine(t - 0.092, TEST)
    head = cosine(t + 0.12, TEST)
    drift = math.sin(1.7 * t) * min(1, t, max(0, 10.45 - t))
    blink = max(math.exp(-(((t - at) / 0.071) ** 2)) for at in (1.67, 4.52, 7.14, 10.11, 12.58))
    raw.update(
        ParamJadeWeightShift=w,
        ParamBodyAngleZ=4.2 * u + 0.6 * drift,
        ParamBodyAngleX=4.9 * w - 1.6 * drift,
        ParamBodyAngleY=1.5 * abs(u),
        ParamAngleX=11.6 * head,
        ParamAngleZ=-5.4 * u,
        ParamAngleY=-3.6 * abs(head),
        ParamEyeBallX=0.32 * cosine(t + 0.26, TEST),
        ParamEyeBallY=0.045 * drift,
        ParamEyeLOpen=1 - blink,
        ParamEyeROpen=1 - blink,
        ParamMouthForm=0.25 + 0.18 * head,
        ParamJadeLegRelaxL=max(0, w) * 0.32,
        ParamJadeLegRelaxR=max(0, -w) * 0.32,
    )
    return raw


def sample(motion, kind, fps=60, times=None):
    if times is None:
        times = np.arange(round(LENGTH[kind] * fps) + 1) / fps
    curves = motion["Curves"]
    assert motion["Meta"]["AreBeziersRestricted"] and all(
        c["Target"] == "Parameter" for c in curves
    )
    frames = [pose(kind, t, curves) for t in times]
    return dict(
        kind=kind,
        t=list(map(float, times)),
        ids=list(frames[0]),
        x=[list(map(float, f.values())) for f in frames],
    )
