"""Confronter deux rapports indépendants. Tolérer les horloges et l'encodage."""

import argparse
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from bilan import FILMS
from lecteur import read, digest
from mesures import rounded


def check_data(a, b):
    keys = (
        "separation",
        "montage",
        "lecture",
        "reglage",
        "geometrie",
        "recette",
        "couverture",
        "cadence",
        "intervalles",
    )
    for k in keys:
        f = k + ".json"
        if read(a / f) != read(b / f):
            raise ValueError("Mesures divergentes dans " + f)
    files = sorted(p.relative_to(a) for p in a.rglob("*.npz"))
    if files != sorted(p.relative_to(b) for p in b.rglob("*.npz")) or not files:
        raise ValueError("Couverture des traces différente")
    fields = 0
    for p in files:
        with np.load(a / p) as x, np.load(b / p) as y:
            if x.files != y.files or any(
                x[k].dtype != y[k].dtype or not np.array_equal(x[k], y[k]) for k in x.files
            ):
                raise ValueError("Séries divergentes dans " + str(p))
            fields += len(x.files)
    return dict(equalJson=list(keys), npz=len(files), arrays=fields)


def contrast(a, b, stem):
    with TemporaryDirectory() as tmp:
        ff = ["ffmpeg", "-v", "error", "-nostdin", "-xerror"]
        records = []
        for folder in (a, b):
            video = folder / (stem + ".mp4")
            meta = read(folder / "donnees" / (stem + ".json"))
            assert meta["sha256"] == digest(video)
            ff.extend(["-threads", "2", "-i", str(video.resolve())])
            records.append(meta)
        assert records[0]["take"] == records[1]["take"]
        # Comparing decoded 8-bit Y'CbCr 4:2:0 samples, on the same timeline.
        graph = (
            "[0:v]split[ref1][ref2];[1:v]split[test1][test2];"
            "[test1][ref1]psnr=stats_file=psnr.txt[p];"
            "[test2][ref2]ssim=stats_file=ssim.txt[s]"
        )
        subprocess.run(
            ff
            + [
                "-filter_complex_threads",
                "1",
                "-filter_complex",
                graph,
                "-map",
                "[p]",
                "-map",
                "[s]",
                "-f",
                "null",
                "-",
            ],
            cwd=tmp,
            check=True,
        )

        def field(name, key):
            rows = (Path(tmp) / (name + ".txt")).read_text().splitlines()
            data = [float(re.search(r"\b" + key + r":([^\s]+)", row)[1]) for row in rows]
            assert len(data) == records[0]["frames"] == records[1]["frames"]
            return np.asarray(data)

        ssim = field("ssim", "All")
        psnr = field("psnr", "psnr_avg")
        return {
            "sha256": [r["sha256"] for r in records],
            "seconds": [r["seconds"] for r in records],
            "frames": len(ssim),
            "meanSSIM": ssim.mean(),
            "minSSIM": ssim.min(),
            "minSSIMframe0": int(ssim.argmin()),
            "minPSNRdB": float(psnr.min()) if np.isfinite(psnr.min()) else None,
            "identicalFrames": int(np.isposinf(psnr).sum()),
        }


def main(a, b, out):
    result = check_data(a / "donnees", b / "donnees")
    result["timingRepeat"] = read(b / "donnees" / "cout.json")
    result["films"] = {}
    for stem in FILMS:
        result["films"][stem] = r = contrast(a, b, stem)
        print(stem, rounded(r), flush=True)
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(rounded(result), f, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["a", "b", "out"]:
        p.add_argument(key, type=Path)
    main(**vars(p.parse_args()))
