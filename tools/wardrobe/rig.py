"""Build a native candidate from a versioned pattern and the owner's editable model."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path

import numpy as np
from PIL import Image

from cubism_document import Document, checked, direct, field, ident, member_id, ref


def lattice(alpha, cell):
    """Cover material pixels with triangles. Remove empty cells, retain common edges."""
    if not 3 <= cell <= 128:
        raise ValueError("Invalid cell size")
    h, w = alpha.shape
    xs = np.linspace(0, w, max(2, int(np.ceil(w/cell))) + 1).round().astype(int)
    ys = np.linspace(0, h, max(2, int(np.ceil(h/cell))) + 1).round().astype(int)
    vertices, triangles, edges = {}, [], set()
    for y0, y1 in zip(ys, ys[1:]):
        for x0, x1 in zip(xs, xs[1:]):
            if x0 == x1 or y0 == y1 or not alpha[max(0, y0-2):y1+2, max(0, x0-2):x1+2].any():
                continue
            a, b, c, d = [vertices.setdefault(p, len(vertices)) for p in
                          ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
            triangles.extend(((a, b, d), (a, d, c)))
            edges.update(tuple(sorted(pair)) for pair in ((a, b), (a, c), (b, d), (c, d), (a, d)))
    if not 3 <= len(vertices) < 32768:
        raise ValueError("Empty or excessive mesh")
    return np.array(list(vertices), dtype=float), np.array(triangles), np.array(sorted(edges))


def fit_limb(pos, fit, name):
    """Fit a downward limb in rest-canvas coordinates, keeping its upper attachment fixed."""
    try:
        root, lock, ramp, blend, length, tip = (float(fit[k]) for k in
            ("rootY", "lockY", "ramp", "blendY", "lengthScale", "tipScale"))
        cx, joint = map(float, fit["joint"])
        slope = float(fit.get("axisSlope", 0))
        drift = [tuple(map(float, s)) for s in fit.get("drift", [])]
        valid = (np.isfinite([root, lock, ramp, blend, length, tip, cx, joint, slope]).all()
                 and root <= lock <= blend < joint and 0 < ramp <= joint-lock
                 and length > 0 and tip > 0
                 and all(np.isfinite([a,b,d]).all() and lock <= a < b <= joint for a,b,d in drift))
    except (ValueError, KeyError, TypeError):
        valid = False
    if not valid:
        raise ValueError("Invalid limbFit "+name)
    # Integrate a linear ramp in compression to avoid a kink at the cuff.
    rate = (1-length)*(joint-root)/(joint-lock-ramp/2)
    if rate >= 1:
        raise ValueError("Folded limbFit "+name)
    x, y = pos.T
    u = np.clip(y-lock, 0, ramp)
    dy = rate*(u*u/(2*ramp) + np.clip(y-lock-ramp, 0, joint-lock-ramp))
    dy += np.maximum(0, y-joint)*(1-tip)

    def ease(a, b):
        t = np.clip((y-a)/(b-a), 0, 1)
        return t*t*(3-2*t)

    # Beyond the joint, use one uniform scale for the entire hand or foot.
    axis = cx + slope*np.minimum(y-joint, 0)
    dx = (tip-1)*ease(blend, joint)*(x-axis)
    for start, end, shift in drift:
        dx += shift*ease(start, end)
    return np.column_stack((x+dx, y-dy))


def registered_points(layer, points, *, material=False):
    """Place source vertices on the canvas. Preserve the upper attachment of a tapered panel."""
    sx, sy, tx, ty = layer["canvas"]
    rig = layer["rig"]
    points = np.asarray(points, dtype=float)
    pos = points * [sx, sy] + [tx, ty]
    if "rails" in rig and not material:
        # Per-section registration (source Y, centre X, canvas Y, centre X,
        # width scale). The original material and editable UVs stay affine.
        rails = np.asarray(rig["rails"], dtype=float)
        if (rails.ndim != 2 or rails.shape[1] != 5 or len(rails) < 2 or not np.isfinite(rails).all()
                or np.any(np.diff(rails[:, [0, 2]], axis=0) <= 0) or np.any(rails[:, 4] <= 0)):
            raise ValueError("Invalid registration rails on " + layer["id"])
        x, y = (points + layer["rect"][:2]).T
        if y.min() < rails[0, 0] or y.max() > rails[-1, 0]:
            raise ValueError("Incomplete registration rails on " + layer["id"])
        mid, target_y, centre, scale = [np.interp(y, rails[:, 0], column) for column in rails.T[1:]]
        pos = np.column_stack((centre + (x-mid)*scale, target_y))
    if "taper" in rig or "shear" in rig:
        left, top = layer["rect"][:2]
        y = top + points[:, 1]
        if "taper" in rig and not material:
            start, end, pivot, amount = rig["taper"]
            if not np.isfinite([start, end, pivot, amount]).all() or start >= end or not 0 <= amount < 1:
                raise ValueError("Invalid taper "+layer["id"])
            t = np.clip((y - start) / (end - start), 0, 1)
            pos[:, 0] += (pivot - left - points[:, 0]) * sx * amount * t*t*(3 - 2*t)
        if "shear" in rig:
            rate, origin = rig["shear"]
            pos[:, 0] += (origin - y) * sx * rate
    if "limbFit" in rig and not material:
        pos = fit_limb(pos, rig["limbFit"], layer["id"])
    return pos


def positions(record):
    return np.fromstring(direct(record, "positions").text, sep=" ").reshape(-1, 2)


def grid_info(doc, mesh):
    obj = field(mesh, "keyformGridSource")
    grid = doc.ids.get(obj.get("xs.ref"), obj)
    bindings = [doc.ids[b.get("xs.ref")] for b in field(grid, "keyformBindings")]
    by_id = {ref(f, "guid"): f for f in direct(mesh, "keyforms")}
    indexed = {}
    for entry in field(grid, "keyformsOnGrid"):
        keys = {ref(p, "binding"): int(field(p, "keyIndex").text) for p in field(entry, "_keyOnParameterList")}
        indexed[tuple(keys[ident(b)] for b in bindings)] = by_id[ref(entry, "keyformGuid")]
    keys = [tuple(float(k.text) for k in field(b, "keys")) for b in bindings]
    order = [t[::-1] for t in itertools.product(*(range(len(k)) for k in keys[::-1]))]
    if set(order) != indexed.keys() or len(order) != len(by_id):
        raise ValueError(f"Sparse binding grid: {member_id(mesh)}")
    forms = [indexed[key] for key in order]
    defaults = {ref(n, "guid"): float(field(n, "defaultValue").text) for n in doc.params.values()}
    neutral = tuple(min(range(len(k)), key=lambda j: abs(k[j]-defaults[ref(b, "parameterGuid")]))
                    for b, k in zip(bindings, keys))
    return grid, bindings, order, forms, order.index(neutral)


def transfer(canvas_points, local_neutral, target_points, local_forms, tolerance=0.005, pin=None):
    """Affine rest frame plus interpolated vertex offsets in the donor's parent frame."""
    def hom(x):
        return np.column_stack((x, np.ones(len(x))))

    matrix, _, rank, _ = np.linalg.lstsq(hom(canvas_points), local_neutral, rcond=None)
    error = float(np.max(np.abs(hom(canvas_points) @ matrix - local_neutral)))
    if rank != 3 or not np.isfinite(error) or error > tolerance:
        raise ValueError(f"Non-affine rest frame, choose another donor or register it first (error {error:g})")
    base = hom(target_points) @ matrix
    if len(local_forms) == 1:
        return [base]
    deltas = np.asarray(local_forms) - local_neutral
    if pin is not None:
        # A metal brooch or a stud follows its attachment, without taking on
        # the fabric or ear's local squash. Parent motion is still inherited.
        center = np.asarray(pin, dtype=float)
        if center.shape != (2,) or not np.isfinite(center).all():
            raise ValueError("Invalid pin")
        distance = np.sum((canvas_points-center)**2, axis=1)
        nearest = np.argsort(distance, kind="stable")[:4]
        weights = 1/np.maximum(distance[nearest], 1e-10)
        displacement = np.einsum("i,fij->fj", weights/weights.sum(), deltas[:, nearest])
        return base[None, :, :] + displacement[:, None, :]
    result = np.empty((len(local_forms), len(target_points), 2))
    k = min(9, len(canvas_points))
    for j in range(0, len(target_points), 96):
        p = target_points[j:j+96]
        dist = np.sum((p[:, None, :] - canvas_points[None, :, :])**2, axis=2)
        ix = np.argsort(dist, axis=1, kind="stable")[:, :k]
        weight = 1/np.maximum(np.take_along_axis(dist, ix, axis=1), 1e-10)
        weight /= weight.sum(axis=1, keepdims=True)
        result[:, j:j+len(p)] = base[j:j+len(p)] + np.einsum("nk,fnkc->fnc", weight, deltas[:, ix])
    return result


