"""Body rig regression suite. No commercial model, browser, network or SDK."""

from copy import deepcopy
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gesture.builder import build, compile_motion
from gesture.check import diagnose, group_looks, inspect_frames, mesh_quality
from gesture.demo import example, export
from gesture.inspect_rig import coordinates
from gesture.motion import chain, compose, evaluate, ground, mirror, reach, sample, trunk
from gesture.production import load, packed, write
from gesture.retarget import attach, interpolate, patch
from gesture.views import sheet


class MotionTest(unittest.TestCase):
    def setUp(self):
        self.profile, self.rest, self.clips = example()
        self.lift, self.contact = self.clips
        self.mesh = self.rest["geo"][0]

    def build(self):
        return build(self.profile, self.clips, self.rest)

    def test_strip_clipped_in_bind_space_retains_uv_attachment(self):
        xy = coordinates(self.mesh, self.rest["info"])
        row = attach(self.mesh, xy, (93, 75))
        updated = [(x + 10, 2 * y) for x, y in xy]
        x, y = interpolate(row, updated)
        self.assertAlmostEqual(x, 103, places=4)
        self.assertAlmostEqual(y, 150, places=4)
        cut = patch(self.mesh, xy, [(0, 1, 71)])
        self.assertTrue(any(len(row) == 5 for row in cut["points"]))
        for row in cut["points"]:
            point = xy[row[0]] if len(row) == 1 else interpolate(row, xy)
            self.assertLessEqual(point[1], 71.001)
        with self.assertRaisesRegex(ValueError, "outside"):
            attach(self.mesh, xy, (-1, -1))

    def test_wings_and_hidden_slots(self):
        data = self.build()
        self.assertEqual(len(data["arms"]), 2)
        wing = data["wings"]["torso"]
        self.assertLess(0, wing["ends"][0])
        self.assertLess(wing["ends"][0], wing["ends"][1])
        self.assertLess(wing["ends"][1], len(wing["points"]))
        parts = data["arms"][0]["panels"]
        wrist = next(p for p in parts if "covered" in p)
        self.assertLess(len(wrist["covered"]), len(wrist["triangles"]))
        slot = next(i for i, m in enumerate(self.rest["geo"]) if m["n"] == "palmL")
        self.rest["geo"][slot]["o"] = 1
        with self.assertRaisesRegex(ValueError, "slot in use"):
            self.build()
        self.rest["geo"][slot]["o"] = 0
        self.mesh["masks"] = [slot]
        with self.assertRaisesRegex(ValueError, "slot in use"):
            self.build()

    def test_inventory_mismatch_and_changed_coordinate_system(self):
        with self.assertRaisesRegex(ValueError, "export differ"):
            build(self.profile, self.clips, self.rest, {"differences": {"missing": ["armR"]}})
        self.rest["info"]["PixelsPerUnit"] += 1
        with self.assertRaisesRegex(ValueError, "coordinates"):
            self.build()

    def test_bad_donor_or_uv(self):
        self.profile["arms"]["L"]["layers"][0]["id"] = "armR"
        with self.assertRaisesRegex(ValueError, "duplicate donor"):
            self.build()
        self.mesh["uv"].pop()
        with self.assertRaisesRegex(ValueError, "input mesh"):
            self.build()

    def test_contact_follows_chest_and_mirror_reverses_elbow(self):
        pose = evaluate(self.profile, self.contact, 610)
        target = trunk(self.profile, pose, (92, 83))
        self.assertLess(math.dist(chain(self.profile, pose, "R")[2], target), 1e-5)
        self.assertEqual(mirror(mirror(pose)), pose)
        original = compile_motion(self.profile, self.contact, self.rest)["contacts"][0]
        reflected = compile_motion(self.profile, self.contact, self.rest, reflected=True, speed=2)[
            "contacts"
        ][0]
        self.assertEqual(reflected["anchors"], original["anchors"][::-1])
        self.assertEqual(reflected["side"], "L")
        self.assertEqual(reflected["branch"], -original["branch"])
        self.assertEqual(reflected["ramp"], 175)
        self.contact["contacts"][0]["target"] = [150, 80]
        with self.assertRaisesRegex(ValueError, "unreachable"):
            self.build()

    def test_reach_singularities_and_both_branches(self):
        for elbow in [-1, 1]:
            for target in [(0, 0), (12, 11), (0, 100)]:
                e, w, residual = reach((0, 0), target, 15, 11, elbow)
                self.assertAlmostEqual(math.hypot(*e), 15)
                self.assertAlmostEqual(math.dist(e, w), 11)
                self.assertAlmostEqual(math.dist(target, w), residual)
        with self.assertRaises(ValueError):
            reach((0, 0), (0, 1), float("nan"), 10, 1)

    def test_mirror_speed_and_feet(self):
        fast = compose(self.profile, self.lift, speed=2, reflected=True)
        self.assertEqual((fast["duration"], fast["accent"], fast["hold"]), (800, 300, 400))
        self.assertEqual(fast["hands"], {"L": "open"})
        self.assertFalse(any(sample(fast, 800).values()))
        self.assertFalse(any(sample(fast, 0).values()))
        middle = sample(fast, 300)
        self.assertGreater(middle["hips"], 0)
        toe = self.profile["legs"]["R"]["toe"]
        self.assertEqual(list(ground(self.profile, middle, "R", toe)), toe)
        self.assertEqual(diagnose(self.profile, {"fast": fast})["fast"]["supportDrift"], 0)
        self.lift["tracks"].update({"R.step": [[400, 5]], "L.step": [[400, 3]]})
        with self.assertRaisesRegex(ValueError, "support"):
            diagnose(self.profile, self.build()["clips"])

    def test_bad_input_never_silently_exports(self):
        for changes in (
            {"duration": 400.5},
            {"hold": 1},
            {"id": "ab cd"},
            {"hands": {}},
            {"tracks": {"L.foot": [[1, 2]]}},
            {"tracks": {"R.turn": [[2, 1], [2, 1]]}},
            {"tracks": {"R.turn": [[617, 0.2]]}},
            {"tracks": {"R.turn": [[10, math.nan]]}},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                compose(self.profile, {**self.lift, **changes})
        self.contact["contacts"].append(deepcopy(self.contact["contacts"][0]))
        with self.assertRaisesRegex(ValueError, "competing"):
            self.build()

    def test_geometry_and_order_keep_replay_key(self):
        points = [[0, 0], [1, 0], [1, 1]]
        obj = dict(name="hem", rest=points, posed=points[::-1], triangles=[0, 1, 2])
        frames = [
            dict(
                key="lift-610",
                meshes=[obj],
                order=[2, 1, 0],
                overlaps=[[0, 1]],
                anchors=[dict(name="cuff", left=[0, 1], right=[4, 5])],
            )
        ]
        errors = inspect_frames(frames)["errors"]
        self.assertEqual(len(errors), 3)
        self.assertTrue(all(error[0] == "lift-610" for error in errors))
        self.assertEqual(errors[-1][-1]["flipped"], 1)
        with self.assertRaises(ValueError):
            mesh_quality(points, points, [-1, 1, 2])
        with self.assertRaises(ValueError):
            inspect_frames([])
        with self.assertRaises(ValueError):
            inspect_frames([dict(key="empty")])
        with self.assertRaises(ValueError):
            inspect_frames([dict(key="x", overlaps=[[0, 1]], order=[0])])
        looks = group_looks(["rb", "ra", "ba"], lambda x: x[0])
        self.assertEqual(looks, [dict(look="rb", count=2), dict(look="ba", count=1)])

    def test_offline_example_reproducibility_and_safe_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            export(root)
            output = root / "bundle.json"
            expected = packed(self.build())
            write(output, expected, check=True)
            output.write_bytes(expected.replace(b"\n", b"\r\n"))
            write(output, expected, check=True)
            with self.assertRaises(ValueError):
                write(output, b"extra", check=True)
            self.assertIn("ArticulatedMotion", (root / "studio.html").read_text("utf8"))
            for bad in (b'{"k":1,"k":2}', b'{"a":NaN}'):
                write(output, bad)
                with self.assertRaises(ValueError):
                    load(output)
            write(output, packed([{"image": "../outside.png"}]))
            with self.assertRaises(ValueError):
                sheet(output, root / "bad.html")
