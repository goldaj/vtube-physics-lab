"""Calibrage déterministe du pilote sur CAL uniquement."""

import itertools
import json
from pathlib import Path
import sys

import numpy as np

from dynamique import load_base, prepare, probe
from lecteur import viewer
from gestes import sample

# Subjective design targets. Relative rebound is measured against the maximum
# excursion of the entire command, time is in seconds.
TARGETS = {
    "Maille": (-0.15, 0.025, 0.48, 0.74),
    "Ruban": (-0.247, 0.23, 0.74, 0.78),
    "Gauche": (-0.201, 0.145, 0.57, 0.78),
    "Droite": (-0.287, 0.310, 0.84, 0.78),
}


def features(t, y):
    norm = max(abs(y))
    first = y[t < 2.1] / norm
    return np.array(
        [
            t[first.argmin()] - 1.2,
            max(0, first.max()),
            max(0, t[np.abs(y / norm) > 0.02][-1] - 5.05),
        ]
    )


def calibrate(page, base, motion):
    grid = [
        (m, d, a, r, 0.25)
        for m, d, (a, r) in itertools.product(
            [0.64, 0.72, 0.78, 0.82, 0.86, 0.89, 0.91, 0.93],
            [0.4, 0.52, 0.67, 0.82, 0.96],
            [(0.65, 7), (1, 8), (1.6, 8), (1.7, 6), (2.3, 5), (2.3, 4)],
        )
    ]
    times = np.array(sample(motion, "cal")["t"])
    track = sample(motion, "cal")
    y = np.vstack([probe(page, base, track, grid[i : i + 30]) for i in range(0, len(grid), 30)])
    feats = np.array([features(times, row) for row in y])
    amp = np.abs(y).max(axis=1)
    summary = {}
    for name, (*target, level) in TARGETS.items():
        scores = np.sum(((feats - np.array(target)) / [0.04, 0.075, 0.22]) ** 2, axis=1)
        scores[feats[:, 2] > 1.95] = np.inf
        index = scores.argmin()
        if not np.isfinite(scores[index]) or amp[index] > 0.98:
            raise ValueError("Grille de réglage non concluante")
        gain = round(level * 0.25 / amp[index], 6)
        best = [*grid[index][:4], gain]
        summary[name] = dict(
            setting=best,
            target=target,
            level=level,
            features=feats[index].tolist(),
            cost=float(scores[index]),
            row=int(index),
        )
    verified = probe(page, base, track, [s["setting"] for s in summary.values()])
    for item, y in zip(summary.values(), verified):
        values = np.asarray(y)
        item["peak"] = float(max(abs(values)))
        item["residual"] = float(max(abs(values[times >= 7.05])))
        assert (
            0.65 < item["peak"] < 0.85
            and item["residual"] < 0.02
            and abs(item["peak"] - item["level"]) < 0.0001
        )
    return dict(count=len(grid), configuration=summary)


def main(repo, profile, sdk, chromium, output):
    _, base, motion = load_base(repo, profile)
    with viewer(repo, sdk, chromium) as page:
        prepare(page)
        report = calibrate(page, base, motion)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print({k: d["setting"] for k, d in report["configuration"].items()})


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
