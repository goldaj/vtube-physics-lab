"""Small, reproducible tests of layer contracts, registration and native visibility."""
from __future__ import annotations

import hashlib
import itertools
import json
from bisect import bisect_right
from pathlib import Path

import numpy as np
from PIL import Image

from core_review import CoreModel
from cubism_document import checked
from rig import lattice, replacements


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def state_at(events, instant, default=0):
    """Last event wins, including ties. Replay and seek never blend values."""
    times = [e[0] for e in events]
    if times != sorted(times):
        raise ValueError("Unsorted events")
    where = bisect_right(times, instant)
    return events[where-1][1] if where else default


def expected_pieces(pattern):
    spec = pattern["rig"]
    retired = set(replacements(pattern).values())
    plan = {key: [] if key in retired else [0] for key in spec["original"]}
    n = len(spec["selector"]["states"])
    for layer in pattern["layers"]:
        key, shows = layer["id"], layer["rig"]["show"]
        require(key not in plan and shows and all(type(i) is int and 0 <= i < n for i in shows),
                f"Invalid or duplicate layer {key}")
        plan[key] = shows
    require(all(any(i in states for states in plan.values()) for i in range(n)), "Empty clothing state")
    return plan


def visibility_errors(plan, opacity, state):
    return [k for k, states in plan.items() if k not in opacity or
            not np.isclose(opacity[k], float(state in states), atol=1e-5, rtol=0)]


def attachment_errors(points, expected, tolerance=.05):
    if points.shape != expected.shape or not np.isfinite(points).all():
        return ["invalid"]
    return np.flatnonzero(np.max(np.abs(points-expected), axis=1) > tolerance).tolist()


def area_ratio(positions, neutral, triangles):
    """Signed area relative to rest, preserving winding and checking for collapsed faces."""
    def area(xy):
        a, b, c = xy[triangles].transpose(1, 0, 2)
        p, q = b-a, c-a
        return p[:, 0]*q[:, 1] - p[:, 1]*q[:, 0]
    original = area(neutral)
    require(len(original) and np.all(abs(original) > 1e-8), "Collapsed face at rest")
    return area(positions)/original


def seam_area(first, second):
    (ax, ay), a = first
    (bx, by), b = second
    x, y = max(ax, bx), max(ay, by)
    w, h = min(ax+a.shape[1], bx+b.shape[1])-x, min(ay+a.shape[0], by+b.shape[0])-y
    if w <= 0 or h <= 0:
        return 0
    return int(np.count_nonzero((a[y-ay:y-ay+h, x-ax:x-ax+w] > 170) &
                                (b[y-by:y-by+h, x-bx:x-bx+w] > 170)))


def material_check(folder):
    """Validate packed alpha, editable layers and named registration overlaps."""
    from psd_tools import PSDImage

    pattern = read(folder/"layers.json")
    plan = expected_pieces(pattern)
    docs = pattern["documents"]
    texture = np.asarray(Image.open(checked(folder, pattern["atlas"])).getchannel("A"))
    require(texture.shape == (pattern["atlas"]["size"],)*2, "Atlas size")
    owners = np.zeros_like(texture, dtype=bool)
    masks = {}
    for entry in docs:
        psd = PSDImage.open(checked(folder, entry))
        actual = [(layer.name, layer.left, layer.top, layer.width, layer.height) for layer in psd]
        expected = [(p["id"], *p["rect"]) for p in pattern["layers"] if p["sheet"] == entry["id"]]
        require(psd.size == tuple(entry["size"]) and actual == expected, "Missing or moved PSD layer "+entry["id"])
    for p in pattern["layers"]:
        name = p["id"]
        x, y, w, h = p["rect"]
        u, v = p["atlas"]
        sx, sy, tx, ty = p["canvas"]
        require(min(u, v, texture.shape[1]-u-w, texture.shape[0]-v-h) >= 4, "Missing edge margin "+name)
        with Image.open(checked(folder, p)) as image:
            mask = np.array(image.getchannel("A"))
        require(mask.shape == (h, w) and mask.max() > 0, "Empty panel "+name)
        protected = owners[v-4:v+h+4, u-4:u+w+4]
        require(not protected.any(), "Atlas overlap "+name)
        protected[:] = True
        require(np.array_equal(mask, texture[v:v+h, u:u+w]), "Atlas mismatch "+name)
        require(not any((mask[0].any(), mask[-1].any(), mask[:, 0].any(), mask[:, -1].any())),
                "Cropped opaque edge "+name)
        # Work in reference canvas pixels so differently scaled panels are comparable.
        projected = Image.fromarray(mask).resize((max(1, round(w*sx)), max(1, round(h*sy))),
                                                resample=Image.Resampling.NEAREST)
        masks[name] = ((round(tx), round(ty)), np.asarray(projected))
    require(not texture[~owners].any(), "Stray alpha outside packed panels")
    seams = {}
    for a, b, state in pattern["rig"].get("seams", []):
        require(state in plan[a] and state in plan[b], "Seam refers to hidden mesh")
        area = seam_area(masks[a], masks[b])
        require(area > 0, f"Open seam {a}/{b}")
        seams[a+"/"+b] = area
    return {"documents": len(docs), "panels": len(masks), "seams": len(seams),
            "minOverlapPx": min(seams.values(), default=0), "atlasHash": pattern["atlas"]["sha256"]}


