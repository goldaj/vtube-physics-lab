"""Append a preset and detach an accessory on a model with existing selection grids."""
from copy import deepcopy
from itertools import product
import xml.etree.ElementTree as ET

from cubism_document import direct, field, ident, ref
from rig import grid_info


def without_selectors(grid, axes):
    """Borrow motion at the neutral selector slice, never a second visibility dimension."""
    src, bindings, order, forms, rest = grid
    remove = {i for i, b in enumerate(bindings) if ref(b, "parameterGuid") in axes}
    if not remove:
        return grid
    keys, values = [], []
    neutral = order[rest]
    for key, form in zip(order, forms):
        if all(key[i] == neutral[i] for i in remove):
            if key == neutral:
                rest = len(keys)
            keys.append(tuple(k for i, k in enumerate(key) if i not in remove))
            values.append(form)
    return src, [b for i, b in enumerate(bindings) if i not in remove], keys, values, rest


def _axis(doc, mesh, original, new, states, visible, *, append):
    """Keep the other key dimensions even when a physics binding follows the selector."""
    from wardrobe_adapter import grid_block

    grid, bindings, order, forms, _ = grid_info(doc, mesh)
    indices = [i for i, b in enumerate(bindings) if ref(b, "parameterGuid") == original]
    if not indices:
        return False
    if len(indices) != 1 or field(mesh, "keyformGridSource").get("xs.ref") != ident(grid):
        raise ValueError("Expected one selector and a shared grid")
    axis, = indices
    binding = bindings[axis]
    keys = field(binding, "keys")
    old = states-1 if append else 2
    if [float(k.text) for k in keys] != list(range(old)) or states <= old:
        raise ValueError("Expected contiguous selector keys and at least one new key")
    field(binding, "parameterGuid").set("xs.ref", new)
    for k in range(old, states):
        ET.SubElement(keys, "f").text = str(float(k))
    target = direct(mesh, "keyforms")
    target[:] = []
    by_key = dict(zip(order, forms))
    dims = [range(len(field(b, "keys"))) for b in bindings]
    accesses, guids = [], []
    for address in product(*reversed(dims)):
        key = address[::-1]
        if key in by_key:
            item = by_key[key]
        else:
            donor = key[:axis] + (0 if append else 1,) + key[axis+1:]
            item = deepcopy(by_key[donor])
            field(item, "guid").set("xs.ref", ident(doc.clone(ref(item, "guid"))))
        if not append or key[axis] >= old:
            field(item, "opacity").text = "1.0" if key[axis] in visible else "0.0"
        accesses.append(key)
        guids.append(ref(item, "guid"))
        target.append(item)
    block = grid_block(grid_ref=ident(grid), grid_idx=int(grid.get("xs.idx")),
                       binding_refs=[ident(b) for b in bindings], accesses=accesses, form_refs=guids)
    doc.shared.remove(grid)
    del doc.ids[ident(grid)]
    doc.add(ET.fromstring(block))
    grid_info(doc, mesh)
    return True


def add_option(doc, selector, visible):
    param = doc.params[selector["id"]]
    guid = ref(param, "guid")
    states = len(selector["states"])
    high = field(param, "maxValue")
    if float(high.text) != states-2 or float(field(param, "minValue").text) != 0:
        raise ValueError("Append exactly one option to the current selector")
    found = set()
    for name, mesh in doc.meshes.items():
        grid = field(mesh, "keyformGridSource")
        if not grid.get("xs.ref"):
            continue
        if _axis(doc, mesh, guid, guid, states, {states-1} if name in visible else set(), append=True):
            found.add(name)
    if not found or set(visible) - found:
        raise ValueError("Unbound shared panel or missing selector")
    high.text = str(float(states-1))
    return guid


def separate_accessory(doc, spec):
    selector = spec["selector"]
    if selector["id"] in doc.params:
        param = doc.params[selector["id"]]
        if (spec.get("detach") or float(field(param, "minValue").text) != 0
                or float(field(param, "maxValue").text) != len(selector["states"])-1):
            raise ValueError("Existing accessory selector must keep its keys")
        return
    target = doc.selector(selector)
    source = ref(doc.params[selector["from"]], "guid")
    states = len(selector["states"])
    for name, show in spec.get("detach", {}).items():
        if not show or not set(show) <= set(range(states)) or not _axis(
                doc, doc.meshes[name], source, target, states, set(show), append=False):
            raise ValueError("Invalid accessory binding on " + name)
