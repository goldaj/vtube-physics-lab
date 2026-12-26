"""Body rig regression suite. No commercial model, browser, network or SDK."""

from copy import deepcopy
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gesture.builder import build, compile_motion, hand_strips
from gesture.check import diagnose, group_looks, inspect_frames, joint_trace, mesh_quality
from gesture.demo import example, export
from gesture.inspect_rig import coordinates
from gesture.motion import chain, compose, evaluate, ground, mirror, reach, sample, trunk
from gesture.production import load, packed, write
from gesture.retarget import area, attach, cuff_regions, inner_edge_regions, interpolate, patch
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

    def test_curved_cuff_preserves_both_sides_and_full_area(self):
        xy = [(0, 0), (12, 0), (12, 10), (0, 10)]
        mesh = {"n": "sleeve", "tri": [0, 1, 2, 0, 2, 3], "v": [n for p in xy for n in p]}
        rim = [(2, 8), (6, 6), (10, 8)]
        front, back = cuff_regions(rim)
        areas, borders = [], []
        for regions in (front, back):
            section = patch(mesh, xy, [], regions=regions)
            pts = [
                xy[r[0]] if len(r) == 1 else interpolate(r, xy)
                for r in section["points"]
            ]
            borders.append({(round(x, 4), round(y, 4)) for x, y in pts})
            triangles = section["triangles"]
            surfaces = [
                area(*(pts[j] for j in triangles[i:i + 3])) / 2
                for i in range(0, len(triangles), 3)
            ]
            self.assertGreater(min(surfaces), 0)
            areas.append(sum(surfaces))
        self.assertAlmostEqual(sum(areas), 120, places=4)
        self.assertAlmostEqual(areas[1], 24, places=4)
        self.assertTrue(set(rim) <= borders[0] & borders[1])
        for bad in ([], rim[::-1], [(1, 0), (1, 1)], [(1, 0), (2, math.nan)]):
            with self.assertRaises(ValueError):
                cuff_regions(bad)

    def test_oriented_palm_stays_in_its_atlas_cell_and_tapers_at_the_pivot(self):
        spec = dict(rect=[8, 8, 232, 150], pivot=[181, 108], scale=[0.6, 0.65],
                    rootWidth=42, axis=-28, edge=[0.4, 1])
        data = hand_strips(spec, [256, 200])
        rows = data["strips"]
        self.assertEqual(len(data["edge"]), 3)
        self.assertEqual(len(data["blend"]), 4)
        self.assertEqual(rows[2][0:2], [0, 0])
        self.assertEqual(rows[-1][1], 1)
        for a, b in zip(rows, rows[1:]):
            self.assertLess(a[0], b[0])
            self.assertLessEqual(a[1], b[1])
        for row in rows:
            self.assertLess(row[2], row[5])
            for i in (3, 6):
                self.assertTrue(7.999 <= 256 * row[i] <= 232.001)
                self.assertTrue(7.999 <= 200 * (1 - row[i+1]) <= 150.001)
        for bad in (dict(axis=90), dict(rootWidth=-1), dict(edge=[0, 2])):
            with self.assertRaises(ValueError):
                hand_strips({**spec, **bad}, [256, 200])

    def test_pocket_trim_follows_each_arm_and_preserves_material_above_and_below(self):
        xy = [(0, 0), (12, 0), (12, 10), (0, 10)]
        mesh = {"n": "sleeve", "tri": [0, 1, 2, 0, 2, 3], "v": [n for p in xy for n in p]}
        seam = [(12, 2), (9, 4), (9, 6), (12, 8)]
        for out in (-1, 1):
            edge = seam if out == -1 else [(12 - x, y) for x, y in seam]
            section = patch(mesh, xy, [], regions=inner_edge_regions(edge, out))
            pts = [
                xy[r[0]] if len(r) == 1 else interpolate(r, xy)
                for r in section["points"]
            ]
            tri = section["triangles"]
            kept = sum(
                area(*(pts[j] for j in tri[i:i + 3])) / 2 for i in range(0, len(tri), 3)
            )
            self.assertAlmostEqual(kept, 108, places=4)
            self.assertTrue(set(xy) <= set(map(tuple, pts)))
        with self.assertRaises(ValueError):
            inner_edge_regions(seam[::-1], -1)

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

    def test_flow_crosses_keys_without_braking_or_overshooting(self):
        default = deepcopy(self.lift)
        default["tracks"]["R.arm"] = [[200, 8], [520, 20], [870, 24], [990, 24], [1210, -3]]
        flow = dict(default, interpolation="flow")

        def arm(clip, ms):
            return evaluate(self.profile, clip, ms)["R.arm"]

        self.assertAlmostEqual(arm(default, 199.9), 8 * 0.9995**2 * (3 - 2 * 0.9995))
        self.assertGreater(arm(flow, 200) - arm(flow, 199.9), 0.003)

        def velocity(t, h):
            # One-sided derivative exact for a cubic, even at a flat hold.
            a, b, c, d = (arm(flow, t + i * h) for i in range(4))
            return (-11 * a + 18 * b - 9 * c + 2 * d) / (6 * h)

        for t in (200, 520, 870, 990, 1210):
            self.assertAlmostEqual(arm(flow, t), arm(default, t))
            self.assertAlmostEqual(velocity(t, -1), velocity(t, 1))
        for t in (870, 990, 1210):
            self.assertAlmostEqual(velocity(t, 1), 0)
        keys = [[0, 0], *default["tracks"]["R.arm"], [default["duration"], 0]]
        for (start, a), (end, b) in zip(keys, keys[1:]):
            for t in range(start, end):
                self.assertTrue(min(a, b) <= arm(flow, t) <= max(a, b))
        self.assertEqual(compose(self.profile, default), compose(self.profile, dict(default, interpolation="ease")))
        with self.assertRaisesRegex(ValueError, "interpolation"):
            compose(self.profile, dict(default, interpolation="spline"))

    def test_articulation_and_drape_require_explicit_garments(self):
        arm = self.profile["arms"]["R"]
        skin, sleeve = arm["layers"]
        self.assertNotIn("articulate", self.build()["arms"][0])
        sleeve["drape"] = 0.67
        with self.assertRaisesRegex(ValueError, "articulated sleeve"):
            self.build()
        arm["articulate"] = 1
        with self.assertRaisesRegex(ValueError, "boolean"):
            self.build()
        arm["articulate"] = True
        item = self.build()["arms"][0]
        self.assertTrue(item["articulate"])
        self.assertEqual([p["drape"] for p in item["panels"] if "drape" in p], [0.67, 0.67])
        skin["drape"] = 0.5
        with self.assertRaisesRegex(ValueError, "articulated sleeve"):
            self.build()
        del skin["drape"]
        for invalid in (-0.1, 1.1, math.nan, True):
            sleeve["drape"] = invalid
            with self.assertRaisesRegex(ValueError, "drape"):
                self.build()

    def test_bind_trace_includes_final_frame_and_reflected_arm(self):
        data = self.build()
        original = joint_trace(data, "lift", 300)
        reflected = joint_trace(data, "lift", 300, reflected=True)
        self.assertEqual(original["format"], "motion-2d/v1")
        self.assertEqual(original["pointIds"][2], "R.wrist")
        self.assertEqual([f["timeMs"] for f in original["frames"]], [0, 300, 600, 900, 1200, 1500, 1600])
        self.assertEqual(original["frames"][0]["points"], original["frames"][-1]["points"])
        pose = sample(data["clips"]["lift"], 600)
        for trace, side, index, state in ((original, "R", 2, pose), (reflected, "L", 5, mirror(pose))):
            x, y = chain(self.profile, state, side)[-1]
            self.assertEqual(trace["frames"][2]["points"][index], dict(x=x, y=y))
        self.assertNotIn("hands", original)
        self.assertNotIn("panels", str(original))
        for step in (0, -1, True):
            with self.assertRaises(ValueError):
                joint_trace(data, "lift", step)
        with self.assertRaises(ValueError):
            joint_trace(data, "unknown")
        data["clips"]["lift"]["tracks"]["R.arm"].pop()
        with self.assertRaisesRegex(ValueError, "compiled track"):
            joint_trace(data, "lift")

    def test_articulated_example_runs_without_a_model_or_sdk(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            export(root, articulated=True)
            data = load(root / "bundle.json")
            self.assertTrue(all(arm["articulate"] for arm in data["arms"]))
            self.assertEqual(load(root / "lift.json")["interpolation"], "flow")
            self.assertGreater(max(data["clips"]["lift"]["tracks"]["R.curl"]), 0.4)
            self.assertIn('id="interpolation"', (root / "studio.html").read_text("utf8"))
            self.assertEqual(len(joint_trace(data, "lift", 20)["frames"]), 81)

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
