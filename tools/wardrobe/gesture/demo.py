"""An original, untextured joint calibration fixture for offline onboarding and tests."""

from .production import packed, produce, write
from .views import studio


def example():
    canvas = dict(CanvasWidth=200, CanvasHeight=240, CanvasOriginX=100, CanvasOriginY=120, PixelsPerUnit=200)
    sample = dict(info=canvas, geo=[], prefix="EX_", sha256="synthetic")

    def strip(name, x, half_width, ys, opacity=1):
        uv, positions, indices = [], [], []
        for i, y in enumerate(ys):
            for k in (-1, 1):
                u = x + k * half_width
                positions.extend(((u - 100) / 200, (120 - y) / 200))
                uv.extend((u / 200, 1 - y / 240))
            if i:
                a = 2 * i - 2
                indices.extend([a, a + 1, a + 2, a + 1, a + 3, a + 2])
        sample["geo"].append(
            dict(n=name, v=positions, uv=uv, tri=indices, tex=0, z=len(sample["geo"]), o=opacity)
        )
        return name

    profile = dict(
        prefix="EX_",
        version=1,
        canvas=list(canvas.values()),
        root=[100, 110],
        yoke=40,
        unit=65,
        envelope=dict(shoulder=[12, 30], lift=[25, 39, 55, 74], skirt=45, cuff=8),
        arms={},
        legs={},
        groups={},
        hands={"open": dict(rect=[0, 0, 20, 20], pivot=[10, 18], scale=[0.7, 0.85])},
        atlas=[20, 20],
    )
    strip("torso", 100, 35, [29, 46, 57, 91, 116])
    profile["groups"]["short"] = ["torso"]
    profile["wings"] = [
        dict(id="torso", lap=4, R={"seam": [[76, 29], [80, 57]]}, L={"seam": [[124, 29], [120, 57]]})
    ]
    for side, sign in [("R", -1), ("L", 1)]:
        x = 100 + sign * 28
        for slot in ("palm", "fore", "rest", "lower"):
            strip(slot + side, x, 2, [35, 40], 0)
        skin = strip("arm" + side, x, 6, [29, 53, 65, 75, 88, 98, 105, 121])
        sleeve = strip("sleeve" + side, x, 8, [30, 47, 70, 89, 100], 0)
        profile["arms"][side] = dict(
            out=sign,
            joints=[[x, 40], [x, 75], [x, 105]],
            skin=skin,
            palm="palm" + side,
            layers=[
                dict(
                    id=skin,
                    role="skin",
                    lower="fore" + side,
                    relaxed="rest" + side,
                    elbowRadius=6,
                    wristRadius=4,
                    underCuff=93,
                    rank=10,
                ),
                dict(id=sleeve, role="sleeve", lower="lower" + side, elbowRadius=8, rank=30),
            ],
        )
        leg = 100 + sign * 11
        profile["legs"][side] = dict(knee=[leg, 165], ankle=[leg, 205], toe=[leg, 222])
        profile["groups"]["leg" + side] = [strip("leg" + side, leg, 9, [105, 141, 165, 184, 209])]
        profile["groups"]["foot" + side] = [strip("foot" + side, leg, 9, [204, 215, 222])]
    clips = [
        dict(
            id="lift",
            duration=1600,
            accent=600,
            hold=800,
            hands={"R": "open"},
            tracks={
                "R.arm": [[570, 40]],
                "R.fore": [[590, 167], [800, 140]],
                "R.turn": [[300, 1], [1160, 1]],
                "hips": [[400, -4]],
                "L.tip": [[620, 6]],
            },
        ),
        dict(
            id="contact",
            duration=1700,
            accent=610,
            hands={},
            tracks={"lean": [[450, 3]], "R.fore": [[300, -36]]},
            contacts=[
                dict(side="R", branch=1, start=530, stop=1030, ramp=350, mesh="torso", target=[92, 83])
            ],
        ),
    ]
    return profile, sample, clips


def export(out, jar=None, *, articulated=False):
    profile, sample, clips = example()
    if articulated:
        for arm in profile["arms"].values():
            arm["articulate"] = True
            for layer in arm["layers"]:
                if layer["role"] == "sleeve":
                    layer["drape"] = 0.8
        lift = clips[0]
        lift["interpolation"] = "flow"
        lift["tracks"].update({
            "R.lift": [[120, -1], [385, 3], [795, 1], [1250, -0.5]],
            "R.arm": [[120, -1], [350, 16], [570, 40], [810, 33], [1220, 7]],
            "R.fore": [[155, -2], [340, 70], [590, 167], [800, 140], [1180, 62]],
            "R.curl": [[150, 0], [350, 0.43], [600, 0.11], [900, 0.1], [1200, 0.44]],
            "R.turn": [[225, 0], [457, 1], [1080, 1], [1330, 0]],
        })
    data, summary = produce(profile, clips, sample, None)
    if jar:
        from .parity import compare

        compare(data, sample, jar)
    for name, value in [
        ("profile", profile),
        ("rest", sample),
        ("bundle", data),
        *((c["id"], c) for c in clips),
    ]:
        write(out / (name + ".json"), packed(value))
    studio(profile, clips, data, sample, out / "studio.html")
    return summary
