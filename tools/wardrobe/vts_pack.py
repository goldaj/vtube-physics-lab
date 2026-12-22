"""Assemble a separate, relocatable VTube Studio model from an exported manifest.

Only use a distributable, model-specific VTS template supplied by the owner.
Do not enumerate or change profiles in a running installation.
"""
from __future__ import annotations

import json
import re
import uuid
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from cubism_document import checked
from quality import read, require, sha


def save(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def local(root, name):
    file = (root/name).resolve(strict=True)
    require(file.is_relative_to(root.resolve()) and file.is_file(), "External reference "+name)
    with file.open("rb") as stream:
        require(not stream.read(80).startswith(b"version https://git-lfs"), "Run git lfs pull for "+name)
    return file


def switches(profile):
    rig = profile["rig"]
    selector = rig["selector"]
    yield selector["id"], selector["name"], rig["labels"], range(len(selector["states"]))
    if rig.get("hairLabels"):
        yield rig["hair"], rig.get("hairName", "Hair"), rig["hairLabels"], rig["hairStates"]
    accessory = rig.get("extend", {}).get("accessory")
    if accessory:
        clip = accessory["selector"]
        yield clip["id"], clip["name"], accessory.get("labels", clip["states"]), range(len(clip["states"]))


def portable(profile_path, manifest, directory, name):
    profile = read(profile_path)
    delivery = profile["delivery"]
    require(re.fullmatch(r"[a-zA-Z0-9_-]+", name), "Use a portable model name")
    template = (profile_path.parent/delivery["vtsTemplate"]).resolve(strict=True)
    settings = read(template)
    require(settings.get("ModelFolder") == "<VTS_MODEL_BASE_PATH_PLACEHOLDER>",
            "Use a portable project VTS template, not an installed user profile")
    source = manifest.parent
    doc = read(manifest)
    refs = doc["FileReferences"]
    # Reject unnoticed resource types rather than silently producing broken relative links.
    supported = {"Moc", "DisplayInfo", "Textures", "Expressions", "Motions", "Physics", "Pose", "UserData"}
    require(not set(refs)-supported, f"Unsupported file types: {sorted(set(refs)-supported)}")
    moc_digest = sha(local(source, refs["Moc"]))
    namespace = uuid.uuid5(uuid.NAMESPACE_URL, f"{name}/{moc_digest}")
    written = {}

    def copy(path, target):
        key = target.casefold()
        if key in written:
            require(written[key] == (target, path), "Ambiguous filename "+target)
            return target
        dest = directory/target
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as file:
            file.write(path.read_bytes())
        written[key] = (target, path)
        return target

    for key, suffix in (("Moc", ".moc3"), ("DisplayInfo", ".cdi3.json"), ("Physics", ".physics3.json"),
                        ("Pose", ".pose3.json"), ("UserData", ".userdata3.json")):
        if key in refs:
            refs[key] = copy(local(source, refs[key]), name+suffix)
    overrides = delivery.get("textures", {})
    require(set(overrides) <= {str(i) for i in range(len(refs["Textures"]))}, "Unknown override page")
    for i, original in enumerate(refs["Textures"]):
        entry = overrides.get(str(i))
        texture = checked(profile_path.parent, entry) if entry else local(source, original)
        refs["Textures"][i] = copy(texture, f"{name}.textures/texture_{i:02d}.png")
    keys = settings["Hotkeys"]
    exp = next(k for k in keys if k["Action"] == "ToggleExpression")
    animation = next((k for k in keys if k["Action"] == "TriggerAnimation"), None)
    mapped = {k["File"]: k for k in keys}
    old_refs = read(local(template.parent, settings["FileReferences"]["Model"]))["FileReferences"]
    settings.update(Name=name, ModelID=namespace.hex, SavedActiveExpressions=[], Hotkeys=[])
    settings["FileReferences"] = {"Model": name+".model3.json", "Icon": "", "IdleAnimation": "",
                                  "IdleAnimationWhenTrackingLost": ""}

    def add_key(prototype, label, file, instant=False):
        key = deepcopy(prototype)
        asset = Path(file).name
        key.update(Name=label, File=asset, Folder="", IsGlobal=False, AutoCreated=False,
                   HotkeyID=uuid.uuid5(namespace, asset).hex, IsActive=True, DeactivateAfterKeyUp=False,
                   DeactivateAfterSeconds=False, Triggers={"Trigger1": "", "Trigger2": "", "Trigger3": "",
                                                          "ScreenButton": -1})
        require(not key.get("TwitchTriggers", {}).get("Active")
                and not key.get("SoundConfig", {}).get("SoundActive"), "Nonportable template action")
        if instant:
            key["FadeSecondsAmount"] = 0.0
        settings["Hotkeys"].append(key)

    expressions = refs.setdefault("Expressions", [])
    for entry in expressions:
        path = local(source, entry["File"])
        entry["File"] = copy(path, "expressions/"+path.name)
        add_key(mapped.get(path.name, exp), entry["Name"], path.name)
    for param, prefix, labels, values in switches(profile):
        require(len(labels) == len(values), "Mismatched switch labels")
        require(re.fullmatch(r"[A-Za-z0-9_]+", param), "Nonportable selector ID")
        for i, (label, value) in enumerate(zip(labels, values)):
            key = f"{param}_{i:02d}"
            file = "expressions/"+key+".exp3.json"
            (directory/"expressions").mkdir(exist_ok=True)
            data = {"Type": "Live2D Expression", "FadeInTime": 0, "FadeOutTime": 0,
                    "Parameters": [{"Id": param, "Value": value, "Blend": "Overwrite"}]}
            save(directory/file, data)
            expressions.append({"Name": key, "File": file})
            add_key(exp, prefix+" · "+label, file, True)

    for group, motions in refs.get("Motions", {}).items():
        old = old_refs.get("Motions", {}).get(group, [])
        for i, motion in enumerate(motions):
            path = local(source, motion["File"])
            motion["File"] = copy(path, path.name)
            if motion.get("Sound"):
                audio = local(source, motion["Sound"])
                motion["Sound"] = copy(audio, audio.name)
            if group == "Idle":
                if i == 0:
                    settings["FileReferences"]["IdleAnimation"] = path.name
                continue
            if animation:
                previous = mapped.get(Path(old[i]["File"]).name) if i < len(old) else None
                label = previous["Name"] if previous else f"{group} {i+1}"
                add_key(previous or animation, label, path.name)

    save(directory/(name+".model3.json"), doc)
    save(directory/(name+".vtube.json"), settings)
    return validate(directory, profile)


def check_switches(directory, profile, expressions, actions):
    """Validate the expressions separately from timing metadata saved by VTS."""
    data = {}
    for entry in expressions:
        key = Path(entry["File"]).name
        require(key not in data, "Duplicate expression file "+key)
        data[key] = entry
    fades = []
    for param, _, labels, values in switches(profile):
        require(len(labels) == len(values), "Mismatched switch labels")
        for i, value in enumerate(values):
            name = f"{param}_{i:02d}"
            file = name+".exp3.json"
            require(file in data and data[file]["Name"] == name, "Missing switch "+file)
            exp = read(local(directory, data[file]["File"]))
            expected = [{"Id": param, "Value": value, "Blend": "Overwrite"}]
            require(exp.get("Type") == "Live2D Expression" and exp.get("Parameters") == expected
                    and type(exp["Parameters"][0]["Value"]) in (int, float), "Invalid switch "+file)
            require(exp.get("FadeInTime") == exp.get("FadeOutTime") == 0, "Expression fade "+file)
            keys = [k for k in actions if k["File"] == file and k["Action"] == "ToggleExpression"
                    and k.get("IsActive")]
            require(keys, "No active toggle for "+file)
            for key in keys:
                fade = key.get("FadeSecondsAmount", 0)
                require(type(fade) in (int, float) and 0 <= fade < float("inf"), "Invalid fade "+file)
                fades.append(fade)
    return {"switchActions": len(fades), "maxHotkeyFadeMs": round(max(fades, default=0)*1000, 3)}


def validate(directory, profile=None):
    configs = list(directory.glob("*.vtube.json"))
    require(len(configs) == 1, "Expected a single VTube Studio profile")
    vts = read(configs[0])
    model = local(directory, vts["FileReferences"]["Model"])
    refs = read(model)["FileReferences"]
    files = [refs[k] for k in ("Moc", "DisplayInfo", "Physics", "Pose", "UserData") if k in refs]
    gestures = [m for motions in refs.get("Motions", {}).values() for m in motions]
    files += refs["Textures"] + [e["File"] for e in refs["Expressions"]]
    files += [m[k] for m in gestures for k in ("File", "Sound") if m.get(k)]
    for file in files:
        p = local(directory, file)
        if file.endswith(".json"):
            read(p)
    names = {Path(file).name.casefold() for file in files}
    actions = vts["Hotkeys"]
    require(len(set(files)) == len(names), "Conflicting basenames")
    require(len({k["HotkeyID"] for k in actions}) == len(actions), "Duplicate hotkey ID")
    for key in actions:
        require(key["File"].casefold() in names, "Dangling hotkey "+key["File"])
    idle = vts["FileReferences"]["IdleAnimation"]
    require(not idle or idle in files, "Missing idle")
    timings = check_switches(directory, profile, refs["Expressions"], actions) if profile is not None else {}
    return {"moc": sha(directory/refs["Moc"]), "textures": len(refs["Textures"]),
            "motions": len(gestures), "expressions": len(refs["Expressions"]),
            "hotkeys": len(actions), "files": len(set(files))+2, **timings}


def bundle(profile, manifest, dest, archive=None):
    """Validate before publishing. The destination must be a new model directory."""
    if dest.exists() or (archive and archive.exists()):
        raise FileExistsError("Choose a new model directory and archive")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="vts-", dir=dest.parent) as tmp:
        folder = Path(tmp)/dest.name
        folder.mkdir()
        report = portable(profile, manifest, folder, dest.name)
        if archive:
            staging = Path(tmp)/"candidate.zip"
            with ZipFile(staging, "x") as package:
                for file in sorted(p for p in folder.rglob("*") if p.is_file()):
                    info = ZipInfo(file.relative_to(tmp).as_posix())
                    package.writestr(info, file.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=2)
            with ZipFile(staging) as package:
                require(package.testzip() is None, "Damaged ZIP")
            archive.parent.mkdir(parents=True, exist_ok=True)
            with archive.open("xb") as target:
                target.write(staging.read_bytes())
            report["archiveSha256"] = sha(archive)
        folder.rename(dest)
        return report
