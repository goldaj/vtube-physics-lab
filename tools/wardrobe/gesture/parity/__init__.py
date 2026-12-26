"""Cross-reader conformance checked against live topology, not a few named bones."""

import os
from pathlib import Path
import tempfile
import subprocess
from ..production import packed

HERE = Path(__file__).parent
JAVA = HERE.parent / "java"


def scenarios(data):
    """Cover both directions, both framings, changing clothes, holds and interrupted starts."""
    clips = data["clips"]
    layers = sorted({item["src"] for a in data["arms"] for item in a["panels"] if item["src"] != a["skin"]})
    sleeves = {
        item["src"] for a in data["arms"] for item in a["panels"] if item.get("elbowOffset") is not None
    }
    now = 0
    for name, c in clips.items():
        for side in ["right", "left"]:
            for tight in [False, True]:
                yield dict(at=now, action="reset")
                yield dict(
                    at=now,
                    action="start",
                    side=side,
                    id=name,
                    tight=tight,
                    alpha={name: 0 for name in layers},
                    hold=bool(c.get("hold")),
                )
                length = c["duration"]
                use = sorted(
                    {
                        17,
                        c["accent"] // 2,
                        c["accent"],
                        c["accent"] + 55,
                        c.get("hold", length // 2),
                        length - 25,
                        length + 55,
                        length + 660,
                        2 * length + 1500,
                    }
                )
                for t in use:
                    alpha = {item: int(t >= c["accent"] or item not in sleeves) for item in layers}
                    yield dict(at=now + t, voice=t <= length, tight=tight, alpha=alpha)
                now += use[-1] + 1000
    for repeat in range(2):
        for name, clip in clips.items():
            yield dict(at=now, action="start", id=name, side="left" if repeat else "right")
            for t in [10, 85, 200, clip["accent"]]:
                yield dict(at=now + t, tight=t < 180)
            now += max(clip["accent"], 200) + 80
    yield dict(at=now, action="stop")
    for t in [1, 97, 198, 357, 382, 900, 1440]:
        yield dict(at=now + t)


def compare(data, sample, json_jar, *, work=None):
    """Run isolated processes. Only a summary survives after comparison."""
    with tempfile.TemporaryDirectory(dir=work, prefix="motion-compare-") as tmp:
        path = Path(tmp)
        spec, oracle = path / "case.json", path / "expected.bin"
        spec.write_bytes(packed(dict(data=data, sample=sample, events=list(scenarios(data)))))
        subprocess.run(["node", HERE / "oracle.cjs", spec, oracle], check=True)
        subprocess.run(
            [
                "javac",
                "-encoding",
                "UTF-8",
                "-cp",
                json_jar,
                "-d",
                path,
                JAVA / "MotionPlayer.java",
                JAVA / "MotionRig.java",
                HERE / "Compare.java",
            ],
            check=True,
        )
        subprocess.run(
            [
                "java",
                "-Xmx192m",
                "-cp",
                str(path) + os.pathsep + str(json_jar),
                "org.vtubephysicslab.gesture.Compare",
                spec,
                oracle,
            ],
            check=True,
        )
