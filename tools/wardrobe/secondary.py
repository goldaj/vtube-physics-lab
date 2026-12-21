"""Add independent cloth responses to already rigged panels without repacking them."""
from copy import deepcopy
import xml.etree.ElementTree as ET

import numpy as np

from cubism_document import direct, field, ident, ref
from rig import grid_info, positions, sway_offsets


def stroke(points, panel, sign):
    """Return canvas offsets for a pinned, flexible edge or a hanging ornament."""
    if "zones" in panel:
        return sign * sway_offsets(points, panel["zones"])
    x, y = (points - panel["pivot"]).T
    u = np.clip(y / panel["bend"], 0, 1)
    a = np.deg2rad(sign * panel["degrees"]) * u * u * (3 - 2 * u)
    return np.column_stack((x * (np.cos(a) - 1) + y * np.sin(a),
                            y * (np.cos(a) - 1) - x * np.sin(a)))


def bind_panel(doc, mesh, channel, panel):
    """Tensor product with the old pose grid. Keep the centre and all visibility keys."""
    from wardrobe_adapter import binding_block, grid_block, set_array

    grid, bindings, order, forms, rest = grid_info(doc, mesh)
    if ref(mesh, "keyformGridSource") != ident(grid) or len(field(mesh, "_morphTargets")):
        raise ValueError("Expected a shared grid record without morph targets")
    if any(ref(b, "parameterGuid") == channel for b in bindings):
        raise ValueError("Channel already bound")
    canvas = positions(mesh)
    basis = np.column_stack((canvas, np.ones(len(canvas))))
    neutral = positions(forms[rest])
    affine, _, rank, _ = np.linalg.lstsq(basis, neutral, rcond=None)
    if rank != 3 or not np.allclose(basis @ affine, neutral, atol=1e-5, rtol=0):
        raise ValueError("Non-affine rest frame on " + panel["mesh"])
    grid_id = ident(grid)
    extra, idx = doc.alloc()
    doc.add(ET.fromstring(binding_block(grid_ref=grid_id, binding_ref=extra, binding_idx=idx,
                                        parameter_ref=channel, keys=(-1., 0., 1.))))
    entries, guids, target = [], [], direct(mesh, "keyforms")
    target[:] = []
    for i, sign in enumerate((-1, 0, 1)):
        delta = stroke(canvas, panel, sign) @ affine[:2] if sign else None
        for key, source in zip(order, forms):
            item = source
            if sign:
                item = deepcopy(source)
                field(item, "guid").set("xs.ref", ident(doc.clone(ref(source, "guid"))))
                set_array(direct(item, "positions"), (positions(source) + delta).ravel())
            entries.append((*key, i))
            guids.append(ref(item, "guid"))
            target.append(item)
    replacement = ET.fromstring(grid_block(
        grid_ref=grid_id, grid_idx=int(grid.get("xs.idx")),
        binding_refs=[ident(b) for b in bindings] + [extra], accesses=entries, form_refs=guids))
    doc.shared.remove(grid)
    del doc.ids[grid_id]
    doc.add(replacement)
    grid_info(doc, mesh)


def physics(base, recipe):
    """Copy the chosen body's inputs and signs, with one pendulum per material."""
    ph = deepcopy(base)
    groups, meta = ph["PhysicsSettings"], ph["Meta"]
    (source,) = [g for g in groups if g["Id"] == recipe["input"]]
    if len(source["Vertices"]) != 2 or len(source["Output"]) != 1:
        raise ValueError("Expected a single-stage donor")
    for channel in recipe["channels"]:
        group = deepcopy(source)
        group["Id"] = channel["group"]
        mobility, delay, acceleration, radius, scale = channel["settings"]
        tip = group["Vertices"][1]
        tip.update(Mobility=mobility, Delay=delay, Acceleration=acceleration, Radius=radius)
        tip["Position"]["Y"] = radius
        output = group["Output"][0]
        output["Scale"] = scale
        output["Destination"]["Id"] = channel["parameter"]
        groups.append(group)
        meta["PhysicsDictionary"].append(dict(Id=group["Id"], Name=channel["name"]))
    ids = [g["Id"] for g in groups]
    outputs = [o["Destination"]["Id"] for g in groups for o in g["Output"]]
    if len(set(ids)) != len(ids) or len(set(outputs)) != len(outputs):
        raise ValueError("Duplicate group or output")
    meta.update(PhysicsSettingCount=len(groups), TotalOutputCount=len(outputs),
                TotalInputCount=sum(len(g["Input"]) for g in groups),
                VertexCount=sum(len(g["Vertices"]) for g in groups))
    return ph


def apply(doc, recipe):
    template = recipe["template"]
    for channel in recipe["channels"]:
        name = channel["parameter"]
        guid = doc.selector(dict(id=name, name=channel["name"], states=[-1, 0, 1],
                                 **{"from": template}))
        for key, value in (("minValue", "-1.0"), ("maxValue", "1.0"), ("decimalPlaces", "2")):
            field(doc.params[name], key).text = value
        for panel in channel["panels"]:
            bind_panel(doc, doc.meshes[panel["mesh"]], guid, panel)
