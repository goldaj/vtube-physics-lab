"""Small, reproducible tests of layer contracts, registration and native visibility."""
from __future__ import annotations

import hashlib
import itertools
import json
from bisect import bisect_right
from pathlib import Path

import numpy as np
from PIL import Image

from core_review import CoreModel, Drawable, raster_mesh
from cubism_document import checked
from rig import lattice, registered_points, replacements, sway_offsets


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


def extension_pieces(spec, layers):
    """Only new artwork. Existing mesh keys come from the source model, not a second pattern."""
    extension = spec["extend"]
    accessory = extension.get("accessory", {})
    states = spec["selector"]["states"]
    secondary = accessory.get("selector", {})
    last = len(states)-1
    require(last >= 1 and not spec.get("original") and not spec.get("replaced"),
            "An extension must preserve its source panels")
    shared = extension["visible"]
    detached = accessory.get("detach", {})
    require(len(shared) == len(set(shared)) and not set(shared).intersection(detached), "Ambiguous shared panels")
    if accessory:
        ids = secondary["states"]
        require(secondary["id"] not in (spec["selector"]["id"], spec.get("hair"))
                and len(set(ids)) == len(ids) == len(accessory["labels"]) and len(ids) >= 2,
                "Invalid accessory selector")
        for key, values in detached.items():
            require(values and all(type(v) is int and 0 <= v < len(ids) for v in values),
                    "Invalid accessory visibility "+key)
    plan = {}
    main = False
    for layer in layers:
        key, binding = layer["id"], layer["rig"]
        values = binding["show"]
        require(key not in plan and key not in shared and key not in detached, "Duplicate panel "+key)
        if "selector" in binding:
            require(accessory and binding["selector"] == secondary["id"]
                    and values and all(type(i) is int and 0 <= i < len(ids) for i in values),
                    "Incorrect accessory selector or key "+key)
        else:
            require(values == [last] and type(values[0]) is int, "New garment must only use the new key "+key)
            main = True
        plan[key] = values
    require(main, "New clothing state has no panels")
    return plan


def expected_pieces(pattern):
    spec = pattern["rig"]
    if "extend" in spec:
        return extension_pieces(spec, pattern["layers"])
    retired = set(replacements(pattern).values())
    plan = {key: [] if key in retired else [0] for key in spec["original"]}
    n = len(spec["selector"]["states"])
    for layer in pattern["layers"]:
        key, shows = layer["id"], layer["rig"]["show"]
        require(key not in plan and shows and all(type(i) is int and 0 <= i < n for i in shows),
                f"Invalid or duplicate layer {key}")
        plan[key] = shows
    require(all(any(i in states for states in plan.values()) for i in range(n)), "Empty clothing state")
    for layer in pattern["layers"]:
        if "edgeFit" not in layer["rig"]:
            continue
        key, check = layer["id"], layer["rig"]["edgeFit"]
        other = check["against"]
        low, high = check["limits"]
        a, b = check["band"]
        require(other != key and other in plan and other not in spec["original"]
                and set(plan[key]) <= set(plan[other])
                and check["side"] in ("left", "right") and np.isfinite([low, high]).all() and low <= high
                and type(a) is int and type(b) is int and 0 <= a < b <= spec["canvas"][1],
                "Invalid edge fit "+key)
    return plan


def impact(before, after, only=None):
    """Compare two layer receipts without loading drawings or a Cubism session."""
    spec, new = before["rig"], after["rig"]
    states = new["selector"]["states"]
    require(all(spec.get(k) == new.get(k) for k in ("sourceSha256", "canvas", "template", "original"))
            and spec["selector"]["id"] == new["selector"]["id"]
            and spec["selector"]["states"] == states[:len(spec["selector"]["states"])],
            "Different base model or reordered states")
    require(not only or only in states, "Unknown outfit")
    old_plan, new_plan = expected_pieces(before), expected_pieces(after)
    old_layers, layers = ({p["id"]: p for p in doc["layers"]} for doc in (before, after))
    changed, moved = {}, []
    for key in sorted(old_plan.keys() | new_plan.keys()):
        a, b = old_layers.get(key, {}), layers.get(key, {})
        if a and b and (a["atlas"] != b["atlas"] or before["atlas"]["size"] != after["atlas"]["size"]):
            moved.append(key)
        old, current = set(old_plan.get(key, [])), set(new_plan.get(key, []))
        def appearance(p):
            return (p.get("sha256"), p.get("canvas"), p.get("rect"),
                    {k: v for k, v in p.get("rig", {}).items() if k not in ("show", "edgeFit")})
        affected = old ^ current if appearance(a) == appearance(b) else old | current
        if affected:
            changed[key] = [states[i] for i in sorted(affected)]
    touched = {state for group in changed.values() for state in group}
    require(not only or touched <= {only}, "Unexpected outfit changes "+", ".join(sorted(touched-{only})))
    return {"states": [s for s in states if s in touched], "changed": changed, "repacked": moved}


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


