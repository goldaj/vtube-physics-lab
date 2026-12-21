"""Relecture des traces sur le Core natif installé. Aucun suivi de l'utilisateur."""

from pathlib import Path
import sys
import json
import ctypes as C
import numpy as np

from lecteur import read, digest, HERE
from formes import metrics, signed_area2
from dynamique import load_base
from assembler import MOC

sys.path.insert(0, str(HERE.parents[1] / "tools" / "wardrobe"))
from core_review import CoreModel, bind, Vec2, FP, VP

OUTFIT = "ParamJadeOutfit"
OLD = "ParamJadeSkirtSway"
SLEEVE = "JAD_R21_HIVER_MANCHE_L"
NAMES = ["A0", "gain", "A1", "A2", "B"]
LABELS = ["hemL", "hemR", "tipL", "tipR", "knot", "plaid", "sleeve"]
POINTS = [
    [1610, 2660],
    [2220, 2660],
    [1880, 2223],
    [1974, 2221],
    [1927, 1954],
    [1920, 2170],
    [1460, 1730],
]


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [rounded(x) for x in obj]
    if isinstance(obj, (float, np.floating)):
        return round(float(obj), 7)
    if isinstance(obj, np.integer):
        return int(obj)
    return obj


def static(a, b, cfg):
    info = {}

    def get(m, p):
        return {d.name: d for d in m.drawables(p)[0]}

    def show(group):
        return {k for k, d in group.items() if d.opacity > 0}

    ids = [cfg["hem"]] + [i["parameter"] for i in cfg["ties"]]
    assert b.param_ids == a.param_ids + ids
    assert (
        np.all(b.param_defaults[-3:] == 0)
        and np.all(b.param_min[-3:] == -1)
        and np.all(b.param_max[-3:] == 1)
    )
    info["params"] = [a.n_params, b.n_params]
    info["drawables"] = [a.n_drawables, b.n_drawables]
    info["added"] = sorted(set(b.names) - set(a.names))
    info["other_states"] = {}
    for state in range(3):
        pose = {
            OUTFIT: state,
            "ParamJadeWeightShift": 0.56,
            "ParamAngleX": -8,
            "ParamBodyAngleZ": 2.5,
            OLD: -0.48,
        }
        before = get(a, pose)
        after = get(b, {**pose, **dict(zip(ids, (-1, 1, -1)))})
        assert show(after) == show(before) and not any("HIVER" in k for k in show(after))
        err = max(np.abs(before[k].positions - after[k].positions).max() for k in show(after))
        assert err < 0.1
        info["other_states"][str(state)] = dict(visible=len(show(after)), maxDrift=err)
    still = get(b, {OUTFIT: 3})
    moves = [cfg["knit"]] + [t["id"] for t in cfg["ties"]]
    rests = [1990] + [t["pivot"][1] for t in cfg["ties"]]
    visible = {k for k, d in still.items() if d.opacity > 0 and "HIVER" in k}
    assert len(visible) == 16
    info["geometry"] = {}
    for name, key, limit in zip(moves, ids, rests):
        plus, minus = [get(b, {OUTFIT: 3, key: j}) for j in [1, -1]]
        p = still[name]
        freeze = p.positions[:, 1] <= limit - 0.05
        drift = max(
            np.abs(res[name].positions[freeze] - p.positions[freeze]).max() for res in (plus, minus)
        )
        other = max(
            np.abs(still[n].positions - g[n].positions).max()
            for g in (plus, minus)
            for n in still
            if n != name
        )
        stat = metrics(
            p.positions.astype(float), p.triangles, plus[name].positions, minus[name].positions
        )
        assert drift < 0.1 and other < 0.1 and stat["minArea"] > 0
        info["geometry"][name] = dict(
            n=len(p.positions), fixed=int(freeze.sum()), fixedDrift=drift, otherDrift=other, **stat
        )
    common = [k for k in still if k not in moves and still[k].opacity > 0]
    minratio = 1.0
    worst = 0
    for d in (-1, 1):
        parent = {
            "ParamJadeWeightShift": 0.82 * d,
            "ParamBodyAngleZ": d * 4,
            "ParamBodyAngleX": d * 4,
            "ParamJadeLegRelaxL": 0.18,
            "ParamJadeArmFollow": 0.35 * d,
            OUTFIT: 3,
        }
        ref = get(b, parent)
        for sign in (-1, 1):
            test = get(b, {**parent, **dict(zip(ids, (sign, -sign, sign)))})
            for name in moves:
                tri = still[name].triangles
                ratio = signed_area2(test[name].positions, tri) / signed_area2(
                    still[name].positions, tri
                )
                minratio = min(minratio, float(ratio.min()))
            worst = max(
                worst,
                max(float(np.max(np.abs(test[n].positions - ref[n].positions))) for n in common),
            )
    assert minratio > 0 and worst < 0.1
    info.update(minAreaCombined=minratio, staticDriftCombined=worst)
    return info