def measure_export(folder: Path, manifest: Path, original: Path, core: Path, poses=None):
    """Load both models with an installed Cubism Core. Test only fixed states and changes."""
    spec = read(folder/"layers.json")
    rig = spec["rig"]
    plan = expected_pieces(spec)
    selector = rig["selector"]["id"]
    slots = replacements(spec)
    retired = set(slots.values())
    states = rig["selector"]["states"]
    refs = read(manifest)["FileReferences"]
    ref = read(original)["FileReferences"]
    old = CoreModel(original.parent/ref["Moc"], core)
    moc = manifest.parent/refs["Moc"]
    m = CoreModel(moc, core)
    require(set(old.param_ids) <= set(m.param_ids), "Dropped parameter")
    for i, key in enumerate(old.param_ids):
        j = m.param_ids.index(key)
        require(all(getattr(old, field)[i] == getattr(m, field)[j]
                    for field in ("param_min", "param_max", "param_defaults")), "Changed parameter "+key)
    require(selector in m.param_ids, "Selector missing")
    index = m.param_ids.index(selector)
    require((m.param_min[index], m.param_defaults[index], m.param_max[index]) == (0, 0, len(states)-1),
            "Unexpected selector range")
    require(set(m.names) == set(old.names) | set(plan), "Runtime mesh inventory")
    require(len(refs["Textures"]) == len(ref["Textures"])+1, "Missing atlas")
    page = len(ref["Textures"])
    for texture in refs["Textures"]:
        require((manifest.parent/texture).is_file(), "Missing texture "+texture)
    atlas = np.asarray(Image.open(manifest.parent/refs["Textures"][page]).getchannel("A"))
    require(atlas.shape == (spec["atlas"]["size"],)*2, "Wrong export scale")
    meshes = {d.name: d for d in m.drawables({})[0]}
    max_uv = max_pt = 0.0
    errors = []
    for layer in spec["layers"]:
        name = layer["id"]
        d = meshes[name]
        require(d.texture == page, "Atlas mismatch "+name)
        px, py = layer["atlas"]
        with Image.open(checked(folder, layer)) as img:
            alpha = np.asarray(img.getchannel("A"))
        h, w = alpha.shape
        actual = atlas[py:py+h, px:px+w]
        require(np.mean(np.abs(actual.astype(float)-alpha)) < 2, "Altered panel alpha "+name)
        pts, tri, _ = lattice(alpha, layer["rig"].get("cell", 16))
        sx, sy, tx, ty = layer["canvas"]
        expected = pts * [sx, sy] + [tx, ty]
        rate, origin = layer["rig"].get("shear", (0, 0))
        expected[:, 0] += (origin - layer["rect"][1] - pts[:, 1])*sx*rate
        require(not attachment_errors(d.positions, expected), "Misregistered mesh "+name)
        actual_uv = (d.uvs * [1, -1] + [0, 1]) * spec["atlas"]["size"]
        uv_error = np.max(abs(actual_uv - pts - layer["atlas"]))
        max_pt = max(max_pt, float(np.max(abs(d.positions-expected))))
        max_uv = max(max_uv, float(uv_error))
        if uv_error > .05:
            errors.append(name+":UV")
        require(len(d.triangles) == len(tri), "Changed topology "+name)
    require(not errors, "Registration "+", ".join(errors))
    steps = 0
    hair_values = rig.get("hairStates", [0])
    for hair in hair_values:
        params = {rig["hair"]: hair} if rig.get("hair") else {}
        baseline = {x.name: x for x in old.drawables(params)[0]}
        for state in range(len(states)):
            ds = {x.name: x for x in m.drawables({**params, selector: state})[0]}
            errors = visibility_errors(plan, {k: v.opacity for k, v in ds.items()}, state)
            require(not errors, f"Wrong visibility {hair}/{state}: {errors}")
            for name, a in baseline.items():
                b = ds[name]
                if not state or name not in plan:
                    require((name in retired or a.opacity == b.opacity) and a.texture == b.texture and
                            np.allclose(a.uvs, b.uvs, atol=1e-6) and
                            not attachment_errors(a.positions, b.positions),
                            "Reference changed "+name)
            visible_old = [m.name for m in sorted(baseline.values(), key=lambda x: x.order) if m.opacity]
            visible_new = [m.name for m in sorted(ds.values(), key=lambda x: x.order) if m.opacity]
            if not state:
                # A continuous donor can split into adjacent parts (e.g. leg and shoe).
                order = [k for k, _ in itertools.groupby(slots.get(name, name) for name in visible_new)]
                require(visible_old == order, "Original render order changed")
        for a, b in itertools.permutations(range(len(states)), 2):
            events = [(0, a), (1, b)]
            for t in (0, 1, 2):
                state = state_at(events, t)
                ds = m.drawables({**params, selector: state})[0]
                errors = visibility_errors(plan, {x.name: x.opacity for x in ds}, state)
                require(not errors, f"Wrong event {a}>{b}@{t}: {errors}")
                steps += 1
    pose_frames = 0
    ratio_min = ratio_max = 1.
    for title, pose in (poses or {}).items():
        require(selector not in pose and rig.get("hair") not in pose, "Pose overrides a switch")
        for hair in hair_values:
            params = {**pose}
            if rig.get("hair"):
                params[rig["hair"]] = hair
            before = {d.name: d for d in old.drawables(params)[0]}
            for state in range(len(states)):
                drawables, applied = m.drawables({**params, selector: state})
                require(all(abs(applied[k]-v) < 1e-5 for k, v in params.items()), "Pose clamped "+title)
                errors = visibility_errors(plan, {d.name: d.opacity for d in drawables}, state)
                require(not errors, f"Pose visibility {title}: {errors}")
                for d in drawables:
                    if d.name in before:
                        previous = before[d.name]
                        require(not attachment_errors(d.positions, previous.positions),
                                f"Pose changed {title}/{d.name}")
                        if (not state and d.name not in retired) or d.name not in plan:
                            require(abs(previous.opacity-d.opacity) < 1e-5, "Pose opacity "+d.name)
                    elif d.opacity > 1e-5:
                        ratios = area_ratio(d.positions, meshes[d.name].positions, d.triangles)
                        require(np.isfinite(ratios).all() and (ratios > 0).all(), "Flipped panel "+d.name)
                        ratio_min = min(ratio_min, float(ratios.min()))
                        ratio_max = max(ratio_max, float(ratios.max()))
                pose_frames += 1
    return {"modelSha256": sha(moc), "meshes": len(m.names), "parameters": len(m.param_ids),
            "poseFrames": pose_frames, "areaRatios": [round(ratio_min, 5), round(ratio_max, 5)],
            "states": len(states)*len(hair_values), "eventFrames": steps, "pages": page+1,
            "maxPositionErrorPx": round(max_pt, 5), "maxUvErrorPx": round(max_uv, 5)}
