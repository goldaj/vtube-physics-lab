"""One source recipe for CLI, kits and per-character packaging."""

from pathlib import Path
import json
from .builder import build
from .check import diagnose
from .inspect_rig import inspect
from .sampling import read_moc

HERE = Path(__file__).parent
READERS = ("articulation.js", "java/MotionPlayer.java", "java/MotionRig.java")


def load(path):
    def unique(items):
        obj = dict(items)
        if len(obj) != len(items):
            raise ValueError(f"{path}: duplicate field in input")
        return obj

    def reject_number(value):
        raise ValueError(f"{path}: non-finite value {value}")

    return json.loads(
        Path(path).read_text("utf-8-sig"), object_pairs_hook=unique, parse_constant=reject_number
    )


def packed(data):
    return (json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n").encode()


def write(path, data, check=False):
    """Identical input leaves an existing delivered file and its timestamp alone."""
    path = Path(path)
    if path.exists():
        existing = path.read_bytes()
        if existing == data or (
            check and path.suffix in {".java", ".js", ".json"} and existing.replace(b"\r\n", b"\n") == data
        ):
            return
    if check:
        raise ValueError(f"Stale or missing output: {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def bind(profile, source, moc, core, *, cache=None, browser=None):
    pose = read_moc(moc, core, prefix=profile["prefix"], cache=cache, browser=browser)
    inventory = inspect(source, pose, cache)
    return pose, inventory


def produce(profile, clips, sample, inventory):
    data = build(profile, clips, sample, inventory)
    metrics = diagnose(profile, data["clips"])
    return data, {
        "meshes": len(sample["geo"]),
        "channels": len(data["channels"]),
        "gestures": len(clips),
        "checks": metrics,
    }


def deliver(data, output, readers=None, check=False):
    """Only non-proprietary readers and the model-specific motion table are delivered."""
    write(output, packed(data), check)
    if readers:
        for reader in READERS:
            write(readers[reader], (HERE / reader).read_bytes().replace(b"\r\n", b"\n"), check)
