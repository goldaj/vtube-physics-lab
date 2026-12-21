"""Film comparatif et planche pour lecture par paires. H.264 sans piste audio."""

import argparse
import base64
import json
from pathlib import Path
import shutil
import subprocess
import time

import numpy as np
from dynamique import prepare
from lecteur import read, digest, viewer, HERE


def shot(title, cue, kind, ids, track, at, duration, rate, cy, scale, sampling, lock=False):
    return dict(
        title=title,
        cue=cue,
        kind=kind,
        models=ids,
        track=track,
        at=round(at * 60),
        count=round(duration * 30),
        rate=rate,
        y=cy,
        scale=scale,
        sampling=sampling,
        lock=lock,
    )


ALL = [0, 1, 2, 3]
SCENES = [
    shot("Le gilet d’hiver", "Appuis dirigés", "bust", ALL, "test", 0, 8, 1, 1600, 0.252, 1.35),
    shot(
        "L’ourlet et les poches",
        "Appuis dirigés",
        "hem",
        [0, 1],
        "test",
        0.25,
        7.5,
        1,
        2150,
        0.548,
        1.18,
    ),
    shot(
        "Le ruban et la maille",
        "Ralenti · taille suivie",
        "tie",
        [1, 2],
        "test",
        1.5,
        8.5,
        0.5,
        119,
        1.42,
        1.05,
        True,
    ),
    shot(
        "Les deux brins",
        "Ralenti · taille suivie",
        "tie",
        [2, 3],
        "test",
        1.5,
        8.5,
        0.5,
        119,
        1.42,
        1.05,
        True,
    ),
    shot(
        "Au changement d’appui",
        "Taille suivie",
        "knit",
        ALL,
        "test",
        0.25,
        7,
        1,
        299,
        0.899,
        1.15,
        True,
    ),
    shot(
        "Au repos",
        "Boucle d’origine · taille suivie",
        "knit",
        ALL,
        "idle",
        16.5,
        7,
        1,
        299,
        0.899,
        1.15,
        True,
    ),
    shot("La silhouette", "Appuis dirigés", "full", ALL, "test", 6.5, 6.5, 1, 2450, 0.166, 1.46),
]
PAIRS = [
    shot("", "", "board", ALL, key, 0, duration, 1, 300, 0.68, 1, True)
    for key, duration in [("test", 13), ("idle", 36)]
]


class Encoder:
    def __init__(self, width, height, out):
        self.out = out
        self.frame_size = width * height * 4
        self.index = 0
        self.error = None
        self.command = [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-n",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-video_size",
            f"{width}x{height}",
            "-framerate",
            "30",
            "-i",
            "pipe:0",
            "-an",
            "-filter_threads",
            "1",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "fast",
            "-crf",
            "15",
            "-g",
            "60",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-movflags",
            "+faststart",
            str(out),
        ]
        self.p = None

    def put(self, num, buf):
        if self.p is None or self.error or self.index != num or len(buf) != self.frame_size:
            raise RuntimeError("Ordre ou taille des images non conforme")
        try:
            if self.p.stdin.write(buf) != self.frame_size:
                raise BrokenPipeError("Trame incomplète")
            self.index += 1
        except Exception as exc:
            self.error = exc
            raise

    def __enter__(self):
        if not shutil.which("ffmpeg") or self.out.exists():
            raise ValueError("FFmpeg absent ou résultat déjà présent")
        self.p = subprocess.Popen(self.command, stdin=subprocess.PIPE)
        return self

    def __exit__(self, typ, value, tb):
        try:
            self.p.stdin.close()
        finally:
            code = self.p.wait()
        if self.error:
            raise self.error
        if typ is None and (code or self.index == 0):
            raise ValueError(f"Export interrompu ({code})")


def mount(page, data, board, scenes, w, h):
    prepare(page)
    page.evaluate("()=>loadRig('/experiment/A1.model3.json')")
    page.add_script_tag(path=str(HERE / "film.js"))
    reg = read(data / "geometrie.json")["native"]["markers"]
    for key in ["test", "idle"]:
        with (
            np.load(data / (key + "60.npz")) as tr,
            np.load(data / "geometry" / (key + "60-points.npz")) as xyz,
        ):
            assert np.array_equal(tr["t"], xyz["t"])
            arm = reg["ids"].index("sleeve")
            assert reg["common"][arm]["index"] == reg["baseline"][arm]["index"]
            payload = dict(
                common=tr["common"].tolist(),
                signals=tr["signals"].tolist(),
                center=xyz["parent"][1, :, reg["ids"].index("knot"), :].tolist(),
                arm=xyz["world"][0, :, arm, 0].tolist(),
                armIndex=reg["common"][arm]["index"],
            )
            page.evaluate("([key,data])=>sequence(key,data)", [key, payload])
    return page.evaluate("v=>startStudio(v)", dict(width=w, height=h, chapters=scenes, board=board))


def main(repo, sdk, chromium, bundle, data, out, board=False, proof=False, bench=False):
    w, h, scenes = (2560, 1440, PAIRS) if board else (1920, 1080, SCENES)
    if bench:
        scenes = [dict(s, count=12) for s in scenes]
    if proof:
        out.mkdir(exist_ok=True, parents=True)
    sink = Encoder(w, h, out)
    with viewer(repo, sdk, chromium, bundle, studio=True, sink=sink) as page:
        print(mount(page, data, board, scenes, w, h), flush=True)
        if proof:
            for i, s in enumerate(scenes):
                for f in [int(s["count"] * 0.39)]:
                    payload = page.evaluate("v=>still(v)", dict(chapter=i, local=f))
                    (out / f"cadre{i}.png").write_bytes(base64.b64decode(payload.split(",")[1]))
            return
        start = time.perf_counter()
        stats = []
        with sink:
            for j, scene in enumerate(scenes):
                for i in range(0, scene["count"], 30):
                    num, speed = page.evaluate(
                        "opts=>sendFrames(opts)",
                        dict(chapter=j, first=i, count=min(30, scene["count"] - i)),
                    )
                    stats.append(dict(total=num, msPerFrame=speed))
                    if i % 120 == 0:
                        print(
                            f"Plan {j + 1}, {num} images, {speed:.1f} ms/image avec encodage",
                            flush=True,
                        )
            assert sink.index == sum(s["count"] for s in scenes)
        results = dict(
            take=scenes,
            frames=sink.index,
            seconds=time.perf_counter() - start,
            sha256=digest(out),
            timing=stats,
        )
        out.with_suffix(".json").write_text(
            json.dumps(results, indent=2, ensure_ascii=False) + "\n", "utf-8"
        )
        print(sink.index, round(results["seconds"], 1), results["sha256"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "sdk", "chromium", "bundle", "data", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("--proof", action="store_true")
    p.add_argument("--board", action="store_true")
    p.add_argument("--bench", action="store_true")
    main(**vars(p.parse_args()))
