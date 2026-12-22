"""Reproducible, fail-closed build, cache validation and post-export checks."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from descriptor import resources, use_adapter
from pattern import fingerprint, plan
from quality import material_check, measure_export, read, require, sha
from rig import build as rig_model
from vts_pack import save


HERE = Path(__file__).resolve().parent


def inputs(profile, adapter):
    files = [HERE/name for name in ("layers.mjs", "tone.mjs", "pattern.py", "quality.py", "rig.py", "extend.py", "cubism_document.py",
                                     "requirements.txt", "package-lock.json")]
    if adapter:
        files += [adapter/"wardrobe_adapter.py", *sorted(adapter.glob("cmo3_*.py"))]
    return fingerprint({"plan": plan(profile)["digest"], "tools": {p.name: sha(p) for p in files}})


def inventory(folder):
    return {f.name: sha(f) for f in sorted(folder.iterdir()) if f.is_file() and f.name != "receipt.json"}


def receipt(folder, key=None):
    data = read(folder/"receipt.json")
    require(data["version"] == 1 and (key is None or data["key"] == key),
            "Profile or tools changed. Choose a new staging folder.")
    require(inventory(folder) == data["hashes"], "Staged files changed. Preserve them and use a new folder.")
    return data


def prepare(profile_path, dest, adapter=None):
    profile_path = profile_path.resolve(strict=True)
    spec = read(profile_path)
    if adapter:
        use_adapter(adapter)
    start = perf_counter()
    key = inputs(profile_path, adapter)
    if dest.exists():
        return {**receipt(dest, key)["result"], "reuse": True, "seconds": round(perf_counter()-start, 3)}
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="cut-", dir=dest.parent) as tmp:
        folder = Path(tmp)/"candidate"
        job = subprocess.run(["node", str(HERE/"layers.mjs"), str(profile_path), str(folder)],
                             capture_output=True, encoding="utf-8", timeout=600)
        if job.returncode:
            details = next((x for x in job.stderr.splitlines() if "Error:" in x), "Check node and npm ci")
            raise ValueError(details[:240])
        report = material_check(folder)
        fitted = plan(profile_path)
        save(folder/"fit.json", fitted)
        result = {"panels": report["panels"], "seams": report["seams"], "sheets": report["documents"],
                  "states": len(fitted["catalogue"]), "plan": fitted["digest"]}
        if report["edgePx"]:
            result["edgePx"] = report["edgePx"]
        if adapter:
            cmo = folder/(spec["output"]+".cmo3")
            source = (profile_path.parent/spec["source"]).resolve(strict=True)
            rig = rig_model(source, folder, cmo)
            save(folder/"rig.json", rig)
            result.update(cmo=cmo.name, sha256=rig["output"], vertices=sum(p.get("vertices", 0)
                                                                        for p in rig["pieces"].values()))
        require(inputs(profile_path, adapter) == key, "Inputs changed during build")
        require(not dest.exists(), "Destination appeared during build")
        save(folder/"receipt.json", {"version": 1, "key": key, "result": result, "hashes": inventory(folder)})
        folder.rename(dest)
        return {**result, "reuse": False, "seconds": round(perf_counter()-start, 3)}


def verify(profile_path, folder, manifest, core, *, runtime=True):
    """The bare native export can lack external motions, physics and expressions."""
    spec = read(profile_path)
    original = (profile_path.parent/spec["model"]).resolve(strict=True)
    fitted = plan(profile_path)
    require(fitted["digest"] == receipt(folder)["result"]["plan"], "Stale build or different profile")
    report = {"version": 1, "type": "RenderReport", "materials": material_check(folder),
              "export": measure_export(folder, manifest, original, core.resolve(strict=True), spec.get("poses")),
              "package": resources(manifest), "kind": "runtime" if runtime else "raw-editor",
              "scope": ["static geometry", "opacity", "ordered switches"]}
    if runtime:
        old = read(original)["FileReferences"]
        new = read(manifest)["FileReferences"]
        for key in ("Physics", "Pose", "UserData"):
            if key in old:
                require(key in new and sha(original.parent/old[key]) == sha(manifest.parent/new[key]),
                        "Changed "+key)
        for group, clips in old.get("Motions", {}).items():
            current = new.get("Motions", {}).get(group, [])
            require(len(current) >= len(clips), "Missing motions "+group)
            for i, clip in enumerate(clips):
                require(sha(original.parent/clip["File"]) == sha(manifest.parent/current[i]["File"]),
                        f"Changed motion {group}/{i}")
        expressions = {e["Name"]: e["File"] for e in new.get("Expressions", [])}
        for e in old.get("Expressions", []):
            require(e["Name"] in expressions and sha(original.parent/e["File"]) ==
                    sha(manifest.parent/expressions[e["Name"]]), "Changed expression "+e["Name"])
        require(read(original).get("Groups") == read(manifest).get("Groups"), "Changed runtime groups")
        for index, file in enumerate(old["Textures"]):
            allowed = {sha(original.parent/file)}
            override = spec.get("delivery", {}).get("textures", {}).get(str(index))
            if override:
                allowed.add(override["sha256"])
            require(sha(manifest.parent/new["Textures"][index]) in allowed, f"Unexpected texture {index}")
    return report
