"""Compile, preview or validate secondary hair motion without editing the model."""

import argparse
import base64
import json
import os
import tempfile
from pathlib import Path
import subprocess
import sys
from gesture.production import load, packed, write
from hair.builder import build
from hair.demo import synthetic
from hair.production import HERE, READERS, compile_profile, deliver, describe, source_frame


def review(spec, data, sample, *, textures=None, inserts=()):
    """Host option: bake local PNG pages and depth-sorted stills into a private preview.
    Files in the delivery bundle are never read from this page or the other way round.
    """
    meshes = {m["n"]: m for m in sample["geo"]}
    frame = {
        "spec": spec,
        "data": data,
        "sources": source_frame(data, sample),
        "layers": [[meshes[p["name"]].get(key, 0) for key in ("tex", "z")] for p in data["panels"]],
    }
    if textures:
        frame["pages"] = {
            page: "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
            for page, path in textures.items()
        }
        frame["inserts"] = inserts
    # The user can also choose textures at run time, with no network access.
    template = (HERE / "viewer.html").read_text("utf8")
    page = template.replace("/* solver */", (HERE / "strands.js").read_text("utf8"))
    page = page.replace("/* viewer */", (HERE / "viewer.js").read_text("utf8"))
    payload = packed(frame).decode().replace("<", r"\u003c").replace(">", r"\u003e")
    return page.replace("/* project */", payload).encode("utf8")


def stress(data, sample, fps, trace=None):
    cmd = ["node", str(HERE / "stress.mjs"), str(fps)]
    if trace:
        cmd.append(str(trace))
    result = subprocess.run(
        cmd,
        input=packed({"data": data, "sources": source_frame(data, sample)}),
        capture_output=True,
        check=False,
    )
    if result.returncode not in (0, 1) or not result.stdout:
        raise ValueError(result.stderr.decode("utf8", errors="replace")[:400])
    return json.loads(result.stdout)


def parity(data, sample, json_jar):
    """Compare every vertex of the JS and Java players using a local org.json JAR."""
    if not json_jar.is_file():
        raise ValueError("Provide the local org.json JAR")
    with tempfile.TemporaryDirectory(prefix="hair-jvm-") as out:
        subprocess.run(
            [
                "javac",
                "-encoding",
                "UTF-8",
                "-d",
                out,
                "-cp",
                str(json_jar),
                str(HERE / "StrandRig.java"),
                str(HERE / "qa/HairParity.java"),
            ],
            check=True,
        )
        cmd = ["node", str(HERE / "qa/parity.mjs"), out + os.pathsep + str(json_jar.resolve())]
        report = subprocess.run(
            cmd,
            input=packed({"data": data, "sources": source_frame(data, sample)}),
            stdout=subprocess.PIPE,
            check=True,
        )
        return json.loads(report.stdout)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("demo", "build", "verify", "review"))
    cli.add_argument("--profile", type=Path)
    cli.add_argument("--moc", type=Path)
    cli.add_argument("--core", type=Path)
    cli.add_argument("--cache", type=Path)
    cli.add_argument("--chromium", type=Path)
    cli.add_argument("--out", type=Path, required=True, help="Local output directory")
    cli.add_argument("--fps", type=int, default=60, choices=range(15, 241), metavar="FPS")
    cli.add_argument(
        "--trace", action="store_true", help="Save an offline motion-2d/v1 stress trace"
    )
    cli.add_argument(
        "--parity",
        type=Path,
        metavar="ORG_JSON_JAR",
        help="Run Java/JS comparisons with a local JDK and org.json",
    )
    args = cli.parse_args(argv)
    if args.action == "demo":
        spec, sample = synthetic()
        if args.profile:
            spec = load(args.profile)
        data = build(spec, sample)
    else:
        if not (args.profile and args.moc and args.core):
            cli.error("--profile, --moc and --core are required outside the demo")
        spec = load(args.profile)
        data, sample = compile_profile(
            args.profile, args.moc, args.core, cache=args.cache, browser=args.chromium
        )
    folder = args.out
    check = args.action == "verify"
    if not check:
        folder.mkdir(parents=True, exist_ok=True)
    if check and args.trace:
        cli.error("verify is read only")
    metrics = stress(data, sample, args.fps, folder / "strand-trace.json" if args.trace else None)
    if metrics["issues"]:
        print(json.dumps(metrics), file=sys.stderr)
        return 1
    if args.parity:
        metrics["parity"] = parity(data, sample, args.parity)
    if args.action in ("demo", "review"):
        write(folder / "Hair.html", review(spec, data, sample))
    if args.action in ("demo", "build", "verify"):
        deliver(data, folder / "hair.json", {name: folder / name for name in READERS}, check)
    print(json.dumps({"binding": describe(data), "stress": metrics}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