def replacements(pattern):
    """Only explicitly retired meshes may lend their slot in the default outfit."""
    spec = pattern["rig"]
    retired = spec.get("replaced", [])
    slots = {p["id"]: p["rig"].get("donor") for p in pattern["layers"] if 0 in p["rig"]["show"]}
    if (len(retired) != len(set(retired)) or not set(retired) <= set(spec["original"])
            or set(retired) != set(slots.values())):
        raise ValueError("New panel in preserved state or missing replacement")
    return slots


def sway_offsets(points, zones):
    """Full-stroke displacements in canvas pixels, with smooth, pinned borders."""
    def weight(axis, limits):
        a, b, c, d = map(float, limits)
        if not (np.isfinite([a, b, c, d]).all() and a < b <= c < d):
            raise ValueError("Invalid sway envelope")
        u = np.clip(np.minimum((axis-a)/(b-a), (d-axis)/(d-c)), 0, 1)
        return u*u*(3-2*u)

    delta = np.zeros_like(points, dtype=float)
    for zone in zones:
        shift = np.asarray(zone["delta"], dtype=float)
        if shift.shape != (2,) or not np.isfinite(shift).all():
            raise ValueError("Invalid sway displacement")
        intensity = weight(points[:, 0], zone["x"]) * weight(points[:, 1], zone["y"])
        delta += intensity[:, None]*shift
    if not np.any(delta):
        raise ValueError("Sway does not reach this panel")
    return delta


