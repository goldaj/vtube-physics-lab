"""Profile-specific decisions live in JSON. Images and motions stay in the model owner's project."""
from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from pathlib import Path

from PIL import Image

from cubism_document import checked
from quality import expected_pieces, read, require, sha


ID = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,62}")
STATE = re.compile(r"[a-z][a-z0-9_-]{0,48}")


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def asset(file):
    with file.open("rb") as stream:
        require(not stream.read(80).startswith(b"version https://git-lfs"),
                "Git LFS content missing: "+file.name)
    return file


def brief_report(profile, brief):
    """Distinguish artistic questions from mechanical omissions Codex can resolve locally."""
    rig = profile["rig"]
    states = rig["selector"]["states"]
    questions, issues = [], []
    if not brief.get("model"):
        questions.append("Pour quel avatar souhaites-tu cette tenue ?")
    elif brief["model"] != profile["profile"]:
        questions.append("Le brief et le patron visent deux modèles différents. Lequel utiliser ?")
    if not str(brief.get("description", "")).strip() or (not brief.get("pieces") and
            not brief.get("palette") and not brief.get("materials") and not brief.get("artDirection")):
        questions.append("Quelle silhouette et quelles pièces souhaites-tu pour cette tenue ?")
    regions = rig.get("regions", {})
    if brief.get("visibility", "exclusive") != "exclusive":
        questions.append("Quelle tenue faut-il remplacer et quels accessoires doivent rester visibles ?")
    if brief.get("version") != 1 or not STATE.fullmatch(brief.get("id", "")) or not brief.get("label"):
        issues.append("brief.version/id/label")
    if brief.get("default", states[0]) != states[0]:
        issues.append("default differs from profile")
    if brief.get("base") and brief["base"] not in states:
        issues.append("unknown base")
    pieces = brief.get("pieces", [])
    if not pieces:
        issues.append("list pieces")
    for item in pieces:
        if not item.get("name") or item.get("fit") not in {"fitted", "free", "attached"}:
            issues.append("piece name or fit: "+str(item.get("name", "?")))
        if item.get("region") not in regions:
            issues.append("map region: "+str(item.get("region", "?")))
    missing_targets = set(brief.get("targets", []))-set(profile["targets"])
    if missing_targets:
        issues.append("unmapped targets: "+", ".join(sorted(missing_targets)))
    return {"ok": not (issues or questions), "questions": questions, "local": issues,
            "infer": [k for k in ("materials", "palette") if not brief.get(k)],
            "mode": "revise" if brief.get("id") in states else "new", "pieces": len(pieces)}


def catalogue(rig):
    names, labels = rig["selector"]["states"], rig["labels"]
    require(2 <= len(names) <= 16 and len(names) == len(set(names)) == len(labels), "Invalid state list")
    require(all(STATE.fullmatch(i) for i in names) and all(isinstance(t, str) and t.strip() for t in labels),
            "Invalid state ID or label")
    return [{"id": name, "label": labels[i], "value": i} for i, name in enumerate(names)]


def plan(profile_path, *, profile=None):
    p = read(profile_path) if profile is None else profile
    root = profile_path.parent
    rig = p["rig"]
    require(p["version"] == 1 and ID.fullmatch(p["output"]), "Invalid profile revision or output")
    catalogue(rig)
    require(ID.fullmatch(rig["selector"]["id"]) and len(rig["canvas"]) == 2, "Invalid rig")
    source = asset(root/p["source"])
    require(sha(source) == rig["sourceSha256"], "Source CMO3 changed")
    brief = read(root/p["brief"])
    diagnosis = brief_report(p, brief)
    require(diagnosis["ok"], "Brief: "+json.dumps(diagnosis, ensure_ascii=False))
    require(diagnosis["mode"] == "revise", "The requested outfit has no pattern yet. Use compose.")
    names, panel_ids, panels = set(), set(), []
    require(p["sheets"], "No sheets")
    for sheet in p["sheets"]:
        key = sheet["id"]
        require(ID.fullmatch(key) and key.casefold() not in names and sheet["pieces"], "Invalid sheet "+key)
        names.add(key.casefold())
        with Image.open(checked(root, sheet)) as image:
            require(image.format == "PNG" and list(image.size) == sheet["size"], "Image changed "+key)
        materials = set()
        for piece in sheet["pieces"]:
            key, binding = piece["id"], piece["rig"]
            if "art" in piece:
                art = piece["art"]
                require(isinstance(art, dict) and isinstance(art.get("file"), str)
                        and isinstance(art.get("sha256"), str), "Missing registered artwork "+key)
                item = art["file"], art["sha256"]
                if item not in materials:
                    with Image.open(checked(root, art)) as variant:
                        require(variant.format == "PNG" and list(variant.size) == sheet["size"],
                                "Misaligned replacement "+key)
                    materials.add(item)
            require(ID.fullmatch(key) and key.casefold() not in panel_ids, "Repeated panel "+key)
            panel_ids.add(key.casefold())
            require(ID.fullmatch(binding["part"]) and ID.fullmatch(binding["donor"]), "Invalid rig "+key)
            require(type(binding["order"]) is int and 0 <= binding["order"] <= 1000, "Invalid order "+key)
            require(type(binding.get("cell", 16)) is int and 3 <= binding.get("cell", 16) <= 128,
                    "Invalid mesh spacing "+key)
            require(len(set(binding["show"])) == len(binding["show"]), "Repeated visibility "+key)
            panels.append({"id": key, "sheet": sheet["id"], "registration": piece["transform"] if "transform" in piece else sheet["transform"],
                           **binding})
    visibility = expected_pieces({"rig": rig, "layers": [{"id": row["id"], "rig": row} for row in panels]})
    for a, b, state in rig.get("seams", []):
        require(a != b and state in visibility[a] and state in visibility[b], f"Undefined seam {a}/{b}")
    original = rig.get("original", [])
    if "extend" not in rig:
        require(original and len(original) == len(set(original)), "Original parts missing")
    result = {"version": 1, "type": "FitPlan", "profile": p["profile"], "source": rig["sourceSha256"],
              "catalogue": catalogue(rig), "panels": panels, "original": original,
              "seams": rig.get("seams", []), "selector": rig["selector"]["id"], "atlasSize": p["atlasSize"],
              "visibility": visibility, "brief": brief, "recipe": fingerprint(p)}
    if "extend" in rig:
        result["extend"] = rig["extend"]
        result["selectors"] = {p["id"]: p.get("selector", result["selector"]) for p in panels}
    result["digest"] = fingerprint(result)
    return result


