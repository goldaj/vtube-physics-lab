"""Créer une copie de travail. Ne modifie ni les originaux ni les lecteurs."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

import numpy as np
from formes import knit, tie, metrics


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_bindings(doc, output):
    """Only the bindings and keyforms change in the second pass. Keep every material."""
    from cmo3_safe_roundtrip import _replace_main_xml
    from wardrobe_adapter import document_layout

    assert not doc.images
    for node in doc.root.iter():
        if node.tag in ("carray_list", "array_list") and "count" in node.attrib:
            node.set("count", str(len(node)))
        if node.get("xs.ref") and node.get("xs.ref") not in doc.ids:
            raise ValueError(f"Unresolved link {node.attrib}")
    xml = doc.header + ET.tostring(doc.root, encoding="utf-8").replace(b"\n", b"\r\n") + b"\r\n\r\n"
    result = _replace_main_xml(doc.source, xml)
    if document_layout(result)[-1] != xml:
        raise ValueError("Relecture du montage divergente")
    with output.open("xb") as f:
        f.write(result)
    return sha(output)


def assemble(repo, config, work, dest):
    cfg = json.loads(config.read_text("utf-8"))
    pattern = repo / cfg["pattern"]
    if sha(pattern) != cfg["hashes"]["pattern"] or dest.exists():
        raise ValueError("Patron différent ou destination déjà utilisée")
    profile = json.loads(pattern.read_text("utf-8"))
    src = pattern.parent / profile["source"]
    sys.path[:0] = [
        str(repo / "jade-modeling" / "tools"),
        str(Path(__file__).resolve().parents[2] / "tools" / "wardrobe"),
    ]
    from cubism_document import Document, field, ref, direct, ident
    from rig import build, grid_info, positions, transfer, sway_offsets
    from wardrobe_adapter import set_array

    layers = work / "layers"
    spec = json.loads((layers / "layers.json").read_text("utf-8"))
    if spec["rig"] != profile["rig"]:
        raise ValueError("Configuration de rig divergente")
    # Use the same materials, parent transforms and visibility contract as v57.
    intermediate = work / "commun.cmo3"
    if not intermediate.exists():
        receipt = build(src, layers, intermediate)
        (work / "commun.json").write_text(
            json.dumps({"hash": receipt["output"], "spec": sha(layers / "layers.json")}), "utf-8"
        )
    cached = json.loads((work / "commun.json").read_text("utf-8"))
    if cached != {"hash": sha(intermediate), "spec": sha(layers / "layers.json")}:
        raise ValueError("Intermédiaire périmé")
    doc = Document(intermediate, "Jade/v57/knit-test/1")
    previous = set(doc.params)
    old = "ParamJadeSkirtSway"
    original = ref(doc.params[old], "guid")
    common = spec["rig"]["selector"]["id"]
    show = spec["rig"]["selector"]["states"].index("winter")
    result = {}
    controls = [(cfg["knit"], cfg["hem"], "Hiver - maille", None)]
    for i, t in enumerate(cfg["ties"]):
        controls.append(
            (t["id"], t["parameter"], "Hiver - lien " + ("G" if i == 0 else "D"), t["pivot"])
        )
    for name, channel, label, pivot in controls:
        # The ID appears both in the parameter catalogue and the editor's pose list.
        guid = doc.selector({"id": channel, "name": label, "from": old, "states": [-1, 0, 1]})
        for key in ("minValue", "maxValue", "defaultValue", "decimalPlaces"):
            field(doc.params[channel], key).text = field(doc.params[old], key).text
        mesh = doc.meshes[name]
        grid, bindings, keys, forms, _ = grid_info(doc, mesh)
        assert [ref(b, "parameterGuid") for b in bindings] == [
            original,
            ref(doc.params[common], "guid"),
        ]
        # A binding belongs to a single grid. Do not edit a shared binding.
        used = [
            g
            for g in doc.shared
            if g.tag == grid.tag
            and any(k.get("xs.ref") == ident(bindings[0]) for k in field(g, "keyformBindings"))
        ]
        assert used == [grid]
        field(bindings[0], "parameterGuid").set("xs.ref", guid)
        canvas = positions(mesh)
        neutral = positions(forms[keys.index((1, show))])
        tri = np.fromstring(direct(mesh, "indices").text, sep=" ", dtype=int).reshape(-1, 3)
        tuning = None
        if pivot:
            minus, plus = [tie(canvas, pivot, d) for d in (-1, 1)]
        else:
            (layer,) = [item for item in spec["layers"] if item["id"] == name]
            zones = layer["rig"]["sway"]["zones"]
            q, tuning = knit(canvas, tri, sway_offsets(canvas, zones), zones[0]["y"][0])
            minus, plus = canvas - q, canvas + q
        check = metrics(canvas, tri, plus, minus)
        assert check["minArea"] > 0
        for index, target in enumerate((minus, canvas, plus)):
            (shifted,) = transfer(canvas, neutral, target, [neutral])
            for key, form in zip(keys, forms):
                if key[0] == index:
                    set_array(direct(form, "positions"), shifted.ravel())
        _, b, order, forms, _ = grid_info(doc, mesh)
        assert ref(b[0], "parameterGuid") == guid and len(order) == 12
        assert all(
            float(field(f, "opacity").text) == int(k[1] == show) for k, f in zip(order, forms)
        )
        result[name] = dict(
            channel=channel, keys=len(forms), pivot=pivot, shape=check, tuning=tuning
        )
    waist = grid_info(doc, doc.meshes[cfg["waist"]])
    assert len(waist[1]) == 1 and ref(waist[1][0], "parameterGuid") == ref(
        doc.params[common], "guid"
    )
    assert set(doc.params) - previous == {c[1] for c in controls}
    dest.mkdir(parents=True)
    for sheet in spec["documents"]:
        psd = layers / sheet["file"]
        if sha(psd) != sheet["sha256"]:
            raise ValueError("PSD remplacé")
        shutil.copyfile(psd, dest / psd.name)
    # The original character PSD stays beside the CMO for editable reimport.
    origin = pattern.parent.parent / "jade_cubism_v005_r21_rig_only_v2.psd"
    shutil.copyfile(origin, dest / origin.name)
    model = dest / "Jade_Hiver_Etude.cmo3"
    summary = dict(
        source=sha(src),
        cmo=save_bindings(doc, model),
        params=len(doc.params),
        drawables=len(doc.meshes),
        panels=result,
    )
    (work / "montage.json").write_text(json.dumps(summary, indent=2) + "\n", "utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "config", "work", "dest"):
        p.add_argument(key, type=Path)
    assemble(**vars(p.parse_args()))
