"""Check the local wardrobe workspace without starting an editor or writing assets."""

import argparse
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--psd", type=Path, action="append", default=[],
                        help="Read a local PSD and report only canvas and layer counts.")
    args = parser.parse_args()
    errors = []
    report = {"python": sys.version.split()[0], "packages": {}, "psd": [], "errors": errors}
    if sys.version_info < (3, 11):
        errors.append("python:requires-3.11+")
    try:
        version = subprocess.check_output(
            ["node", "--version"], text=True, timeout=10, stderr=subprocess.DEVNULL
        ).strip().removeprefix("v")
        report["node"] = version
        if int(version.split(".")[0]) < 22:
            errors.append("node:requires-22+")
    except (OSError, ValueError, subprocess.SubprocessError):
        errors.append("node:unavailable")

    here = Path(__file__).resolve().parent
    expected_node = json.loads((here / "package.json").read_text("utf-8"))["dependencies"]
    report["modules"] = {}
    for package, version in expected_node.items():
        spec = here / "node_modules" / package / "package.json"
        resolved = json.loads(spec.read_text("utf-8"))["version"] if spec.is_file() else None
        report["modules"][package] = resolved
        if resolved != version:
            errors.append(f"{package}:expected-{version}")

    for line in Path(__file__).with_name("requirements.txt").read_text("utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, expected = line.split("==")
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = None
        report["packages"][name] = actual
        if actual != expected:
            errors.append(f"{name}:expected-{expected}")

    try:
        import numpy
        from PIL import Image
        from psd_tools import PSDImage
        import yaml
    except (ImportError, OSError) as exc:
        errors.append(f"dependencies:{type(exc).__name__}")
    else:
        for index, path in enumerate(args.psd, start=1):
            item = {"input": index}
            report["psd"].append(item)
            try:
                with path.open("rb") as stream:
                    header = stream.read(40)
                    if header.startswith(b"version https://git-lfs.github.com/spec/"):
                        errors.append(f"psd-{index}:lfs-pointer")
                        continue
                    if not header.startswith(b"8BPS"):
                        errors.append(f"psd-{index}:invalid-header")
                        continue
                    stream.seek(0)
                    document = PSDImage.open(stream)
                    item.update(canvas=list(document.size),
                                roots=len(document),
                                descendants=sum(1 for _ in document.descendants()))
                    del document
            except Exception as exc:
                # The full error can contain local paths or private layer names.
                errors.append(f"psd-{index}:{type(exc).__name__}")

    report["ok"] = not errors
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