def rig_grid(doc, node, donor, selector, states, show, local=None, draw=None, sway=None, *, source_grid=None):
    """Append the discrete channel as the slowest dimension. Preserve all old keyforms."""
    from wardrobe_adapter import grid_block, binding_block, set_array

    new = local is not None
    old_grid, bindings, order, forms, _ = source_grid or grid_info(doc, donor)
    if (new and not show) or not set(show) <= set(range(states)):
        raise ValueError("Invalid visibility plan")
    if len(field(node, "_morphTargets")):
        raise ValueError(f"Unsupported morph target on {member_id(node)}")
    target = field(node, "keyformGridSource")
    if not new and target.get("xs.ref"):
        grid_id, grid_idx = ident(old_grid), int(old_grid.get("xs.idx"))
        doc.shared.remove(old_grid)
        del doc.ids[grid_id]
    else:
        grid_id, grid_idx = doc.alloc()
        target.clear()
        target.attrib.update({"xs.n": "keyformGridSource", "xs.ref": grid_id})
    if new:
        bindings = [doc.clone(b, {ident(old_grid): grid_id}) for b in bindings]
    if sway:
        # A panel can follow its parent's motion and borrow an existing physics output.
        # Put the stroke before the selector, leaving all other bindings untouched.
        if not new or bindings or len(forms) != 1 or len(local) != 3:
            raise ValueError("Sway needs a donor with a single rest form")
        parameter = doc.params[sway]
        keys = tuple(float(field(parameter, n).text) for n in ("minValue", "defaultValue", "maxValue"))
        if not keys[0] < keys[1] < keys[2]:
            raise ValueError("Sway needs a neutral value between its limits")
        extra, index = doc.alloc()
        binding = ET.fromstring(binding_block(grid_ref=grid_id, binding_ref=extra, binding_idx=index,
                                             parameter_ref=ref(parameter, "guid"), keys=keys))
        doc.add(binding)
        bindings.append(binding)
        order = [(i,) for i in range(3)]
        forms = forms * 3
    bind_id, idx = doc.alloc()
    doc.add(ET.fromstring(binding_block(grid_ref=grid_id, binding_ref=bind_id, binding_idx=idx,
                                       parameter_ref=selector, keys=tuple(float(i) for i in range(states)))))
    target_forms = direct(node, "keyforms")
    template = target_forms[0]
    target_forms[:] = []
    accesses, refs = [], []
    for state in range(states):
        for j, (key, old) in enumerate(zip(order, forms)):
            source = template if new else old
            form = deepcopy(source)
            form_id = ref(source, "guid")
            if state or (new and j):
                form_id = ident(doc.clone(form_id))
                field(form, "guid").set("xs.ref", form_id)
            if new:
                set_array(direct(form, "positions"), local[j].ravel())
                field(form, "drawOrder").text = str(draw)
                field(form, "opacity").text = "1.0"
            if state not in show:
                field(form, "opacity").text = "0.0"
            refs.append(form_id)
            accesses.append((*key, state))
            target_forms.append(form)
    doc.add(ET.fromstring(grid_block(grid_ref=grid_id, grid_idx=grid_idx,
                                    binding_refs=[ident(b) for b in bindings]+[bind_id],
                                    accesses=accesses, form_refs=refs)))
    # Exercise the same native ordering rules on the result.
    grid_info(doc, node)
    return len(refs)


