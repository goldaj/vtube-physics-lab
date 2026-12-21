"""Rejouer les quatre conditions sur les MOC et le framework locaux."""

from pathlib import Path
import base64
import sys
import json

import numpy as np

from dynamique import load_base, prepare, cases, source_group
from lecteur import read, digest, viewer
from gestes import sample, LENGTH

LABELS = ("A0", "A1", "A2", "B")


def record(page, conditions, track, out, key):
    t = np.array(track["t"])
    result = page.evaluate("opts=>series(opts)", dict(conditions=conditions, test=track))
    allids = result["meta"]
    rows = {
        label: np.frombuffer(base64.b64decode(raw), dtype="<f4").reshape(len(t), -1)
        for label, raw in result["data"].items()
    }
    assert allids["A0"] == allids["A1"][:-3]
    assert all(allids[k] == allids["A1"] for k in LABELS[1:])
    assert allids["A1"][-3:] == ["ParamJadeKnitHem", "ParamJadeTieL", "ParamJadeTieR"]
    common = rows["A0"]
    drift = max(float(np.abs(rows[k][:, : common.shape[1]] - common).max()) for k in LABELS[1:])
    assert drift < 1e-5 and np.isfinite(common).all()
    signals = np.stack([rows[k][:, -3:] for k in LABELS[1:]], axis=1)
    assert np.isfinite(signals).all()
    assert np.allclose(signals[:, 0, :], signals[:, 0, 0, None], atol=1e-6)
    assert np.allclose(signals[:, :, 0], signals[:, 0, 0, None], atol=1e-6)
    assert np.allclose(signals[:, 1, 1], signals[:, 1, 2], atol=1e-6)
    before = np.array(track["x"])
    check = np.abs(common[:, [allids["A0"].index(i) for i in track["ids"]]] - before)
    assert check.max() < 1e-5
    np.savez_compressed(
        out / (key + ".npz"),
        t=t,
        source=before,
        inputs=np.array(track["ids"]),
        ids=np.array(allids["A1"]),
        common=common,
        signals=signals,
    )
    print(key, len(t), np.abs(signals).max(axis=0).round(3).tolist(), flush=True)
    return dict(
        n=len(t),
        maxCommonError=drift,
        maxInputError=float(check.max()),
        peak=np.abs(signals).max(axis=0).tolist(),
    )


def series(repo, profile, sdk, chromium, bundle, out):
    cfg, base, motion = load_base(repo, profile)
    conditions = cases(cfg, base, read(profile.parent / "parametres.json"))
    out.mkdir(exist_ok=True, parents=True)
    for k in LABELS[1:]:
        f = read(bundle / (k + ".model3.json"))["FileReferences"]
        assert read(bundle / f["Physics"]) == conditions[k]
    report = {"sdk": {f.name: digest(f) for f in sorted(sdk.glob("*.js"))}, "samples": {}}
    with viewer(repo, sdk, chromium, bundle) as page:
        prepare(page)
        report["browser"] = page.context.browser.version
        report["web"] = page.evaluate("""async()=>{
          const c=await loadRig('/experiment/A1.model3.json');
          return {pixi:PIXI.VERSION,core:Live2DCubismCore.Version.csmGetVersion(),
                  meshes:[hub.drawables.ids.length,c.meshes],pose:checkRig(),params:[hub.parameters.ids.length,c.ids.length]};
        }""")
        print(report["web"], flush=True)
        for key in ["cal", "test", "idle"]:
            for fps in [60, 30]:
                tag = f"{key}{fps}"
                report["samples"][tag] = record(
                    page, conditions, sample(motion, key, fps), out, tag
                )
        # Capture local frame callbacks, not a phone trace. Archive/reuse their raw
        # intervals locally. Repeat one block until the whole movement is covered.
        trace = out / "intervalles.json"
        if not trace.exists():
            ms = page.evaluate("""async()=>{
              const t=[];
              for(let i=0;i<93;i++) t.push(await new Promise(r=>requestAnimationFrame(r)));
              return t.slice(2).map((v,i)=>v-t[i+1]);
            }""")
            trace.write_text(json.dumps(ms), "utf-8")
        dt = np.array(read(trace)) * 0.001
        assert np.all(dt > 0)
        report["raf_ms"] = np.quantile(dt * 1000, [0, 0.5, 0.95, 1]).tolist()
        times = np.r_[0, np.cumsum(np.tile(dt, int(1 + LENGTH["test"] / sum(dt))))]
        times = times[times <= LENGTH["test"]]
        paused = np.r_[np.arange(0, 193) / 60, np.arange(220, 781) / 60]
        for tag, x in [("raf", times), ("pause", paused)]:
            report["samples"][tag] = record(
                page, conditions, sample(motion, "test", times=x), out, tag
            )
        # A diagnostic limited to the old geometry and the old physical group.
        # The time series is linear in Scale away from the bounds.
        src = source_group(base)
        v = src["Vertices"][1]
        scale = src["Output"][0]["Scale"]
        data = np.load(out / "cal60.npz")
        index = data["ids"].tolist().index("ParamJadeSkirtSway")
        gain = 0.74 / np.max(np.abs(data["common"][:, index]))
        report["gainOnly"] = dict(ratio=float(gain), original=scale, trial=float(scale * gain))
        from dynamique import probe

        y = np.array(
            probe(
                page,
                base,
                sample(motion, "cal"),
                [
                    [v[k] for k in ("Mobility", "Delay", "Acceleration", "Radius")]
                    + [float(scale * gain)]
                ],
            )
        )[0]
        assert np.abs(y - gain * data["common"][:, index]).max() < 1e-5
    (out / "lecture.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", "utf-8")


if __name__ == "__main__":
    series(*map(Path, sys.argv[1:]))
