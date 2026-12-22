"""Stage the runtime from an unmodified reference tree and a raw Cubism export."""
from __future__ import annotations

from pathlib import Path
import json
import re
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory

from descriptor import resources
from quality import material_check, read, require, sha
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
    recipe = read(mapping)
    return _derive(manifest, recipe["page"], dest, "material.mjs", (mapping, layout, art),
                   expected_moc=recipe["mocSha256"])


def retouch(manifest, before, after, dest, index, pieces, tag):
    """Reapply an opaque interior correction to the same exported rig."""
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", tag), "Invalid release tag")
    for folder in (before, after):
        material_check(folder)
    return _derive(manifest, index, dest, "retouch.mjs", (before, after, json.dumps(pieces)), tag=tag)


def _derive(manifest, index, dest, script, args, *, expected_moc=None, tag=None):
    require(not dest.exists(), "Use a new destination")
    spec = read(manifest)
    refs = spec["FileReferences"]
    resources(manifest)
    moc = sha(local(manifest.parent, refs["Moc"]))
    if tag is None:
        require(moc == expected_moc, "Rig mismatch")
    require(type(index) is int and 0 <= index < len(refs["Textures"]), "Invalid page")
    page = refs["Textures"][index]
    require(list(references(refs)).count(page) == 1, "Ambiguous texture page")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="material-", dir=dest.parent) as tmp:
        candidate = Path(tmp)/"candidate"
        candidate.mkdir()
        texture = Path(tmp)/"page.png"
        cmd = ["node", str(Path(__file__).with_name(script)), str(args[0]), str(args[1]),
               str(local(manifest.parent, page)), str(args[2]), str(texture)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode:
            if tag:
                reason = next((s for s in proc.stderr.splitlines() if s.startswith("Error:")), "")
                raise ValueError("Retouch refused. "+reason[:140])
            raise ValueError("Registration failed. Check hashes, map and source coverage.")
        result = json.loads(proc.stdout)
        require(result["sha256"] == sha(texture), "Texture changed during assembly")
        new_page = page if not tag else f"mobile/{tag}-{result['sha256'][:10]}/{Path(page).name}"
        for relative in sorted(set(references(refs))):
            src = texture if relative == page else local(manifest.parent, relative)
            output = (candidate/(new_page if relative == page else relative)).resolve()
            require(output.is_relative_to(candidate.resolve()) and not output.exists(), "Invalid runtime path")
            output.parent.mkdir(parents=True, exist_ok=True)
            copyfile(src, output)
        name = manifest.name
        if tag:
            refs["Textures"][index] = new_page
            save(candidate/name, spec)
        else:
            copyfile(manifest, candidate/name)
        require(sha(local(candidate, refs["Moc"])) == moc and sha(local(candidate, new_page)) == result["sha256"],
                "Changed runtime during copy")
        resources(candidate/name)
        require(not dest.exists(), "Destination appeared during assembly")
        candidate.rename(dest)
    return {**result, "page": index, "manifest": name, "mocSha256": moc}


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
        # Optional dressing-only fronts share their original UVs. Keep both
        # the editor export and every original page byte-for-byte unchanged.
        if "openFronts" in delivery:
            config = delivery["openFronts"]
            index = config["sourcePage"]
            require(type(index) is int and 0 <= index < len(before["Textures"])-1,
                    "Invalid source page for open fronts")
            source = active[before["Textures"][index]]
            staged = Path(tmp)/"fronts.png"
            subprocess.run(["node", str(Path(__file__).with_name("fronts.mjs")), json.dumps(config),
                            str(source), str(active[page]), str(staged)], check=True, timeout=120)
            active[page] = staged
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
