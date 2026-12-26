"""Motion contracts on synthetic geometry. No SDK, browser or avatar required."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hair.builder import build
from hair.demo import synthetic
from hair.production import deliver, describe, source_frame, READERS
from hair_lab import stress, review


class TestHair(unittest.TestCase):
    def setUp(self):
        self.spec, self.sample = synthetic()
        self.panel = self.spec["panels"][0]

    def test_skin_and_local_tools(self):
        data = build(self.spec, self.sample)
        self.assertEqual(describe(data)["panels"]["sample"]["locks"], 2)
        panel = data["panels"][0]
        self.assertEqual(len(panel["bind"]), len(panel["uv"]) * 5 // 2)
        self.assertEqual(len(panel["weights"]), len(panel["uv"]) * 3)
        html = review(self.spec, data, self.sample)
        self.assertIn(b"StrandMotion", html)
        self.assertIn(b"connect-src 'none'", html)
        self.assertNotIn(b"<script src=", html)
        self.assertNotIn(b"/* project */", html)
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            runtime = folder / "hair.json"
            players = {name: folder / name for name in READERS}
            deliver(data, runtime, players)
            self.assertEqual(json.loads(runtime.read_bytes()), data)
            deliver(data, runtime, players, check=True)
            players[READERS[0]].write_text("stale", "utf8")
            with self.assertRaisesRegex(ValueError, "Stale"):
                deliver(data, runtime, players, check=True)
            trace = folder / "curve.json"
            metrics = stress(data, self.sample, 30, trace)
            self.assertEqual(metrics["issues"], [])
            self.assertEqual(metrics["rootSlipPx"], 0)
            self.assertEqual(json.loads(trace.read_bytes())["format"], "motion-2d/v1")

    def test_fit_tracks_geometry_not_paint_and_respects_both_sides(self):
        self.panel["fit"] = [{"direction": 1, "x": [[0, 0], [176, 36]], "y": [[12, 1], [368, 0]]}]
        for flip in (False, True):
            self.panel["flip"] = flip
            data = build(self.spec, self.sample)
            p = data["panels"][0]
            self.assertTrue(all(x == 0 for x in p["turn"][::2]))
            self.assertEqual(max(p["turn"]), 36)
            q = next(q for q in p["probes"] if q["id"] == "ringlet")
            first = q["root"] - q["stride"] // 2
            # All five edge and rim points share the same root correction.
            self.assertEqual(len(set(p["turn"][first * 2 + 1 : first * 2 + 10 : 2])), 1)

    def test_underlaps_follow_their_own_posed_vertices(self):
        self.panel.clear()
        self.panel.update(
            mesh="sample",
            guides=[],
            sheet=[176, 368],
            underlaps=[[0, 3, 7, 5, 4]],
            fit=[{"direction": -1, "x": [[0, -4], [176, -12]], "y": [[0, 1], [368, 0]]}],
        )
        data = build(self.spec, self.sample)
        self.assertLess(data["panels"][0]["bind"][3], 0)
        self.assertEqual(data["panels"][0]["indices"], self.sample["geo"][0]["tri"])
        self.assertEqual(source_frame(data, self.sample), [self.sample["geo"][0]["v"]])
        with self.assertRaises(ValueError):
            source_frame(data, {**self.sample, "sha256": "changed"})

    def test_viewer_rejects_embedded_script_tags_as_markup(self):
        dangerous = "a</script><script>window.injected=true"
        self.spec["drivers"][0]["id"] = dangerous
        self.panel["guides"][0] = dangerous
        data = build(self.spec, self.sample)
        self.assertNotIn(dangerous.encode(), review(self.spec, data, self.sample))

    def test_binding_errors_are_detected_before_writing(self):
        cases = [
            lambda p, m: p.update(prefix="missing"),
            lambda p, m: p["drivers"][0].update(response=[1, 0.1, 4, 0, 1]),
            lambda p, m: p["drivers"][1].update(path=[[0, -150], [200, -150]]),
            lambda p, m: p["drivers"][1].update(range=[1, 1]),
            lambda p, m: p["panels"][0].update(grid=[90, 20]),
            lambda p, m: p["panels"][0]["wisps"][1].update(rim=[205, 5, 2]),
            lambda p, m: p["panels"][0].update(underlaps=[[0, 3, 8, 2, 2]]),
            lambda p, m: p["panels"][0].update(fit=[{"direction": 0}]),
            lambda p, m: m["geo"][0].update(masks=[5]),
            lambda p, m: m["geo"][0].update(tri=[0, 1, 2, 2, 3, 7]),
            lambda p, m: m["geo"][0].update(v=[0] * 8),
            lambda p, m: m["geo"][0]["uv"].__setitem__(1, 0.77),
        ]
        for change in cases:
            spec, pose = synthetic()
            change(spec, pose)
            with self.subTest(change=change), self.assertRaises(ValueError):
                build(spec, pose)