class Tracker:
    """Bind the marker vertices once. Keep the owner of all Core arrays alive."""

    def __init__(self, m, cfg, ref=False):
        self.model = m
        self.v = m.params("Values")
        self.update = bind(m.dll, "UpdateModel", [VP], None)
        self.ppu = m.ppu.value
        self.origin = np.array([m.origin.x, m.origin.y])
        rest = {d.name: d for d in m.drawables({OUTFIT: 3})[0]}
        tags = [cfg["knit"]] * 2
        tags += [cfg["waist"]] * 3 if ref else [t["id"] for t in cfg["ties"]] + [cfg["knot"]]
        tags.extend([cfg["waist"], SLEEVE])
        self.labels = []
        self.markers = []
        positions = m.get("DrawableVertexPositions", C.POINTER(C.POINTER(Vec2)))
        for key, p in zip(tags, POINTS):
            xy = rest[key].positions
            k = int(np.argmin(np.sum((xy - p) ** 2, axis=1)))
            raw = positions[m.names.index(key)]
            pos = np.ctypeslib.as_array(C.cast(raw, C.POINTER(FP)), shape=xy.shape)
            self.markers.append(pos[k])
            self.labels.append(dict(mesh=key, index=k, point=xy[k].tolist()))
        self.native = np.array([self.ppu, -self.ppu])
        assert np.allclose(
            self.capture(m.params("Values").copy()),
            np.array([s["point"] for s in self.labels]),
            atol=0.002,
        )

    def capture(self, values):
        self.v[:] = values
        self.update(self.model.model)
        return self.origin + np.array(self.markers) * self.native

    def track(self, rows):
        return np.array([self.capture(v) for v in rows])


def summarize(t, command, points, parent, stop, old):
    delta = points - parent
    dist = np.linalg.norm(delta, axis=2)
    all_max = np.abs(command).max(0)
    active = np.abs(command).max(1)
    tips = delta[:, 2, 0] - delta[:, 3, 0]
    result = dict(
        peak=all_max.tolist(),
        limit=int(np.any(np.abs(command) >= 0.99999, axis=1).sum()),
        dx95=np.quantile(np.abs(delta[:, :, 0]), 0.95, axis=0).tolist(),
        maxDist=dist.max(0).tolist(),
        spanX=np.ptp(delta[:, :, 0], axis=0).tolist(),
        gapMin=np.min(points[:, 3, 0] - points[:, 2, 0]),
        maxDifferentialX=np.max(abs(tips)),
        deltaTipsRMS=np.sqrt(np.mean(tips**2)),
    )
    if stop is not None:
        over = np.where((t >= stop) & (active > 0.02))[0]
        settled = (
            0.0 if not len(over) else (None if over[-1] + 1 >= len(t) else t[over[-1] + 1] - stop)
        )
        result["settle"] = settled
        result["remaining2s"] = active[t >= stop + 2].max()
    if not old:
        assert result["maxDist"][4] < 0.1 and result["maxDist"][5] < 0.1
    return result


def process(track, original, candidate, ratio, save):
    key = track.stem
    with np.load(track) as f:
        ids = f["ids"].tolist()
        assert ids == candidate.model.param_ids
        common, signals, t = f["common"], f["signals"], f["t"]
    i = ids.index(OLD)
    control = common[:, i, None]
    driven = np.c_[common, np.zeros((len(t), 3), np.float32)]
    base = common.copy()
    base[:, i] = 0
    parents = [original.track(base), candidate.track(driven)]
    err = np.max(abs(parents[0][:, 6] - parents[1][:, 6]))
    assert err < 0.1
    report = dict(n=len(t), parentDrift=err, sleeveRange=np.ptp(parents[0][:, 6, 0]), conditions={})
    extra = np.clip(control * ratio, -1, 1)
    boosted = common.copy()
    boosted[:, i] = extra[:, 0]
    points = []
    for j, label in enumerate(NAMES):
        if j < 2:
            cmd = control if j == 0 else extra
            observed = original.track(common if j == 0 else boosted)
        else:
            cmd = signals[:, j - 2]
            driven[:, -3:] = cmd
            observed = candidate.track(driven)
        stop = None if key.startswith("idle") else 5.05 if key.startswith("cal") else 10.55
        report["conditions"][label] = summarize(t, cmd, observed, parents[int(j >= 2)], stop, j < 2)
        points.append(observed)
    drift = max(np.max(abs(p[:, :2] - points[2][:, :2])) for p in points[3:])
    assert drift < 0.1
    report["knitDriftBetweenCandidates"] = drift
    np.savez_compressed(
        save / (key + "-points.npz"), world=np.stack(points), parent=np.stack(parents), t=t
    )
    print(
        key,
        "sleeve",
        round(float(report["sleeveRange"]), 1),
        "tips/hem",
        [
            (round(float(r["maxDist"][2]), 2), round(float(r["maxDist"][0]), 2), r["limit"])
            for r in report["conditions"].values()
        ],
        flush=True,
    )
    return report


def run(repo, profile, bundle, lib, data):
    cfg, _, _ = load_base(repo, profile)
    ref = repo / cfg["manifest"]
    path = ref.parent / read(ref)["FileReferences"]["Moc"]
    original = CoreModel(path, lib)
    model = CoreModel(bundle / MOC, lib)
    native = static(original, model, cfg)
    old = Tracker(original, cfg, True)
    new = Tracker(model, cfg)
    native["markers"] = {"ids": LABELS, "baseline": old.labels, "common": new.labels}
    native["library"] = digest(lib)
    native["moc"] = [digest(path), digest(bundle / MOC)]
    print(rounded(native["geometry"]), flush=True)
    readback = read(data / "lecture.json")
    save = data / "geometry"
    save.mkdir(exist_ok=True)
    result = {"native": native, "tracks": {}}
    for key in readback["samples"]:
        result["tracks"][key] = process(
            data / (key + ".npz"), old, new, readback["gainOnly"]["ratio"], save
        )
    (data / "geometrie.json").write_text(
        json.dumps(rounded(result), allow_nan=False, indent=2) + "\n", "utf-8"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
