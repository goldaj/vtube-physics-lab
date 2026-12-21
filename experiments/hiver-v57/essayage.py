"""Essayage des réserves avant export. Le test après export reste nécessaire."""

from pathlib import Path
import sys
import json
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "wardrobe"))
from rig import lattice, registered_points, sway_offsets
from core_review import Drawable, with_bg, render
from formes import knit, tie


def test(work, profile):
    base = work / "layers"
    sheet = profile["sheet"]
    pivots = {t["id"]: t["pivot"] for t in profile["ties"]}
    spec = json.loads((base / "layers.json").read_text("utf-8"))
    tex = {0: np.asarray(Image.open(base / "atlas.png").convert("RGBA"))}
    parts = []
    for layer in spec["layers"]:
        if layer["sheet"] != sheet:
            continue
        rig = layer["rig"]
        alpha = np.asarray(Image.open(base / layer["file"]).getchannel("A"))
        pts, tri, _ = lattice(alpha, rig.get("cell", 16))
        xy = registered_points(layer, pts)
        uv = (pts + layer["atlas"]) / spec["atlas"]["size"]
        uv[:, 1] = 1 - uv[:, 1]
        shapes = {0: xy, 1: xy, -1: xy}
        if layer["id"] == profile["knit"]:
            zones = rig["sway"]["zones"]
            q, info = knit(xy, tri, sway_offsets(xy, zones), zones[0]["y"][0])
            shapes.update({1: xy + q, -1: xy - q})
            print(json.dumps(info))
        if layer["id"] in pivots:
            for k in (-1, 1):
                shapes[k] = tie(xy, pivots[layer["id"]], k)
        parts.append((layer["id"], shapes, uv, tri, rig["order"]))
    results = {}
    for k in [0, -1, 1]:
        draws = [
            Drawable(name, shapes[k], uv, tri, 0, 1.0, 4, (), z)
            for name, shapes, uv, tri, z in parts
        ]
        bounds = np.array([1260, 1080 if k == 0 else 1810, 2580, 2760])
        im, _ = render(draws, tex, bounds, 0.7)
        alpha = np.asarray(im.getchannel("A"))
        zone = alpha[round((1900 - bounds[1]) * 0.7) : round((2680 - bounds[1]) * 0.7), 170:-170]
        results[str(k)] = int((zone < 250).sum())
        with_bg(im, "#98657E").save(work / f"fit{k}.png")
    print("Pixels centraux sous alpha 250", results)


if __name__ == "__main__":
    test(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text("utf-8")))
