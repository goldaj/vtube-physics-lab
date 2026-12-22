"""Small stable CLI. A single JSON line on stdout, optional detailed files on disk."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from descriptor import inspect
from factory import prepare, verify
from pattern import brief_report, catalogue, compose, plan, revise
from quality import impact, material_check, read, require
from runtime_pack import material, retouch, stage
from trace_panels import scan
from vts_pack import bundle, save, validate


def parser():
    top = argparse.ArgumentParser(description=__doc__)
    top.add_argument("--profile", default=os.environ.get("WARDROBE_PROFILE"), type=Path)
    top.add_argument("--adapter", default=os.environ.get("WARDROBE_ADAPTER"), type=Path,
                     help="Trusted local directory containing wardrobe_adapter.py")
    top.add_argument("--core", default=os.environ.get("WARDROBE_CORE"), type=Path,
                     help="Installed Cubism Core library")
    top.add_argument("--report", type=Path, help="New detailed JSON file. Stdout stays short.")
    actions = top.add_subparsers(dest="action", required=True)
    for name in ("inspect", "plan", "catalogue"):
        actions.add_parser(name)
    actions.add_parser("pieces").add_argument("state")
    compare = actions.add_parser("impact", help="Find affected outfits from two layers.json files")
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)
    compare.add_argument("--only", metavar="STATE", help="Reject changes to other outfits")
    trace = actions.add_parser("scan")
    trace.add_argument("art", type=Path)
    trace.add_argument("--box", nargs=4, type=int, metavar=("X", "Y", "RIGHT", "BOTTOM"))
    trace.add_argument("--alpha", type=int, default=64)
    trace.add_argument("--rgb", nargs=6, type=int)
    trace.add_argument("--minimum", type=int, default=36)
    trace.add_argument("--tolerance", type=float, default=2)
    brief = actions.add_parser("brief")
    brief.add_argument("file", type=Path, nargs="?")
    add = actions.add_parser("compose")
    add.add_argument("brief", type=Path)
    add.add_argument("addition", type=Path)
    add.add_argument("new_profile", type=Path)
    edit = actions.add_parser("revise", help="Replace selected panels from one aligned drawing")
    edit.add_argument("art", type=Path)
    edit.add_argument("new_profile", type=Path)
    edit.add_argument("pieces", nargs="+", metavar="PANEL")
    edit.add_argument("--output", required=True, help="New Cubism document name without extension")
    edit.add_argument("--brief", type=Path, help="Revised brief for an existing outfit")
    for name in ("layers", "build", "check", "check-vts"):
        actions.add_parser(name).add_argument("folder", type=Path)
    qa = actions.add_parser("verify")
    qa.add_argument("folder", type=Path)
    qa.add_argument("--manifest", type=Path)
    qa.add_argument("--raw", action="store_true", help="Editor export only, without runtime motions")
    runtime = actions.add_parser("runtime")
    runtime.add_argument("raw", type=Path)
    runtime.add_argument("folder", type=Path)
    runtime.add_argument("--tag", required=True, help="Short release identifier, e.g. outfits-v1")
    alt = actions.add_parser("material", help="Register one alternate texture on an existing rig")
    alt.add_argument("mapping", type=Path)
    alt.add_argument("layout", type=Path)
    alt.add_argument("art", type=Path)
    alt.add_argument("folder", type=Path)
    alt.add_argument("--manifest", type=Path)
    patch = actions.add_parser("retouch", help="Update opaque panel interiors without changing the rig")
    patch.add_argument("before", type=Path)
    patch.add_argument("after", type=Path)
    patch.add_argument("folder", type=Path)
    patch.add_argument("pieces", nargs="+", metavar="PANEL")
    patch.add_argument("--page", type=int, required=True)
    patch.add_argument("--tag", required=True)
    patch.add_argument("--manifest", type=Path)
    pack = actions.add_parser("vts")
    pack.add_argument("folder", type=Path)
    pack.add_argument("--manifest", type=Path)
    pack.add_argument("--zip", type=Path)
    render = actions.add_parser("render")
    render.add_argument("out", type=Path)
    render.add_argument("--manifest", type=Path)
    render.add_argument("--layers", type=Path, help="Preview before editor export using base rig")
    render.add_argument("--state", required=True, help="Stable state ID from catalogue")
    render.add_argument("--param", action="append", default=[])
    render.add_argument("--pose", help="Named static pose from the model profile")
    render.add_argument("--scale", type=float, default=.23)
    render.add_argument("--crop", type=int, nargs=4)
    render.add_argument("--bg", default="#f6f1ec")
    return top


def run(a):
    action = a.action
    if a.report:
        require(not a.report.exists(), "Use a new report filename")
    if action == "impact":
        data = impact(read(a.before), read(a.after), a.only)
        return {"states": data["states"], "pieces": list(data["changed"]),
                "repacked": len(data["repacked"])}, data
    if action not in ("scan", "check", "check-vts"):
        require(a.profile, "Provide --profile or set WARDROBE_PROFILE")
        path = a.profile.resolve(strict=True)
        p = read(path)
    if action in ("render", "verify"):
        require(a.core and a.core.is_file(), "Provide --core or set WARDROBE_CORE")
    if action in ("render", "verify", "vts", "material", "retouch"):
        if action == "render" and a.layers:
            require(not a.manifest, "Select a raw pattern or an exported manifest")
            manifest = path.parent/p["model"]
        else:
            manifest = a.manifest or path.parent/p["delivery"]["manifest"]
        manifest = manifest.resolve(strict=True)

    if action == "scan":
        data = scan(a.art, a.box, a.alpha, a.rgb, a.minimum, a.tolerance)
        parts = data["components"]
        return {"sha256": data["sha256"], "size": data["size"], "count": len(parts),
                "boxes": [g["box"] for g in parts[:12]], "review": sum(g["review"] for g in parts)}, data
    if action == "inspect":
        data = inspect(path, a.adapter, a.core)
        seen = data["observed"]
        short = {k: len(v) if isinstance(v, list) else v for k, v in seen.items() if k != "donors"}
        return {**short, "regions": list(data["declared"]["regions"]), "unavailable": data["unavailable"]}, data
    if action == "brief":
        data = brief_report(p, read(a.file or path.parent/p["brief"]))
        return data, data
    if action == "catalogue":
        data = {"selector": p["rig"]["selector"]["id"], "options": catalogue(p["rig"])}
        if accessory := p["rig"].get("extend", {}).get("accessory"):
            data["accessory"] = {"selector": accessory["selector"]["id"], "options": catalogue(accessory)}
        return data, data
    if action == "pieces":
        rig = p["rig"]
        index = rig["selector"]["states"].index(a.state)
        fitted = plan(path)
        panels = [entry for entry in fitted["panels"] if "selector" not in entry and index in entry["show"]]
        extension = rig.get("extend")
        if extension:
            require(index == len(rig["selector"]["states"])-1, "Use that garment's source profile for its pieces")
            original = extension["visible"]
        else:
            original = [key for key in rig["original"] if index in fitted["visibility"][key]]
        seams = [[a, b] for a, b, i in fitted["seams"] if index == i]
        data = {"version": 1, "type": "GarmentDescriptor", "state": a.state,
                "panels": panels, "seams": seams, "regions": rig["regions"],
                "original": original,
                "reuse": [p["id"] for p in panels]}
        return {"state": a.state, "reuse": data["reuse"], "original": data["original"],
                "seams": len(seams)}, data
    if action in ("compose", "revise"):
        require(not a.new_profile.exists() and a.new_profile.parent.resolve() == path.parent,
                "Choose a new profile next to the original")
        if action == "revise":
            data = revise(path, a.art, a.pieces, a.output, brief_path=a.brief)
        else:
            data = compose(path, a.brief.resolve(strict=True), read(a.addition))
        # Verify in memory against material files before publishing a new profile.
        fitted = plan(path, profile=data)
        save(a.new_profile, data)
        if action == "revise":
            affected = {i for key in a.pieces for i in fitted["visibility"][key]}
            return {"revised": a.pieces, "states": [fitted["catalogue"][i]["id"] for i in sorted(affected)],
                    "plan": fitted["digest"]}, fitted
        return {"state": fitted["catalogue"][-1], "panels": len(fitted["panels"])}, fitted
    if action == "plan":
        data = plan(path)
        return {"plan": data["digest"], "sheets": len(p["sheets"]), "panels": len(data["panels"]),
                "seams": len(data["seams"]), "hide": len(data["original"]), "states": data["catalogue"]}, data
    if action == "build":
        require(a.adapter, "Specify the owner's adapter via --adapter or WARDROBE_ADAPTER")
        data = prepare(path, a.folder, a.adapter.resolve(strict=True))
    elif action == "layers":
        data = prepare(path, a.folder)
    elif action == "check":
        data = material_check(a.folder)
    elif action == "verify":
        data = verify(path, a.folder, manifest, a.core, runtime=not a.raw)
        return {**data["export"], "kind": data["kind"], "physics": data["package"]["physicsGroups"],
                "motions": sum(data["package"]["motions"].values())}, data
    elif action == "material":
        data = material(manifest, a.layout, a.mapping, a.art, a.folder)
    elif action == "retouch":
        data = retouch(manifest, a.before, a.after, a.folder, a.page, a.pieces, a.tag)
    elif action == "runtime":
        data = stage(path, a.raw.resolve(strict=True), a.folder, a.tag)
        return {k: data[k] for k in ("manifest", "moc", "files", "pages", "physicsGroups")}, data
    elif action == "vts":
        data = bundle(path, manifest, a.folder, a.zip)
    elif action == "check-vts":
        data = validate(a.folder, read(a.profile) if a.profile else None)
    elif action == "render":
        require(not a.out.exists(), "Choose a new PNG file")
        require(0 < a.scale <= 2 and a.out.suffix.lower() == ".png", "Invalid render scale or filename")
        selector = p["rig"]["selector"]
        state = selector["states"].index(a.state)
        args = [sys.executable, "-B", str(Path(__file__).with_name("preview.py")), str(manifest),
                "--core", str(a.core), "--out", str(a.out), "--scale", str(a.scale), "--bg", a.bg]
        if a.layers:
            args += ["--layers", str(a.layers), "--state", str(state)]
        else:
            args += ["--param", selector["id"]+"="+str(state)]
        if a.crop:
            args += ["--crop", *map(str, a.crop)]
        pose = p["poses"][a.pose] if a.pose else {}
        for item in [*(f"{key}={value}" for key, value in pose.items()), *a.param]:
            require(item.split("=")[0] != selector["id"], "Use --state for outfit selection")
            args += ["--param", item]
        proc = subprocess.run(args, capture_output=True, encoding="utf-8", timeout=600)
        if proc.returncode:
            raise ValueError(proc.stderr.strip().splitlines()[-1] if proc.stderr else "Render failed")
        data = json.loads(proc.stdout)
    else:
        raise ValueError("Unsupported action")
    return data, data


def main():
    args = parser().parse_args()
    try:
        summary, data = run(args)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            save(args.report, data)
        result = {"ok": True, **summary}
    except (OSError, ValueError, TypeError, KeyError, ImportError, StopIteration, IndexError,
            subprocess.SubprocessError) as error:
        result = {"ok": False, "error": type(error).__name__, "detail": str(error)[:250]}
    print(json.dumps(result, separators=(",", ":"), ensure_ascii=True, allow_nan=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
