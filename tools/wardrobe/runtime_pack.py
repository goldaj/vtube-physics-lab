"""Stage the runtime from an unmodified reference tree and a raw Cubism export."""
from __future__ import annotations

from pathlib import Path
import json
import re
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory

from descriptor import resources
from quality import read, require, sha
from vts_pack import local, save


def references(refs):
    for key in ("Moc", "DisplayInfo", "Physics", "Pose", "UserData"):
        if key in refs:
            yield refs[key]
    yield from refs["Textures"]
    for entry in refs.get("Expressions", []):
        yield entry["File"]
    for group in refs.get("Motions", {}).values():
        for entry in group:
            yield entry["File"]
            if entry.get("Sound"):
                yield entry["Sound"]


def material(manifest, layout, mapping, art, dest):
    """Make a standalone runtime using existing geometry and one registered page."""
    require(not dest.exists(), "Use a new destination")
    spec, recipe = read(manifest), read(mapping)
    refs = spec["FileReferences"]
    resources(manifest)
    require(sha(local(manifest.parent, refs["Moc"])) == recipe["mocSha256"], "Rig mismatch")
    index = recipe["page"]
    require(type(index) is int and 0 <= index < len(refs["Textures"]), "Invalid page")
    page = refs["Textures"][index]
    require(list(references(refs)).count(page) == 1, "Ambiguous texture page")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="material-", dir=dest.parent) as tmp:
        candidate = Path(tmp)/"candidate"
        candidate.mkdir()
        for relative in sorted(set(references(refs))):
            src = local(manifest.parent, relative)
            output = (candidate/relative).resolve()
            require(output.is_relative_to(candidate.resolve()) and not output.exists(), "Invalid runtime path")
            output.parent.mkdir(parents=True, exist_ok=True)
            if relative == page:
                cmd = ["node", str(Path(__file__).with_name("material.mjs")), str(mapping), str(layout),
                       str(src), str(art), str(output)]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                require(proc.returncode == 0, "Registration failed. Check hashes, map and source coverage.")
                result = json.loads(proc.stdout)
                require(result["sha256"] == sha(output), "Texture changed during assembly")
            else:
                copyfile(src, output)
        name = manifest.name
        copyfile(manifest, candidate/name)
        resources(candidate/name)
        candidate.rename(dest)
    return {**result, "page": index, "manifest": name, "mocSha256": recipe["mocSha256"]}


def stage(profile_path, raw, dest, tag):
    """Reuse known pages, retain relative paths and isolate new data. No repository mutation."""
    require(not dest.exists(), "Use a new staging directory")
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", tag), "Invalid release tag")
    profile = read(profile_path)
    base = (profile_path.parent/profile["model"]).resolve(strict=True)
    spec = read(base)
    before = spec["FileReferences"]
    delivery = profile["delivery"]
    name = Path(delivery["manifest"]).name
    require(name.endswith(".model3.json"), "Missing runtime filename")
    prefix = name.removesuffix(".model3.json")
    after = read(raw)["FileReferences"]
    resources(base)
    resources(raw)
    require(set(before) <= {"Moc", "Textures", "Expressions", "Motions", "DisplayInfo", "Physics", "Pose",
                            "UserData"}, "Unknown reference type in the base runtime")
    require(len(after["Textures"]) == len(before["Textures"])+1, "Expected exactly one new texture page")
    require("DisplayInfo" in after, "Enable display information in the SDK export")
    for index, file in enumerate(before["Textures"]):
        expected = delivery.get("textures", {}).get(str(index))
        digest = expected["sha256"] if expected else sha(local(base.parent, file))
        require(sha(local(raw.parent, after["Textures"][index])) == digest, f"Original page {index} changed")
    moc = local(raw.parent, after["Moc"])
    folder = f"mobile/{tag}-{sha(moc)[:10]}"
    active = {name: local(base.parent, name) for name in references(before)}
    for name_key, suffix in (("Moc", ".moc3"), ("DisplayInfo", ".cdi3.json")):
        if name_key in before:
            del active[before[name_key]]
        file = f"{folder}/{prefix}{suffix}"
        require(file not in active, "Filename collision")
        active[file] = local(raw.parent, after[name_key])
        before[name_key] = file
    page = f"{folder}/texture_{len(before['Textures']):02d}.png"
    require(page not in active, "Texture collision")
    active[page] = local(raw.parent, after["Textures"][-1])
    before["Textures"].append(page)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="runtime-", dir=dest.parent) as tmp:
        candidate = Path(tmp)/"candidate"
        candidate.mkdir()
        for relative, src in active.items():
            output = (candidate/relative).resolve()
            require(output.is_relative_to(candidate.resolve()) and not output.exists(), "Invalid runtime path")
            output.parent.mkdir(parents=True, exist_ok=True)
            copyfile(src, output)
        save(candidate/name, spec)
        result = resources(candidate/name)
        result["manifest"] = name
        result["binaries"] = {key: {"bytes": active[key].stat().st_size, "sha256": sha(active[key])}
                              for key in [before["Moc"], *before["Textures"]]}
        require(not dest.exists(), "Destination appeared during build")
        candidate.rename(dest)
        return result