def revise(profile_path, artwork, piece_ids, output, *, brief_path=None):
    """Repaint selected panels on one registered sheet. Keep IDs, bindings and state order."""
    profile = read(profile_path)
    root = profile_path.parent.resolve()
    require(ID.fullmatch(output) and output != profile["output"], "Choose a new output name")
    require(piece_ids and len(set(piece_ids)) == len(piece_ids), "Empty or repeated panel list")
    wanted = set(piece_ids)
    matches = [(s, piece) for s in profile["sheets"] for piece in s["pieces"] if piece["id"] in wanted]
    missing = wanted - {piece["id"] for _, piece in matches}
    require(not missing, "Unknown panels: "+", ".join(sorted(missing)))
    require(len({s["id"] for s, _ in matches}) == 1, "Use a single registered sheet per revision")
    image = artwork.resolve(strict=True)
    require(image.parent == root and image.is_file(), "Keep the new artwork next to its profile")
    mark = {"file": image.name, "sha256": sha(asset(image))}
    for _, piece in matches:
        piece["art"] = mark.copy()
    profile["output"] = output
    if brief_path is not None:
        brief = brief_path.resolve(strict=True)
        require(brief.parent == root, "Keep the brief beside its profile")
        key = read(brief)["id"]
        states = profile["rig"]["selector"]["states"]
        require(key in states and all(states.index(key) in part["rig"]["show"] for _, part in matches),
                "The revised panels must belong to the requested outfit")
        profile["brief"] = brief.name
    return profile


def compose(profile_path, brief_path, addition):
    """Append a state from new fitted panels and explicit reuse. Never renumber existing states."""
    p = read(profile_path)
    b = read(brief_path)
    require(profile_path.parent.resolve() == brief_path.parent.resolve(), "Keep the brief beside its profile")
    check = brief_report(p, b)
    require(check["ok"] and check["mode"] == "new", "Expected a new, mapped brief: "+json.dumps(check))
    require(addition["version"] == 1 and addition["id"] == b["id"], "Brief/pattern mismatch")
    rig = p["rig"]
    state = len(rig["selector"]["states"])
    rig["selector"]["states"].append(b["id"])
    rig["labels"].append(b["label"])
    catalogue(rig)
    require(ID.fullmatch(addition["output"]) and p["output"] != addition["output"], "Choose a new output name")
    p.update(output=addition["output"], brief=brief_path.name)
    shared = set(addition.get("reuse", []))
    copied = shared.copy()
    require(len(shared) == len(addition.get("reuse", [])), "Repeated reuse")
    for sheet in p["sheets"]:
        for piece in sheet["pieces"]:
            if piece["id"] in shared:
                piece["rig"]["show"].append(state)
                shared.remove(piece["id"])
    require(not shared, "Missing shared panels: "+",".join(sorted(shared)))
    require(addition["sheets"], "A new outfit needs at least one new sheet")
    for raw in addition["sheets"]:
        sheet = deepcopy(raw)
        image = asset(profile_path.parent/sheet["file"]).resolve(strict=True)
        require(image.parent == profile_path.parent.resolve(), "Artwork must be local to the pattern")
        with Image.open(image) as art:
            sheet.update(size=list(art.size), sha256=sha(image))
        for piece in sheet["pieces"]:
            binding = piece["rig"]
            if "region" in binding:
                donor = rig["regions"][binding.pop("region")]
                require(binding.get("donor", donor) == donor, "Conflicting donor")
                binding["donor"] = donor
            binding["show"] = [state]
        p["sheets"].append(sheet)
    inherited = [(a, b) for a, b, _ in rig.get("seams", []) if a in copied and b in copied]
    included = set()
    for first, second in [*inherited, *addition.get("seams", [])]:
        pair = frozenset((first, second))
        if pair not in included:
            rig.setdefault("seams", []).append([first, second, state])
            included.add(pair)
    if "atlasSize" in addition:
        p["atlasSize"] = addition["atlasSize"]
    return p
