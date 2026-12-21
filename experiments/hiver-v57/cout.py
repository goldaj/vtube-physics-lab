"""Chronométrage de lecture WebGL à charge locale, à distinguer du film."""

from pathlib import Path
import sys
import json
import os
import numpy as np
from dynamique import prepare, cases, load_base
from gestes import sample
from lecteur import read, viewer, HERE
from mesures import rounded


def stats(times):
    a = np.asarray(times)
    if not np.all(np.isfinite(a)) or np.any(a < 0):
        raise ValueError("Mesures temporelles invalides")
    q = np.quantile(a, [0.5, 0.95, 0.99])
    return {"n": a.size, "p50": q[0], "p95": q[1], "p99": q[2]}


def main(repo, profile, sdk, chromium, bundle, data):
    cfg, base, motion = load_base(repo, profile)
    variants = cases(cfg, base, read(profile.parent / "parametres.json"))
    with viewer(repo, sdk, chromium, bundle, studio=True) as page:
        prepare(page)
        page.evaluate("()=>loadRig('/experiment/A1.model3.json')")
        page.add_script_tag(path=str(HERE / "cout.js"))
        report = page.evaluate(
            "opts=>measureCost(opts)", dict(test=sample(motion, "test"), conditions=variants)
        )
    raw = report.pop("series")
    report.update(
        angleRequested="D3D11" if os.getenv("HIVER_D3D") == "1" else "SwiftShader",
        timing={key: {metric: stats(v) for metric, v in row.items()} for key, row in raw.items()},
    )
    print(rounded(report))
    (data / "cout.json").write_text(
        json.dumps(rounded(report), indent=2, allow_nan=False) + "\n", "utf-8"
    )
    (data / "cout-brut.json").write_text(json.dumps(raw, allow_nan=False) + "\n", "utf-8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
