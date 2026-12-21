"""Garde-fous synthétiques. Aucun SDK, dessin, compte ou appareil requis."""

import unittest
from pathlib import Path
import tempfile
import numpy as np
from assembler import asset
from cadence import midpoint
from dynamique import cases, checked
from film import SCENES, PAIRS
from formes import elastic, metrics, tie
from gestes import bezier, sample


def swatch():
    points = np.array([[x, y] for y in range(0, 141, 10) for x in range(-20, 21, 10)], float)
    faces = []
    for a in range(len(points) - 5):
        if a % 5 < 4:
            faces.extend([[a, a + 1, a + 6], [a, a + 6, a + 5]])
    return points, np.array(faces)


def physics():
    g = {
        "Id": "PhysicsR21SkirtHem",
        "Input": [{"Source": {"Id": "corps"}}],
        "Vertices": [{}, {"Position": {"Y": 3}}],
        "Output": [{"Destination": {"Id": "ancien"}, "Scale": 0.48}],
    }
    return checked({"Meta": {"PhysicsDictionary": [{"Id": g["Id"]}]}, "PhysicsSettings": [g]})


class Etude(unittest.TestCase):
    def test_pivot_anchors_mesh_and_works_both_ways(self):
        p, tri = swatch()
        a, b = [tie(p, (0, 20), s) for s in (-1, 1)]
        fixed = p[:, 1] <= 20
        np.testing.assert_array_equal(a[fixed], p[fixed])
        np.testing.assert_array_equal(b[fixed], p[fixed])
        self.assertGreater(metrics(p, tri, a, b)["minArea"], 0)
        np.testing.assert_allclose(a[p[:, 0] == 0, 0], -b[p[:, 0] == 0, 0])
        np.testing.assert_allclose(tie(p, (0, 20), 0), p, atol=1e-10)

    def test_projection_preserves_excursion(self):
        p, tri = swatch()
        d = np.zeros_like(p)
        d[:, 0] = np.maximum(p[:, 1] - 20, 0) ** 2 / 1600
        q, _, res = elastic(p, tri, d, 20, 12)
        start = metrics(p, tri, p + d, p - d)
        end = metrics(p, tri, p + q, p - q)
        self.assertLessEqual(res, 1e-9)
        self.assertAlmostEqual(start["dx"], end["dx"])
        self.assertLess(end["p95"], start["p95"])
        self.assertGreater(end["minArea"], 0)
        np.testing.assert_array_equal(q[p[:, 1] <= 20], 0)

    def test_silent_garment(self):
        p, tri = swatch()
        d = np.zeros_like(p)
        q, n, res = elastic(p, tri, d, 20, 10)
        self.assertEqual((n, res), (0, 0))
        np.testing.assert_array_equal(q, d)

    def test_channels_and_double_assignment(self):
        source = physics()
        cfg = {"hem": "tricot", "ties": [{"parameter": "g"}, {"parameter": "d"}]}
        settings = {k: [0.8, 0.5, 2, 6, 1] for k in ("Maille", "Ruban", "Gauche", "Droite")}
        res = cases(cfg, source, settings)
        self.assertEqual([len(x["PhysicsSettings"]) for x in res.values()], [1, 2, 3, 4])
        self.assertEqual(source, physics())
        self.assertEqual(res["B"]["PhysicsSettings"][1], res["A2"]["PhysicsSettings"][1])
        cfg["hem"] = "ancien"
        with self.assertRaises(ValueError):
            cases(cfg, source, settings)

    def test_timebase(self):
        m = {"Curves": [], "Meta": {"AreBeziersRestricted": True}}
        for name, n in (("cal", 481), ("test", 781)):
            a, b = sample(m, name, 60), sample(m, name, 30)
            self.assertEqual(len(a["t"]), n)
            t, x = midpoint(b["t"], b["x"])
            np.testing.assert_allclose(t, a["t"], rtol=0, atol=1e-12)
            np.testing.assert_array_equal(x[::2], a["x"][::2])
        with self.assertRaises(ValueError):
            midpoint([1, 1], [[1], [2]])
        self.assertAlmostEqual(bezier({"Segments": [0, 1, 1, 1, 2, 2, 3, 3, 4]}, 1.5), 2.5)
        with self.assertRaises(ValueError):
            bezier({"Segments": [0, 1, 1, 2, 2, 2, 3, 3, 4]}, 1.5)

    def test_film_ranges(self):
        self.assertEqual(sum(p["count"] for p in SCENES), 1590)
        self.assertEqual([p["count"] for p in PAIRS], [390, 1080])
        for plan in PAIRS + SCENES:
            limit = {"test": 780, "idle": 2160}[plan["track"]]
            self.assertIn(plan["rate"], (0.5, 1))
            self.assertLess(plan["at"] + 2 * plan["rate"] * (plan["count"] - 1), limit)
        for plan in PAIRS:
            self.assertEqual(plan["models"], [0, 1, 2, 3])

    def test_missing_lfs_is_not_a_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "test").write_text("version https://git-lfs.github.com/spec/v1\n")
            with self.assertRaises(ValueError):
                asset(root, "test")
            with self.assertRaises(ValueError):
                asset(root, "absent")


if __name__ == "__main__":
    unittest.main()
