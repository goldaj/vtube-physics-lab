"""CLI for a reusable Live2D body rig. Optional external SDK only for fresh sampling."""

from pathlib import Path
import argparse
import json
from gesture.production import bind, load, deliver, packed, write, produce
from gesture.builder import compile_motion
from gesture.check import diagnose, inspect_frames, joint_trace
from gesture.inspect_rig import inspect
from gesture.parity import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    ops = parser.add_subparsers(dest="action", required=True)
    for name in ("inspect", "build", "compose", "studio", "compare"):
        p = ops.add_parser(name)
        p.add_argument("--profile", type=Path, required=True)
        p.add_argument("--source", type=Path, required=True, help="Local CMO3")
        p.add_argument("--cache", type=Path)
        p.add_argument("--sample", type=Path, help="Re-use a saved neutral pose")
        p.add_argument("--moc", type=Path)
        p.add_argument("--core", type=Path)
        p.add_argument("--chromium", type=Path)
        if name == "inspect":
            p.add_argument("--save-sample", type=Path)
        if name == "compare":
            p.add_argument("--json-jar", required=True, type=Path)
            p.add_argument("--bundle", type=Path, required=True)
            p.add_argument("--work", type=Path)
        else:
            p.add_argument("-o", "--out", required=True, type=Path)
        if name in ("studio", "build", "compose"):
            p.add_argument("clips", nargs="+", type=Path)
        if name == "build":
            p.add_argument("--check", action="store_true")
        if name == "compose":
            p.add_argument("--mirror", action="store_true")
            p.add_argument("--speed", type=float, default=1.0)
            p.add_argument("--fps", type=int, default=40)
    for name in ("check", "sheet"):
        p = ops.add_parser(name)
        p.add_argument("file", type=Path)
        p.add_argument("-o", "--out", type=Path, required=True)
    p = ops.add_parser("trace", help="Export joint centers for an offline motion-2d/v1 comparison")
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--clip", required=True)
    p.add_argument("--step", type=int, default=25, help="milliseconds between samples")
    p.add_argument("--mirror", action="store_true")
    p.add_argument("-o", "--out", required=True, type=Path)
    p = ops.add_parser("demo", help="Create an editable example without a model or SDK")
    p.add_argument("-o", "--out", required=True, type=Path)
    p.add_argument("--json-jar", type=Path, help="Also compare Java and JS")
    p.add_argument("--articulated", action="store_true", help="Include a soft elbow and a draped sleeve")
    args = parser.parse_args()
    action = args.action
    if action == "trace":
        try:
            trace = joint_trace(load(args.bundle), args.clip, args.step, args.mirror)
            payload = packed(trace)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("xb") as stream:
                stream.write(payload)
        except (OSError, KeyError, TypeError, IndexError, ValueError, ArithmeticError) as error:
            parser.error(str(error))
        print(f'{len(trace["frames"])} frames, 6 bind-space joints')
        return
    if action == "demo":
        from gesture.demo import export

        print(json.dumps(export(args.out, args.json_jar, articulated=args.articulated)))
        return
    if action == "sheet":
        from gesture.views import sheet

        sheet(args.file, args.out)
        return
    if action == "check":
        report = inspect_frames(load(args.file))
        write(args.out, packed(report))
        print(f'{report["count"]} frames, {len(report["errors"])} issues')
        if report["errors"]:
            raise SystemExit(1)
        return
    profile = load(args.profile)
    if args.sample:
        if args.core or args.moc:
            parser.error("--sample replaces both --core and --moc")
        sample = load(args.sample)
        inventory = inspect(args.source, sample, args.cache)
    else:
        if not (args.core and args.moc):
            parser.error("Choose --sample or both --core and --moc")
        sample, inventory = bind(
            profile, args.source, args.moc, args.core, cache=args.cache, browser=args.chromium
        )
    if action == "inspect":
        write(args.out, packed(inventory))
        if args.save_sample:
            write(args.save_sample, packed(sample))
        print(
            json.dumps(
                {
                    "meshCount": len(inventory["drawables"]),
                    "parameters": len(inventory["parameters"]),
                    **inventory["differences"],
                }
            )
        )
        if any(inventory["differences"].values()):
            raise SystemExit(1)
        return
    if action == "compare":
        bundle = load(args.bundle)
        if bundle["export"] != sample["sha256"] or any(inventory["differences"].values()):
            raise ValueError("unmatched bind pose")
        compare(bundle, sample, args.json_jar, work=args.work)
        return
    clips = [load(path) for path in args.clips]
    data, metrics = produce(profile, clips, sample, inventory)
    if action == "build":
        deliver(data, args.out, check=args.check)
    elif action == "compose":
        compiled = {
            c["id"]: compile_motion(profile, c, sample, speed=args.speed, reflected=args.mirror, fps=args.fps)
            for c in clips
        }
        metrics["checks"] = diagnose(profile, compiled)
        write(args.out, packed(compiled))
    else:
        from gesture.views import studio

        studio(profile, clips, data, sample, args.out)
    print(json.dumps(metrics, ensure_ascii=False))


if __name__ == "__main__":
    main()