def edge_margin(panel, under, band, side, limits, label):
    """Signed extension of a fitted edge over an underlying limb, in model pixels."""
    def spans(mask):
        (x, y), pixels = mask
        start, stop = band[0] - y, band[1] - y
        require(0 <= start < stop <= len(pixels), "Band outside "+label)
        occupied = pixels[start:stop] >= 128
        require(occupied.any(axis=1).all(), "Missing material "+label)
        return x + occupied.argmax(1), x + occupied.shape[1] - 1 - occupied[:, ::-1].argmax(1)

    left, right = spans(panel)
    inner_left, inner_right = spans(under)
    require(np.all((left <= inner_right) & (right >= inner_left)), "Detached edge "+label)
    gap = inner_left - left if side == "left" else right - inner_right
    lo, hi = int(gap.min()), int(gap.max())
    require(limits[0] <= lo and hi <= limits[1],
            f"Edge fit {label} {side} {lo}..{hi}px, expected {limits[0]}..{limits[1]}px")
    return [lo, hi]


def mesh_mask(mesh, texture, band=None):
    start = np.floor(mesh.positions.min(0)).astype(int)
    end = np.ceil(mesh.positions.max(0)).astype(int)
    if band is not None:
        start[1], end[1] = band
    shape = tuple((end - start)[::-1])
    require(min(shape) > 0 and int(shape[0])*int(shape[1]) <= 32_000_000, "Invalid panel bounds")
    item = raster_mesh(mesh, texture, np.r_[start, end], 1, shape)
    require(item is not None, "Missing panel "+mesh.name)
    x, y, rgba = item
    return ((int(x+start[0]), int(y+start[1])), np.rint(rgba[..., 3]*255).astype(np.uint8))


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
        if {"taper", "shear", "limbFit", "rails"}.intersection(p["rig"]):
            pts, tri, _ = lattice(mask, p["rig"].get("cell", 16))
            uv = pts / [w, h]
            uv[:, 1] = 1 - uv[:, 1]
            mesh = Drawable(name, registered_points(p, pts), uv, tri, 0, 1, 4, (), 0)
            masks[name] = mesh_mask(mesh, np.broadcast_to(mask[..., None], (h, w, 4)))
        else:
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
    margins = {}
    for layer in pattern["layers"]:
        if fit := layer["rig"].get("edgeFit"):
            key = layer["id"]
            margins[key] = edge_margin(masks[key], masks[fit["against"]], fit["band"],
                                       fit["side"], fit["limits"], key)
    return {"documents": len(docs), "panels": len(masks), "seams": len(seams), "edgePx": margins,
            "minOverlapPx": min(seams.values(), default=0), "atlasHash": pattern["atlas"]["sha256"]}


def measure_sway(model, layers, meshes, selector):
    """Check both strokes and pinned vertices on the delivered mesh, without rasterizing."""
    groups = {}
    for layer in layers:
        rig = layer["rig"]
        if "sway" in rig:
            sway = rig["sway"]
            rest = meshes[layer["id"]].positions
            delta = sway_offsets(rest, sway["zones"])
            for state in rig["show"]:
                groups.setdefault((sway["parameter"], state), {})[layer["id"]] = delta
    result = {}
    for (param, state), panels in groups.items():
        i = model.param_ids.index(param)
        for sign, value in ((-1, model.param_min[i]), (1, model.param_max[i])):
            posed, _ = model.drawables({selector: state, param: value})
            current = {d.name: d for d in posed}
            for name, shift in panels.items():
                d, rest = current[name], meshes[name].positions
                require(d.opacity > .99 and not attachment_errors(d.positions, rest + sign * shift),
                        f"Unexpected sway or moved attachment {name} at {param}={value}")
                require((area_ratio(d.positions, rest, d.triangles) > 0).all(), "Flipped panel "+name)
                distance = float(np.linalg.norm(d.positions - rest, axis=1).max())
                result[name] = round(max(distance, result.get(name, 0)), 3)
    return result


