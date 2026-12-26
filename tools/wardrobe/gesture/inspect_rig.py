"""Read the owner model without starting an editor or exposing texture data."""

import hashlib
import json
from pathlib import Path


def source_tree(doc):
    from cubism_document import direct, field, ident, member_id, ref

    deformers = {ref(t, "guid"): t for t in doc.shared if "DeformerSource" in t.tag}
    parameters = {ref(t, "guid"): key for key, t in doc.params.items()}

    def bindings(obj):
        try:
            grid = field(obj, "keyformGridSource")
            node = doc.ids.get(grid.get("xs.ref"), grid)
            return [
                parameters.get(ref(doc.ids[q.get("xs.ref")], "parameterGuid"), "?")
                for q in field(node, "keyformBindings")
            ]
        except (StopIteration, KeyError):
            return []

    result = {}
    for name, mesh in doc.meshes.items():
        parent = mesh
        path, seen = [], set()
        while True:
            key = field(parent, "targetDeformerGuid").get("xs.ref")
            parent = deformers.get(key)
            if parent is None:
                break
            if key in seen:
                raise ValueError(f"{name}: deformer cycle")
            seen.add(key)
            try:
                label = member_id(parent)
            except (StopIteration, KeyError):
                label = ident(parent)
            path.append({"id": label, "controls": bindings(parent)})
        opacity = [float(field(form, "opacity").text) for form in direct(mesh, "keyforms")]
        result[name] = {
            "controls": bindings(mesh),
            "parents": path,
            "opacity": [min(opacity), max(opacity)],
            "hidden": max(opacity) == 0,
        }
    return {"drawables": result, "parameters": sorted(doc.params)}


def inspect(source, sample=None, cache=None):
    """Cache only the source description. Compare the supplied runtime on every run."""
    from cubism_document import Document

    source = Path(source)
    with source.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    cached = Path(cache) / f"chains-v1-{digest}.json" if cache else None
    if cached and cached.exists():
        tree = json.loads(cached.read_text("utf-8"))
    else:
        tree = source_tree(Document(source, "inspect"))
        if cached:
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_text(json.dumps(tree), encoding="utf-8")
    tree["sourceSha256"] = digest
    if sample:
        prefix = sample.get("prefix", "")
        runtime = {prefix + item["n"]: item for item in sample["geo"]}
        if len(runtime) != len(sample["geo"]):
            raise ValueError("duplicate runtime drawable")
        tree["differences"] = {
            "missingMeshes": sorted(tree["drawables"].keys() - runtime.keys()),
            "extraMeshes": sorted(runtime.keys() - tree["drawables"].keys()),
            "missingParameters": sorted(set(tree["parameters"]) - set(sample["p"])),
            "extraParameters": sorted(set(sample["p"]) - set(tree["parameters"])),
            "unexpectedVisible": sorted(
                k
                for k in tree["drawables"].keys() & runtime.keys()
                if tree["drawables"][k]["hidden"] and runtime[k]["o"] > 0.001
            ),
        }
        middle = sample["info"]["CanvasOriginX"]
        for name, mesh in runtime.items():
            if name in tree["drawables"]:
                points = coordinates(mesh, sample["info"])
                xs, ys = zip(*points)
                tree["drawables"][name].update(
                    bounds=[round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))],
                    texture=mesh["tex"],
                    order=mesh["z"],
                    vertices=len(xs),
                    screenSide="left" if max(xs) < middle else "right" if min(xs) > middle else "center",
                )
    return tree


def coordinates(mesh, canvas):
    units, ox, oy = [canvas[key] for key in ("PixelsPerUnit", "CanvasOriginX", "CanvasOriginY")]
    return [(x * units + ox, oy - y * units) for x, y in zip(mesh["v"][::2], mesh["v"][1::2])]
