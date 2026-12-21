"""Exploration après film. Deux pas de physique entre deux poses à 30 Hz."""

from pathlib import Path
import json
from copy import deepcopy
import sys
import numpy as np
from dynamique import load_base, prepare, cases, assemble
from lecteur import read, viewer
from mesures import rounded
from traces import record


def midpoint(t, x):
    """L'intervalle est connu quand la seconde pose arrive, aucune pose future requise."""
    t = np.asarray(t, dtype=float)
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or len(t) != len(x) or len(t) < 2 or not np.all(np.diff(t) > 0):
        raise ValueError("Échantillons manquants ou désordonnés")
    y = np.empty((2 * len(x) - 1, x.shape[1]))
    y[::2] = x
    y[1::2] = (x[1:] + x[:-1]) / 2
    u = np.empty(len(y))
    u[::2] = t
    u[1::2] = (t[1:] + t[:-1]) / 2
    return u, y


def err(ref, y):
    d = np.abs(ref - y)
    return dict(
        rms=np.sqrt(np.mean(d * d, axis=0)).tolist(),
        max=d.max(0).tolist(),
        peak=np.abs(y).max(0).tolist(),
    )


def columns(track):
    a = track["common"][:, track["ids"].tolist().index("ParamJadeSkirtSway")]
    s = track["signals"]
    return np.column_stack((a, s[:, 0, 0], s[:, 1, 1], s[:, 2, 1], s[:, 2, 2]))


def main(repo, profile, sdk, chromium, bundle, data):
    cfg, base, _ = load_base(repo, profile)
    variants = cases(cfg, base, read(profile.parent / "parametres.json"))
    tagged = deepcopy(variants)
    for ph in tagged.values():
        ph["Meta"]["Fps"] = 60
    textile = {
        k: assemble(base, ph["PhysicsSettings"][len(base["PhysicsSettings"]) :], only=True)
        for k, ph in variants.items()
    }
    report = {"series": ["A0", "Maille", "Ruban", "Gauche", "Droite"]}
    with viewer(repo, sdk, chromium, bundle, studio=True) as page:
        prepare(page)
        page.evaluate("()=>loadRig('/experiment/A1.model3.json')")
        for tag in ["test", "idle"]:
            with np.load(data / (tag + "30.npz")) as lo, np.load(data / (tag + "60.npz")) as hi:
                t, x = midpoint(lo["t"], lo["source"])
                assert np.allclose(t, hi["t"], rtol=0, atol=1e-12)
                assert np.array_equal(x[::2], hi["source"][::2])
                track = dict(kind=tag, t=t.tolist(), ids=lo["inputs"].tolist(), x=x.tolist())
                record(page, variants, track, data, tag + "2x")
                # Expose only the additional groups. Existing outputs will be taken
                # from the single-rate path in a future integration test.
                record(page, textile, track, data, tag + "-isolated")
                normal = dict(
                    kind=tag, t=lo["t"].tolist(), ids=lo["inputs"].tolist(), x=lo["source"].tolist()
                )
                record(page, tagged, normal, data, tag + "-fps")
                with np.load(data / (tag + "2x.npz")) as alt:
                    ref = columns(hi)[::2]
                    result = dict(
                        ref=np.max(abs(ref), axis=0).tolist(),
                        n=len(ref),
                        single=err(ref, columns(lo)),
                        double=err(ref, columns(alt)[::2]),
                    )
                    with (
                        np.load(data / (tag + "-isolated.npz")) as iso,
                        np.load(data / (tag + "-fps.npz")) as fps,
                    ):
                        result["tagEffectMax"] = float(np.abs(columns(fps) - columns(lo)).max())
                        result["isolatedTextileError"] = float(
                            np.abs(alt["signals"] - iso["signals"]).max()
                        )
                        assert result["isolatedTextileError"] < 1e-5
                    report[tag] = result
                    print(tag, rounded(result), flush=True)
    (data / "cadence.json").write_text(
        json.dumps(rounded(report), indent=2, allow_nan=False) + "\n", "utf-8"
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