def build(source, folder, output, psd_dir="."):
    from wardrobe_adapter import replace_geometry

    if output.exists() or output.suffix.lower() != ".cmo3":
        raise ValueError("Use a new .cmo3 output path")
    spec = json.loads((folder/"layers.json").read_text("utf-8"))
    cfg = spec["rig"]
    extension = cfg.get("extend")
    replaced = set() if extension else set(replacements(spec).values())
    selector = cfg["selector"]
    states = len(selector["states"])
    if spec["version"] != 1 or not 2 <= states <= 16 or len(set(selector["states"])) != states:
        raise ValueError("Unsupported pattern or duplicate state")
    doc = Document(source, selector["id"])
    digest = hashlib.sha256(doc.source).hexdigest()
    if cfg.get("sourceSha256", digest) != digest:
        raise ValueError("Source model differs from profile")
    canvas = field(doc.root, "canvas")
    if [int(field(canvas, k).text) for k in ("pixelWidth", "pixelHeight")] != cfg["canvas"]:
        raise ValueError("Incorrect registration canvas")
    template = doc.meshes[cfg["template"]]
    if len(direct(template, "keyforms")) != 1 or len(field(template, "clipGuidList")):
        raise ValueError("Mesh template must be static and unmasked")
    if extension:
        from extend import add_option, separate_accessory, without_selectors
        guid = add_option(doc, selector, extension["visible"])
        accessory = extension.get("accessory")
        if accessory:
            separate_accessory(doc, accessory)
    else:
        guid = doc.selector(selector)
    doc.add_materials(spec, folder, psd_dir)
    summary = {"source": digest, "selector": selector["id"], "states": selector["states"], "pieces": {}}
    for row in spec["layers"]:
        rig = row["rig"]
        donor = doc.meshes[rig["donor"]]
        node = doc.mesh(template, row, donor)
        with Image.open(checked(folder, row)) as image:
            pts, tri, edges = lattice(np.asarray(image.getchannel("A")), int(rig.get("cell", 16)))
        canvas_pts = registered_points(row, pts)
        uv = (pts + row["atlas"]) / spec["atlas"]["size"]
        # Cubism regenerates UVs from the editable mesh and its affine image transform.
        # Apply nonlinear fitting only to the keyforms, never to the source sampling grid.
        reference = registered_points(row, pts, material=True)
        replace_geometry(node, reference.ravel(), uv.ravel(), tri.ravel(), edges.ravel())
        grid = grid_info(doc, donor)
        control, count_states = guid, states
        if extension:
            axes = {guid}
            if accessory:
                hair_id = accessory["selector"]["id"]
                hair_guid = ref(doc.params[hair_id], "guid")
                axes.add(hair_guid)
            if "selector" in rig:
                if not accessory or rig["selector"] != hair_id:
                    raise ValueError("Unknown selector on " + row["id"])
                control, count_states = hair_guid, len(accessory["selector"]["states"])
            grid = without_selectors(grid, axes)
        _, bindings, _, forms, rest = grid
        sway = None
        if "sway" in rig:
            sway = rig["sway"]["parameter"]
            if bindings or len(forms) != 1 or sway not in doc.params or "pin" in rig:
                raise ValueError("Invalid sway donor or control on "+row["id"])
            delta = sway_offsets(canvas_pts, rig["sway"]["zones"])
            strokes = np.vstack((canvas_pts-delta, canvas_pts, canvas_pts+delta))
            local = np.split(transfer(positions(donor), positions(forms[rest]), strokes,
                                      [positions(forms[rest])])[0], 3)
        else:
            local = transfer(positions(donor), positions(forms[rest]), canvas_pts, [positions(f) for f in forms],
                             pin=rig.get("pin"))
        if not np.isfinite(local).all():
            raise ValueError(f"Non-finite geometry on {row['id']}")
        count = rig_grid(doc, node, donor, control, count_states, rig["show"], local, rig["order"], sway,
                         source_grid=grid)
        summary["pieces"][row["id"]] = dict(vertices=len(pts), triangles=len(tri), forms=count,
                                             donor=rig["donor"], show=rig["show"])
        if "selector" in rig:
            # Editor rest and Core rest may differ by the translation of a hair deformer.
            summary["pieces"][row["id"]]["donorAnchor"] = positions(donor).mean(axis=0).tolist()
    for name in (() if extension else cfg["original"]):
        mesh = doc.meshes[name]
        show = [] if name in replaced else [0]
        count = rig_grid(doc, mesh, mesh, guid, states, show)
        summary["pieces"][name] = dict(forms=count, show=show)
    summary["output"] = doc.save(output)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", type=Path, required=True, help="Trusted project CMO3 adapter directory")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--layers", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--psd-dir", default=".", help="PSD location relative to the final CMO3")
    args = parser.parse_args()
    sys.path.insert(0, str(args.adapter.resolve(strict=True)))
    result = build(args.source, args.layers, args.output, args.psd_dir)
    report = args.output.with_suffix(".rig.json")
    with report.open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2)
    print(json.dumps({"sha256": result["output"], "meshes": len(result["pieces"]), "states": result["states"]}))


if __name__ == "__main__":
    main()
