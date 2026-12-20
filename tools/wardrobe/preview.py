"""Fast fitting preview using a source MOC, its native masks and the new pattern.
No export and no desktop. This estimates fit, it is not an exported motion test.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from cubism_document import checked
from core_review import CoreModel, Drawable, render, with_bg
from rig import lattice, replacements


def fit(meshes, folder, pattern, index, state, drawable):
    entries = {m.name: m for m in meshes}
    for name in pattern["rig"]["original"] if state else set(replacements(pattern).values()):
        entries[name].opacity = 0.0
    for layer in pattern["layers"]:
        rig = layer["rig"]
        if state not in rig["show"]:
            continue
        donor = entries[rig["donor"]]
        with Image.open(checked(folder, layer)) as img:
            points, triangles, _ = lattice(np.asarray(img.getchannel("A")), rig.get("cell", 16))
        sx, sy, tx, ty = layer["canvas"]
        pos = points * [sx, sy] + [tx, ty]
        if "shear" in rig:
            rate, origin = rig["shear"]
            pos[:, 0] += (origin - layer["rect"][1] - points[:, 1]) * sx * rate
        uv = (points + layer["atlas"]) / pattern["atlas"]["size"]
        uv[:, 1] = 1 - uv[:, 1]
        meshes.append(drawable(layer["id"], pos, uv, triangles, index, 1, 4, (),
                               donor.order + (rig["order"]-500) * .01))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--layers", type=Path, help="omit for a native post-export render")
    parser.add_argument("--state", default=1, type=int)
    parser.add_argument("--param", action="append", default=[])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scale", type=float, default=.23)
    parser.add_argument("--crop", type=int, nargs=4)
    parser.add_argument("--bg")
    opt = parser.parse_args()
    refs = json.loads(opt.model.read_text("utf-8-sig"))["FileReferences"]
    root = opt.model.parent
    m = CoreModel(root / refs["Moc"], opt.core.resolve(strict=True))
    params = {name: float(val) for name, val in (kv.split("=") for kv in opt.param)}
    if not all(np.isfinite(value) for value in params.values()):
        raise ValueError("Non-finite pose value")
    if not 0 < opt.scale <= 2 or opt.out.exists():
        raise ValueError("Use a new render output and a positive scale up to 2")
    meshes, _ = m.drawables(params)
    tex = [root / n for n in refs["Textures"]]
    if opt.layers:
        pattern = json.loads((opt.layers/"layers.json").read_text("utf-8"))
        if not 0 <= opt.state < len(pattern["rig"]["selector"]["states"]):
            raise ValueError("Invalid state")
        fit(meshes, opt.layers, pattern, len(tex), opt.state, Drawable)
        tex.append(checked(opt.layers, pattern["atlas"]))
    crop = np.asarray(opt.crop or (0, 0, int(m.canvas.x), int(m.canvas.y)))
    x0, y0, x1, y1 = crop
    if not (0 <= x0 < x1 <= m.canvas.x and 0 <= y0 < y1 <= m.canvas.y):
        raise ValueError("Invalid crop bounds")
    if np.prod(np.ceil((crop[2:] - crop[:2]) * opt.scale)) > 32_000_000:
        raise ValueError("Use a smaller crop or scale")
    textures = [np.asarray(Image.open(path).convert("RGBA")) for path in tex]
    image, _ = render(meshes, textures, crop, opt.scale)
    with_bg(image, opt.bg).save(opt.out)
    print(json.dumps({"mode": "fit" if opt.layers else "native", "pixels": image.size, "file": opt.out.name}))


if __name__ == "__main__":
    main()