def extension_frames(spec, old, current, poses, meshes, measure_edges):
    """Compare every old key with its source and cross each new key with hair and attachments."""
    rig = spec["rig"]
    axis = rig["selector"]["id"]
    last = len(rig["selector"]["states"])-1
    ext = rig["extend"]
    accessory = ext.get("accessory", {})
    clip = accessory.get("selector", {}).get("id")
    clips = accessory.get("selector", {}).get("states", [None])
    detached = accessory.get("detach", {})
    hair = rig.get("hair")
    styles = rig.get("hairStates", [0])
    added = {layer["id"]: layer["rig"] for layer in spec["layers"]}
    shared = set(ext["visible"])
    require(shared | set(detached) <= set(old.names), "Missing shared or detached mesh")
    require(not set(added).intersection(old.names), "Extension shadows an existing mesh")
    if clip:
        i = current.param_ids.index(clip)
        require((current.param_min[i], current.param_defaults[i], current.param_max[i]) == (0, 0, len(clips)-1),
                "Accessory selector range")
    affected = set()
    for state in range(last):
        frame = old.drawables({axis: state})[0]
        if state == 0:
            baseline = {d.name: d.opacity for d in frame}
        affected.update(d.name for d in frame if d.opacity != baseline[d.name])
    # A shared panel can already be visible in every state (e.g. bare arms).
    affected.update(shared)
    trials = matches = 0
    peak = 0.
    ratios = [1., 1.]
    for pose, style, a, state in itertools.product([{}, *(poses or {}).values()], styles,
                                                  range(len(clips)), range(last+1)):
        require(not set(pose).intersection((axis, hair, clip)), "Pose overrides a switch")
        params = dict(pose)
        if hair:
            params[hair] = style
        if clip and clip in old.param_ids:
            params[clip] = a
        before = old.drawables({**params, axis: state if state < last else 0})[0]
        if clip:
            params[clip] = a
        frame, actual = current.drawables({**params, axis: state})
        require(all(abs(actual[k]-v) < 1e-5 for k, v in params.items()), "Clamped extension pose")
        by_name = {d.name: d for d in frame}
        for previous in before:
            name = previous.name
            d = by_name[name]
            expected = previous.opacity
            if name in detached:
                expected = float(a in detached[name])
            elif state == last and name in affected:
                expected = float(name in shared)
            require(abs(d.opacity-expected) < 1e-5 and d.texture == previous.texture
                    and np.array_equal(d.triangles, previous.triangles) and np.array_equal(d.uvs, previous.uvs)
                    and not attachment_errors(d.positions, previous.positions), "Changed source panel "+name)
            peak = max(peak, float(np.max(np.abs(d.positions - previous.positions))))
        for name, binding in added.items():
            d = by_name[name]
            visible = (a if "selector" in binding else state) in binding["show"]
            require(abs(d.opacity - float(visible)) < 1e-5, "Incorrect extension visibility "+name)
            if visible:
                r = area_ratio(d.positions, meshes[name].positions, d.triangles)
                require(np.isfinite(r).all() and (r > 0).all(), "Flipped panel "+name)
                ratios = [min(ratios[0], float(r.min())), max(ratios[1], float(r.max()))]
        measure_edges(by_name, state)
        trials += 1
        matches += int(state < last)
    return {"states": len(styles)*len(clips)*(last+1), "poseFrames": trials,
            "sourceFrames": matches, "maxSourceDriftPx": round(peak, 5),
            "areaRatios": [round(r, 5) for r in ratios]}


