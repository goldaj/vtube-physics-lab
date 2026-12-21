"""Vérification secondaire de couverture sur la page finale exportée de Cubism."""

from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image
from lecteur import read, digest
from assembler import MOC, PAGE
from mesures import OUTFIT, CoreModel
from core_review import render


def poses(data, model):
    ids = model.param_ids[-3:]
    for key in (-1, 0, 1):
        yield f"neutre{key:+d}", {OUTFIT: 3, **dict(zip(ids, (key, -key, key)))}
    with np.load(data / "test60.npz") as tr:
        assert tr["ids"].tolist() == model.param_ids
        common, signals = tr["common"], tr["signals"]
        for k, name in enumerate(("A1", "A2", "B")):
            # The maximum excursion of each tip need not coincide with that of the knit.
            metric = (
                signals[:, k, 0]
                if k == 0
                else signals[:, k, 1]
                if k == 1
                else signals[:, k, 1] - signals[:, k, 2]
            )
            for i in [metric.argmin(), metric.argmax()]:
                yield (
                    name + "-" + str(i),
                    dict(zip(model.param_ids, np.r_[common[i], signals[i, k]])),
                )


def main(bundle, lib, data):
    r = read(data / "geometrie.json")["native"]
    assert digest(bundle / MOC) == r["moc"][1] and digest(lib) == r["library"]
    model = CoreModel(bundle / MOC, lib)
    marker = r["markers"]["common"][r["markers"]["ids"].index("knot")]
    texture = {4: np.asarray(Image.open(bundle / PAGE).convert("RGBA"))}
    record = {
        "atlas": digest(bundle / PAGE),
        "threshold": 250,
        "roi": [-320, -40, 320, 690],
        "samples": {},
    }
    for key, pose in poses(data, model):
        mesh = [
            d
            for d in model.drawables(pose)[0]
            if d.opacity > 0.5 and d.name.startswith("JAD_R21_HIVER_")
        ]
        assert len(mesh) == 16 and all(d.texture == 4 and not d.masks for d in mesh)
        root = next(d for d in mesh if d.name == marker["mesh"]).positions[marker["index"]]
        crop = np.tile(root.round(), 2) + record["roi"]
        picture, count = render(mesh, texture, crop, 1.0)
        a = np.asarray(picture.getchannel("A"))
        defects = int((a < record["threshold"]).sum())
        record["samples"][key] = {
            "below": defects,
            "min": int(a.min()),
            "pixels": a.size,
            "layers": count,
        }
        print(key, record["samples"][key], flush=True)
    (data / "couverture.json").write_text(json.dumps(record, indent=2) + "\n", "utf-8")
    if any(v["below"] for v in record["samples"].values()):
        raise RuntimeError("Réexaminer les recouvrements sur la page finale")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
