"""Sonde L1 sans texture. Aucune écriture dans le projet de l'avatar."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

MOC = "2719fd399510cb17f2daf4ee0ffc4bd19c635813c28fa986ef559a7296dbdbcc"
SWAY = "ParamJadeSkirtSway"
PARTS = ("JAD_R21_HIVER_MAILLE", "JAD_R21_HIVER_RUBAN")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def motions(root, refs):
    names = sorted({item["File"] for group in refs["Motions"].values() for item in group})
    groups = read(root / refs["Physics"])["PhysicsSettings"]
    hem, = [g for g in groups if g["Id"] == "PhysicsR21SkirtHem"]
    inputs = {x["Source"]["Id"]: x["Weight"] for x in hem["Input"]}
    assert [o["Destination"]["Id"] for o in hem["Output"]] == [SWAY]
    clips = [read(root / name) for name in names]
    channels = [{c["Id"] for c in m["Curves"] if c["Target"] == "Parameter"} for m in clips]
    return dict(files=len(names), seconds=round(sum(m["Meta"]["Duration"] for m in clips), 4),
                weights=inputs, counts={c: sum(c in ids for ids in channels) for c in [*inputs, SWAY]},
                with_input=[n for n, ids in zip(names, channels) if ids.intersection(inputs)])


def probe(model, span, pixels):
    i = model.param_ids.index(SWAY)
    assert (model.param_min[i], model.param_defaults[i], model.param_max[i]) == (-1, 0, 1)
    u = np.linspace(-1, 1, 17)
    frames = []
    for value in u:
        ds, applied = model.drawables({"ParamJadeOutfit": 3, SWAY: value})
        assert applied[SWAY] == value and applied["ParamJadeOutfit"] == 3
        frames.append({d.name: d.positions.astype(float) for d in ds
                       if d.name.startswith("JAD_R21_HIVER_") and d.opacity > 0.99})
    out = {}
    blocks = []
    for part in sorted(frames[0]):
        x = np.stack([frame[part] for frame in frames])
        displacement = x - x[len(u) // 2]
        amplitude = np.linalg.norm(displacement, axis=2).max()
        if part not in PARTS:
            assert amplitude < 0.01, (part, amplitude)
            continue
        blocks.append(displacement.reshape(len(u), -1))
        slope = (x[-1] - x[0]) / 2
        gain = np.linalg.norm(slope, axis=1).max()
        error = np.linalg.norm(displacement - u[:, None, None] * slope, axis=2).max()
        assert gain > 0 and error < 0.01
        out[part] = dict(vertices=x.shape[1], max_gain_px=round(float(gain), 5),
                         max_linear_error_px=round(float(error), 6),
                         span_model_px=round(float(span * gain), 5),
                         span_display_px=round(float(span * gain * pixels / model.canvas.y), 5))
    assert set(out) == set(PARTS)
    s = np.linalg.svd(np.hstack(blocks), compute_uv=False)
    return dict(canvas=[model.canvas.x, model.canvas.y], samples=len(u),
                visible_panels=len(frames[0]), panels=out,
                ratio_s2_s1=round(float(s[1] / s[0]), 8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--core", type=Path, required=True, help="Cubism Core installé et autorisé")
    parser.add_argument("--span", type=float, default=0.0112, help="max - min du signal, relevé Web v57")
    parser.add_argument("--pixels", type=int, default=1240, help="hauteur affichée de la toile entière")
    args = parser.parse_args()
    if not 0 <= args.span <= 2 or args.pixels <= 0:
        parser.error("amplitude ou hauteur hors plage")
    refs = read(args.manifest)["FileReferences"]
    root = args.manifest.parent
    moc = root / refs["Moc"]
    if hashlib.sha256(moc.read_bytes()).hexdigest() != MOC:
        parser.error("MOC différent du v57 mesuré")
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "wardrobe"))
    from core_review import CoreModel
    result = dict(moc_sha256=MOC, span_input=args.span, display_height=args.pixels,
                  motions=motions(root, refs), geometry=probe(CoreModel(moc, args.core), args.span, args.pixels))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
