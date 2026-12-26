"""One portable bundle for each mesh profile. No texture or SDK redistribution."""

from pathlib import Path
from gesture.production import load, packed, write
from gesture.sampling import read_moc
from .builder import build

HERE = Path(__file__).parent
READERS = ("strands.js", "StrandRig.java")


def compile_profile(profile, moc, core, *, cache=None, browser=None):
    spec = load(profile)
    sample = read_moc(moc, core, prefix=spec["prefix"], cache=cache, browser=browser)
    return build(spec, sample), sample


def describe(data):
    return {
        "export": data["export"],
        "drivers": len(data["response"]),
        "panels": {
            panel["name"]: {
                "source": panel["count"],
                "posed": len(panel["uv"]) // 2,
                "triangles": len(panel["indices"]) // 3,
                "locks": sum(p["kind"] == "free" for p in panel["probes"]),
            }
            for panel in data["panels"]
        },
    }


def deliver(data, output, readers, check=False):
    if set(readers) != set(READERS):
        raise ValueError("Both players must come from the same revision")
    write(output, packed(data), check)
    for name in READERS:
        write(readers[name], (HERE / name).read_bytes().replace(b"\r\n", b"\n"), check)


def source_frame(data, sample):
    """Minimum neutral vectors for local stress tests, no textures, paths or model files."""
    meshes = {m["n"]: m["v"] for m in sample["geo"]}
    if data["export"] != sample.get("sha256", "demo") or data["prefix"] != sample["prefix"]:
        raise ValueError("Re-sample the rig before testing")
    return [meshes[p["name"]] for p in data["panels"]]