def measure_export(folder: Path, manifest: Path, original: Path, core: Path, poses=None):
    """Load both models with an installed Cubism Core. Test only fixed states and changes."""
    spec = read(folder/"layers.json")
    rig = spec["rig"]
    plan = expected_pieces(spec)
    selector = rig["selector"]["id"]
    extension = "extend" in rig
    slots = {} if extension else replacements(spec)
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
        if extension and key == selector:
            require((old.param_min[i], old.param_defaults[i], old.param_max[i]) == (0, 0, len(states)-2),
                    "Incorrect initial selector range")
            continue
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
    records = read(folder/"rig.json")["pieces"] if extension else {}
    parent_offsets = {}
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
        expected = registered_points(layer, pts)
        if "selector" in layer["rig"]:
            donor = meshes[layer["rig"]["donor"]]
            # Derive the parent translation independently from the donor, never from the new mesh.
            shift = donor.positions.astype(float).mean(axis=0) - records[name]["donorAnchor"]
            parent_offsets[name] = shift.round(4).tolist()
            expected += shift
        require(not attachment_errors(d.positions, expected), "Misregistered mesh "+name)
        actual_uv = (d.uvs * [1, -1] + [0, 1]) * spec["atlas"]["size"]
        uv_error = np.max(abs(actual_uv - pts - layer["atlas"]))
        max_pt = max(max_pt, float(np.max(abs(d.positions-expected))))
        max_uv = max(max_uv, float(uv_error))
        if uv_error > .05:
            errors.append(name+":UV")
        require(len(d.triangles) == len(tri), "Changed topology "+name)
    require(not errors, "Registration "+", ".join(errors))
    edge_checks = {p["id"]: p["rig"]["edgeFit"] for p in spec["layers"] if "edgeFit" in p["rig"]}
    margins = {}

    def measure_edges(current, state):
        for name, fit in edge_checks.items():
            if state not in plan[name]:
                continue
            garment, body = current[name], current[fit["against"]]
            require(garment.order > body.order, "Inside-out edge "+name)
            # Follow the panel vertically on a change of pose. Measure actual exported alpha.
            shift = int(round(np.mean(garment.positions[:, 1] - meshes[name].positions[:, 1])))
            band = [y+shift for y in fit["band"]]
            surface = np.broadcast_to(atlas[..., None], (*atlas.shape, 4))
            lo, hi = edge_margin(mesh_mask(garment, surface, band), mesh_mask(body, surface, band),
                                 band, fit["side"], fit["limits"], name)
            old_lo, old_hi = margins.get(name, (lo, hi))
            margins[name] = [min(lo, old_lo), max(hi, old_hi)]

    if extension:
        frames = extension_frames(spec, old, m, poses, meshes, measure_edges)
        return {**frames, "parentOffsetsPx": parent_offsets, "modelSha256": sha(moc), "meshes": len(m.names), "parameters": len(m.param_ids),
                "edgePx": margins, "swayPx": measure_sway(m, spec["layers"], meshes, selector), "pages": page+1,
                "maxPositionErrorPx": round(max_pt, 5), "maxUvErrorPx": round(max_uv, 5)}
    steps = 0
    hair_values = rig.get("hairStates", [0])
    for hair in hair_values:
        params = {rig["hair"]: hair} if rig.get("hair") else {}
        baseline = {x.name: x for x in old.drawables(params)[0]}
        for state in range(len(states)):
            ds = {x.name: x for x in m.drawables({**params, selector: state})[0]}
            errors = visibility_errors(plan, {k: v.opacity for k, v in ds.items()}, state)
            require(not errors, f"Wrong visibility {hair}/{state}: {errors}")
            measure_edges(ds, state)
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
                if edge_checks:
                    measure_edges({d.name: d for d in drawables}, state)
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
    sway = measure_sway(m, spec["layers"], meshes, selector)
    return {"modelSha256": sha(moc), "meshes": len(m.names), "parameters": len(m.param_ids), "edgePx": margins,
            "swayPx": sway,
            "poseFrames": pose_frames, "areaRatios": [round(ratio_min, 5), round(ratio_max, 5)],
            "states": len(states)*len(hair_values), "eventFrames": steps, "pages": page+1,
            "maxPositionErrorPx": round(max_pt, 5), "maxUvErrorPx": round(max_uv, 5)}
