"""Publier des mesures agrégées. Ne copie aucun média ni signal individuel."""

import json
from pathlib import Path
import sys
import numpy as np
from lecteur import read, digest
from mesures import rounded
from assembler import MOC, CDI, PAGE, asset
from dynamique import load_base

FILMS = ("Comparatif-Jade-Hiver", "Plans-synchronises")


def contact(data):
    with np.load(data / "geometry" / "test60-points.npz") as tr:
        t, points = tr["t"], tr["world"]
        pairs = {}
        for i, j, name in ((2, 3, "A1-A2"), (3, 4, "A2-B")):
            pairs[name] = {}
            for k, tip in ((2, "tipL"), (3, "tipR")):
                d = np.linalg.norm(points[i, :, k] - points[j, :, k], axis=1)
                pairs[name][tip] = {
                    "peak": d.max(),
                    "when": t[d.argmax()],
                    "rms": np.sqrt(np.mean(d * d)),
                }
        return pairs


def stock(root, model):
    refs = read(model)["FileReferences"]
    paths = [model]
    for key in ["Moc", "Physics", "DisplayInfo"]:
        paths.append(asset(root, refs[key]))
    paths += [asset(root, r) for r in refs["Textures"]]
    for group in refs["Motions"].values():
        paths.extend(asset(root, m["File"]) for m in group)
    paths.extend(asset(root, e["File"]) for e in refs["Expressions"])
    return sum(p.stat().st_size for p in set(paths))


def main(repo, profile, bundle, data, output):
    cfg, _, _ = load_base(repo, profile)
    native = read(data / "geometrie.json")
    ch = native["native"]
    readings = read(data / "lecture.json")
    cuts = read(data / "separation.json")
    model = read(data / "montage.json")
    channels = ch["markers"]
    geom = {
        label: ch["geometry"][obj["mesh"]]
        for label, obj in zip(("knit", "left", "right"), [channels["common"][i] for i in [0, 2, 3]])
    }
    for obj in geom.values():
        assert obj["minArea"] > 0 and max(obj["fixedDrift"], obj["otherDrift"]) < 0.1
    assert ch["minAreaCombined"] > 0
    assert ch["moc"][1] == digest(bundle / MOC)
    cover = read(data / "couverture.json")
    assert cover["atlas"] == digest(bundle / PAGE)
    assert all(v["below"] == 0 for v in cover["samples"].values())
    originals = profile.parent / "source"
    assert model["cmo"] == digest(originals / "Jade_Hiver_Etude.cmo3")
    original = repo / cfg["manifest"]
    sizes = {"A0": stock(original.parent, original)}
    load = read(data / "recette.json")
    for k in ("A1", "A2", "B"):
        proposal = bundle / (k + ".model3.json")
        assert load[k]["model"] == digest(proposal)
        assert load[k]["physics"] == digest(bundle / (k + ".physics3.json"))
        assert load[k]["maxError"] < 1e-5
        sizes[k] = stock(bundle, proposal)
    print("Octets par manifeste et références uniques", sizes)
    report = {
        "study": "Hiver v57 / 2026-12-21",
        "base": cfg["base"],
        "sha256": {
            "baseline": cfg["hashes"],
            "cmo": model["cmo"],
            "psd": digest(originals / "Jade_Hiver.psd"),
            "candidate": {name: digest(bundle / name) for name in (MOC, CDI, PAGE)},
            "sdk": readings["sdk"],
            "library": ch["library"],
        },
        "runtime": {
            "browser": readings["browser"],
            "pixi": readings["web"]["pixi"],
            "core": readings["web"]["core"],
            "drawables": ch["drawables"],
            "parameters": ch["params"],
            "bytes": sizes,
            "reload": load,
        },
        "cut": {
            "winter": len(cuts["ids"]),
            "panels": cuts["panels"],
            "page": cuts["page"],
            "masks": list(cuts["masks"].values()),
        },
        "shape": model["panels"][cfg["knit"]]["tuning"],
        "native": geom,
        "otherStates": ch["other_states"],
        "minCombinedRatio": ch["minAreaCombined"],
        "staticDriftCombined": ch["staticDriftCombined"],
        "coverage": cover,
        "calibration": read(data / "reglage.json"),
        "gainOnly": readings["gainOnly"],
        "metrics": ["hemL", "tipL", "tipR", "knot", "plaid"],
        "markerOrder": channels["ids"],
        "markerIndices": {k: [p["index"] for p in channels[k]] for k in ("baseline", "common")},
        "localFrameIntervalsMs": readings["raf_ms"],
        "tracks": {},
        "pairedTipsTest60": contact(data),
        "timing": read(data / "cout.json"),
        "sensitivity": read(data / "cadence.json"),
        "films": {},
    }
    for key, track in native["tracks"].items():
        sample = readings["samples"][key]
        assert sample["maxCommonError"] < 1e-5 and track["n"] == sample["n"]
        assert max(track["parentDrift"], track["knitDriftBetweenCandidates"]) < 0.1
        values = {
            k: track[k] for k in ("n", "parentDrift", "knitDriftBetweenCandidates", "sleeveRange")
        }
        values.update({a: sample[a] for a in ("maxCommonError", "maxInputError")})
        groups = {}
        for k, r in track["conditions"].items():
            assert not r["limit"] and r.get("remaining2s", 0) < 0.02
            out = {
                p: r[p]
                for p in (
                    "peak",
                    "limit",
                    "gapMin",
                    "maxDifferentialX",
                    "deltaTipsRMS",
                    "settle",
                    "remaining2s",
                )
                if p in r
            }
            for m in ["maxDist", "dx95"]:
                out[m] = [r[m][i] for i in [0, 2, 3, 4, 5]]
            groups[k] = out
        values["conditions"] = groups
        report["tracks"][key] = values
    for name in FILMS:
        receipt = read(data / (name + ".json"))
        assert receipt["frames"] == sum(s["count"] for s in receipt["take"])
        report["films"][name] = {k: receipt[k] for k in ("frames", "seconds", "sha256")}
    with output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")
    print("Écart entre candidats", rounded(report["pairedTipsTest60"]))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
