"""Model observations for an owner-supplied project. Requires no editor session."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from cubism_document import Document, field, ref
from pattern import asset
from quality import read, require, sha
from rig import grid_info, positions


def use_adapter(path):
    """Only import code explicitly designated by CLI or by the operator's environment."""
    if not path or not (Path(path)/"wardrobe_adapter.py").is_file():
        raise ValueError("Provide the trusted project adapter directory with --adapter")
    sys.path.insert(0, str(Path(path).resolve()))


def resources(manifest):
    refs = read(manifest)["FileReferences"]
    root = manifest.parent
    files = [refs["Moc"], *refs["Textures"]]
    files += [refs[k] for k in ("DisplayInfo", "Physics", "Pose", "UserData") if k in refs]
    motions = {k: len(v) for k, v in refs.get("Motions", {}).items()}
    gestures = [clip for clips in refs.get("Motions", {}).values() for clip in clips]
    files += [clip[k] for clip in gestures for k in ("File", "Sound") if clip.get(k)]
    files += [e["File"] for e in refs.get("Expressions", [])]
    for name in files:
        p = (root/name).resolve(strict=True)
        require(p.is_relative_to(root.resolve()) and p.is_file(), "External resource "+name)
        asset(p)
    physics = read(root/refs["Physics"]) if refs.get("Physics") else {}
    return {"moc": sha(root/refs["Moc"]), "pages": len(refs["Textures"]), "motions": motions,
            "expressions": [e["Name"] for e in refs.get("Expressions", [])],
            "physicsGroups": len(physics.get("PhysicsSettings", [])), "files": len(set(files))}


def inspect(profile_path, adapter=None, core=None):
    config = read(profile_path)
    root = profile_path.parent
    rig = config["rig"]
    model = (root/config["model"]).resolve()
    seen, missing = {}, []
    if model.is_file():
        seen["runtime"] = resources(model)
        if core:
            from core_review import CoreModel
            moc = model.parent/read(model)["FileReferences"]["Moc"]
            runtime = CoreModel(moc, core.resolve(strict=True))
            seen["neutralVisible"] = [d.name for d in runtime.drawables({})[0] if d.opacity > 0]
            seen["runtimeParameters"] = runtime.param_ids
    else:
        missing.append("reference manifest")
    source = (root/config["source"]).resolve()
    if not source.is_file() or not adapter:
        missing.append("editable source or adapter")
    else:
        use_adapter(adapter)
        require(sha(asset(source)) == rig["sourceSha256"], "Source CMO3 changed")
        doc = Document(source, rig["selector"]["id"])
        canvas = field(doc.root, "canvas")
        canvas_size = [int(field(canvas, k).text) for k in ("pixelWidth", "pixelHeight")]
        require(canvas_size == rig["canvas"], "Canvas changed")
        seen.update(canvas=canvas_size, parameters=list(doc.params), artMeshes=list(doc.meshes),
                    parts=list(doc.parts), deformers=len(doc.shared.findall("CDeformerGuid")),
                    pages=len(doc.collection("_textureAtlases")))
        seen["textureSources"] = [{"name": Path(n.text).name, "available": (source.parent/n.text).is_file()}
                                  for n in doc.root.iter() if n.get("xs.n") == "psdFile" and n.text]
        require(rig["selector"]["from"] in doc.params and
                (rig["selector"]["id"] in doc.params) == ("extend" in rig),
                "Selector presence must match the extension mode")
        names = {p["rig"]["donor"] for s in config["sheets"] for p in s["pieces"]}
        names.update([*rig.get("original", []), *rig.get("extend", {}).get("visible", []), rig["template"], *rig["regions"].values()])
        seen["donors"] = {}
        for name in sorted(names):
            require(name in doc.meshes, "Missing donor "+name)
            m = doc.meshes[name]
            _, bindings, _, forms, neutral = grid_info(doc, m)
            xy = positions(m)
            params = {ref(t, "guid"): k for k, t in doc.params.items()}
            seen["donors"][name] = {
                "box": np.r_[np.min(xy, axis=0), np.max(xy, axis=0)].round(2).tolist(),
                "deformer": doc.ids[ref(m, "targetDeformerGuid")].get("note", ""),
                "order": int(float(field(forms[neutral], "drawOrder").text)), "vertices": len(xy),
                "parameters": [params[ref(b, "parameterGuid")] for b in bindings], "forms": len(forms)}
    return {"type": "BodyRigDescriptor", "version": 1, "profile": config["profile"],
            "observed": seen, "declared": {"regions": rig["regions"], "landmarks": rig.get("landmarks", {})},
            "unavailable": missing, "untested": ["animation playback", "other models"]}
