"""Small non-figurative fixtures. Never require an editor, network or proprietary Core."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atelier import parser, run
from extend import without_selectors
from factory import prepare
from pattern import brief_report, catalogue, compose, plan
from quality import (area_ratio, attachment_errors, edge_margin, expected_pieces, material_check, read, seam_area, sha,
                     state_at, visibility_errors)
from rig import lattice, registered_points, sway_offsets, transfer
from runtime_pack import stage
from secondary import physics, stroke
from trace_panels import components, scan, simplify
from vts_pack import bundle, validate


class AppendTest(unittest.TestCase):
    def test_registration_respects_source_and_editable_uv(self):
        points = np.array([[0, 0], [1, 5], [2, 10]])
        row = {"id": "test", "canvas": [2, 2, 4, 6], "rect": [10, 20, 2, 10],
               "rig": {"rails": [[20, 10, 50, 30, 2], [30, 12, 70, 50, 4]]}}
        np.testing.assert_allclose(registered_points(row, points), [[30, 50], [40, 60], [50, 70]])
        np.testing.assert_allclose(registered_points(row, points, material=True), points*2 + [4, 6])
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            registered_points(row, points + [0, 1])
        row["rig"]["rails"][1][4] = -1
        with self.assertRaisesRegex(ValueError, "Invalid"):
            registered_points(row, points)

    def test_removed_axis_preserves_motion_and_nonzero_default(self):
        bindings = [ET.fromstring(f'<b><k xs.n="parameterGuid" xs.ref="{name}"/></b>')
                    for name in ("clothing", "wind")]
        keys = [(i, j) for j in range(3) for i in range(2)]
        grid = ("src", bindings, keys, list(range(6)), 3)
        self.assertIs(without_selectors(grid, {"unknown"}), grid)
        self.assertEqual(without_selectors(grid, {"clothing"})[1:],
                         ([bindings[1]], [(0,), (1,), (2,)], [1, 3, 5], 1))
        self.assertEqual(without_selectors(grid, {"wind", "clothing"})[1:], ([], [()], [3], 0))

    def test_disjoint_selectors(self):
        spec = {"selector": {"id": "outfit", "states": ["old", "new"]}, "hair": "hair",
                "extend": {"visible": ["foot"], "accessory": {
                    "selector": {"id": "clips", "states": ["none", "first", "second"]},
                    "labels": ["None", "First", "Second"], "detach": {"first": [1]}}}}
        clothes = {"id": "skirt", "rig": {"show": [1]}}
        clip = {"id": "second", "rig": {"selector": "clips", "show": [2]}}
        pattern = {"rig": spec, "layers": [clothes, clip]}
        self.assertEqual(expected_pieces(pattern), {"skirt": [1], "second": [2]})
        for row, name, invalid in ((clothes, "show", [0]), (clip, "selector", "hair"),
                                   (clip, "show", [3]), (clip, "show", [])):
            original = row["rig"][name]
            row["rig"][name] = invalid
            with self.assertRaises(ValueError):
                expected_pieces(pattern)
            row["rig"][name] = original


class SecondaryMotionTest(unittest.TestCase):
    def test_attachment_and_swing(self):
        points = np.array([[10., 20.], [10., 40.]])
        pin = {"pivot": [10, 20], "degrees": 30, "bend": 10}
        plus, minus = (stroke(points, pin, sign) for sign in (1, -1))
        np.testing.assert_array_equal(plus[0], [0, 0])
        np.testing.assert_allclose(plus[:, 0], [0, 10])
        np.testing.assert_allclose(plus, minus * [-1, 1])
        hem = {"zones": [{"x": [2, 8, 15, 25], "y": [25, 35, 40, 50], "delta": [3, 0]}]}
        np.testing.assert_array_equal(stroke(points, hem, -1), [[0, 0], [-3, 0]])

    def test_secondary_preserves_original_and_has_a_unique_output(self):
        donor = {"Id": "A", "Input": [{}], "Vertices": [{}, {"Position": {"Y": 1}}],
                 "Output": [{"Destination": {"Id": "x"}}]}
        base = {"Meta": {"PhysicsDictionary": [{"Id": "A"}]}, "PhysicsSettings": [donor]}
        channel = {"group": "B", "name": "Hem", "settings": [.8, .7, 1, 6, 2], "parameter": "y"}
        recipe = {"input": "A", "channels": [channel]}
        result = physics(base, recipe)
        self.assertEqual(result["Meta"]["VertexCount"], 4)
        self.assertEqual(result["PhysicsSettings"][1]["Vertices"][1]["Position"]["Y"], 6)
        self.assertEqual(donor["Vertices"][1]["Position"]["Y"], 1)
        channel["parameter"] = "x"
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            physics(base, recipe)


def save(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


class Geometry(unittest.TestCase):
    def test_control_anchors_and_occlusion(self):
        points = np.array([[1., 2.], [3., 4.]])
        self.assertEqual(attachment_errors(points.copy(), points), [])
        wrong = points.copy()
        wrong[1] += [6, 0]
        self.assertEqual(attachment_errors(wrong, points), [1])
        self.assertTrue(attachment_errors(points*np.nan, points))
        visibility = {"old": [0], "body": [1, 2], "coat": [2]}
        self.assertEqual(visibility_errors(visibility, {"old": 0, "body": 1, "coat": 1}, 2), [])
        self.assertEqual(visibility_errors(visibility, {"old": 1, "body": 1, "coat": 1}, 2), ["old"])
        self.assertEqual(visibility_errors(visibility, {"old": 0, "body": .5}, 1), ["body", "coat"])

    def test_winding_bad_face_and_non_affine_donor(self):
        rest = np.array([[0., 0.], [10., 0.], [0., 10.], [10., 10.]])
        tri = np.array([[0, 1, 2]])
        self.assertEqual(area_ratio(rest, rest, tri)[0], 1)
        self.assertLess(area_ratio(rest[[0, 2, 1, 3]], rest, tri)[0], 0)
        distorted = rest.copy()
        distorted[3, 0] += 3
        with self.assertRaisesRegex(ValueError, "Non-affine"):
            transfer(rest, distorted, rest, [distorted])

    def test_weighted_transfer_and_rigid_attachment_not_canvas_pinning(self):
        rest = np.array([[0., 0.], [8., 0.], [0., 10.], [8., 10.]])
        local = rest/10 + 3
        moved = local + [[.2, 0], [.1, -.4], [.2, 0], [1, 0]]
        warped = transfer(rest, local, rest, [local, moved])
        np.testing.assert_allclose(warped[1], moved)
        pin = transfer(rest, local, rest, [local, moved], pin=[0., 0.])
        np.testing.assert_allclose(pin[1], local+[.2, 0])
        self.assertGreater(np.linalg.norm(pin[1]-pin[0]), 0)

    def test_grid_trim_and_seam(self):
        mask = np.zeros((96, 96), np.uint8)
        with self.assertRaisesRegex(ValueError, "Empty"):
            lattice(mask, 8)
        mask[6:9, 6:9] = 255
        vertices, triangles, edges = lattice(mask, 8)
        self.assertLess(vertices[:, 0].max(), mask.shape[1])
        self.assertEqual(triangles.shape[1], 3)
        self.assertEqual(len(edges), len(set(map(tuple, edges))))
        self.assertEqual(seam_area(((0, 0), mask), ((2, 2), mask)), 1)
        self.assertEqual(seam_area(((0, 0), mask), ((3, 3), mask)), 0)

    def test_taper_keeps_attachment_and_respects_the_source_origin(self):
        layer = {"id": "puff", "rect": [100, 25, 30, 60], "canvas": [2, 3, 10, 4],
                 "rig": {"taper": [35, 55, 120, .25]}}
        points = np.array([[0, 0], [0, 20], [0, 30], [20, 45], [24, 50]])
        np.testing.assert_allclose(registered_points(layer, points),
                                   [[10, 4], [15, 64], [20, 94], [50, 139], [56, 154]])
        np.testing.assert_allclose(registered_points(layer, points, material=True),
                                   points * [2, 3] + [10, 4])
        layer["rig"]["taper"][3] = 1
        with self.assertRaisesRegex(ValueError, "Invalid taper"):
            registered_points(layer, points)

    def test_local_sway_keeps_the_upper_attachment_and_sides_stationary(self):
        zone = dict(x=[1, 3, 5, 7], y=[5, 7, 9, 11], delta=[6, -2])
        points = np.array([[4, 4], [4, 6], [3, 8], [1, 8], [7, 9], [5, 11]])
        np.testing.assert_allclose(sway_offsets(points, [zone]),
                                   [[0, 0], [3, -1], [6, -2], [0, 0], [0, 0], [0, 0]])
        with self.assertRaisesRegex(ValueError, "does not reach"):
            sway_offsets(points+30, [zone])
        with self.assertRaisesRegex(ValueError, "envelope"):
            sway_offsets(points, [dict(zone, y=[3, 3, 4, 7])])

    def test_limb_adjustment_preserves_cuff_sampling_and_hand_shape(self):
        fit = dict(rootY=10, lockY=40, ramp=10, joint=[30, 110], blendY=90,
                   lengthScale=.94, tipScale=.9, axisSlope=-.3, drift=[[55, 110, 2]])
        row = {"id": "arm", "canvas": [2, 2, 10, 10], "rig": {"limbFit": fit}}
        src = np.array([[10, 0], [10, 15], [10, 50], [5, 65], [15, 65]])
        np.testing.assert_allclose(registered_points(row, src, material=True), src * 2 + 10)
        np.testing.assert_allclose(registered_points(row, src),
                                   [[30, 10], [30, 40], [32, 104], [23, 131], [41, 131]])
        fit["lengthScale"] = .1
        with self.assertRaisesRegex(ValueError, "Folded limbFit"):
            registered_points(row, src)
        fit["joint"] = [30, 40]
        with self.assertRaisesRegex(ValueError, "Invalid limbFit"):
            registered_points(row, src)

    def test_contact_alone_does_not_prove_a_cuff_fits(self):
        limb = ((40, 100), np.full((16, 20), 255))
        cuff = ((38, 104), np.full((10, 24), 255))
        band = [105, 113]
        for side in ("left", "right"):
            self.assertEqual(edge_margin(cuff, limb, band, side, [0, 3], "sleeve"), [2, 2])
            shifted = ((34, 104), cuff[1])
            self.assertGreater(seam_area(shifted, limb), 0)
            with self.assertRaisesRegex(ValueError, "Edge fit"):
                edge_margin(shifted, limb, band, side, [0, 3], "sleeve")
        cuff[1][4] = 0
        with self.assertRaisesRegex(ValueError, "Missing material"):
            edge_margin(cuff, limb, band, "left", [0, 3], "sleeve")

    def test_direct_events_seek_and_same_tick(self):
        events = [(1., 2), (2., 1), (2., 0)]
        self.assertEqual([state_at(events, t) for t in (0, 1, 1.99, 2., 1., 0)], [0, 2, 2, 0, 2, 0])
        with self.assertRaisesRegex(ValueError, "Unsorted"):
            state_at(events[::-1], 0)

    def test_trace_concavity_keeps_review_flag_and_split_components(self):
        m = np.zeros((10, 12), bool)
        m[2:7, 0:4] = True
        m[3:5, 1:3] = False
        m[7:9, 8:10] = True
        sections = components(m, 30, 50, 1, .2)
        self.assertEqual([p["pixels"] for p in sections], [16, 4])
        self.assertEqual(sections[0]["box"], [30, 52, 34, 57])
        self.assertTrue(sections[0]["review"])
        self.assertEqual(len(simplify([[1, 1, 2], [2, 1, 8], [3, 1, 2]], .5)), 3)


class Pattern(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.profile = self.root/"pattern.json"
        art = self.root/"fabric.png"
        Image.new("RGBA", (40, 40), (155, 99, 30, 255)).save(art)
        source = self.root/"sample.cmo3"
        source.write_bytes(b"fixture for material tests only")
        self.rig = {"canvas": [80, 80], "regions": {"waist": "Mesh"}, "sourceSha256": sha(source),
                    "original": ["Mesh"], "selector": {"id": "ParamStyle", "name": "Look",
                    "states": ["first", "second"]}, "labels": ["Original", "Next"], "seams": [["A", "B", 1]]}
        self.brief = {"version": 1, "label": "Next", "id": "second", "model": "Test",
                      "description": "Two strips", "pieces": [{"name": "Fabric", "region": "waist", "fit": "free"}]}
        save(self.root/"sample.json", self.brief)
        pieces = [{"id": name, "rows": [[i+2, 6, 28], [i+22, 6, 28]],
                   "rig": {"part": "PartTest", "donor": "Mesh", "order": 500+i, "show": [1]}}
                  for i, name in ((0, "A"), (10, "B"))]
        self.data = {"version": 1, "output": "Example", "brief": "sample.json", "targets": ["vts"],
                     "source": source.name, "rig": self.rig, "atlasSize": 256, "profile": "Test",
                     "sheets": [{"file": art.name, "sha256": sha(art), "transform": [2, 2, 0, 0],
                                 "size": [40, 40], "id": "TestPanel", "pieces": pieces}]}
        save(self.profile, self.data)

    def test_brief_questions_and_identity(self):
        complete = brief_report(self.data, self.brief)
        self.assertEqual(complete["questions"], [])
        self.assertTrue(complete["ok"])
        self.assertEqual(len(brief_report(self.data, {"description": "Un truc différent"})["questions"]), 2)
        self.assertFalse(brief_report(self.data, dict(self.brief, model="Other"))["ok"])
        self.assertEqual(brief_report(self.data, dict(self.brief, id="third"))["mode"], "new")
        self.assertFalse(brief_report(self.data, dict(self.brief, visibility="overlay"))["ok"])

    def test_impact_distinguishes_sharing_repacking_and_redrawing(self):
        source = self.root/"before.json"
        target = self.root/"after.json"
        piece = {"id": "arm", "sha256": "same-art", "atlas": [10, 10], "rig": {"show": [1]}}
        data = {"rig": self.rig, "atlas": {"size": 256}, "layers": [piece]}
        save(source, data)
        data["rig"]["selector"]["states"].append("third")
        piece["rig"]["show"].append(2)
        piece["atlas"] = [20, 20]
        save(target, data)
        args = parser().parse_args(["impact", str(source), str(target), "--only", "third"])
        summary, report = run(args)
        self.assertEqual(summary, {"states": ["third"], "pieces": ["arm"], "repacked": 1})
        self.assertEqual(report["repacked"], ["arm"])
        piece["rig"]["taper"] = [40, 50, 20, .15]
        save(target, data)
        with self.assertRaisesRegex(ValueError, "Unexpected outfit changes second"):
            run(args)
        args.only = None
        self.assertEqual(run(args)[1]["changed"]["arm"], ["second", "third"])

    def test_existing_source_art_and_states(self):
        original = plan(self.profile)
        self.assertEqual(original, plan(self.profile))
        self.assertEqual(scan(self.root/"fabric.png", box=(2, 2, 12, 12))["components"][0]["pixels"], 100)
        bad = read(self.profile)
        bad["rig"]["selector"]["states"][1] = "first"
        with self.assertRaises(ValueError):
            catalogue(bad["rig"])
        bad = read(self.profile)
        bad["sheets"][0]["pieces"][0]["rig"]["show"] = [0]
        with self.assertRaisesRegex(ValueError, "preserved"):
            plan(self.profile, profile=bad)
        (self.root/"fabric.png").write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError, "Stale"):
            plan(self.profile)

    def test_default_outfit_shares_only_declared_replacements(self):
        data = read(self.profile)
        data["rig"]["replaced"] = ["Mesh"]
        with self.assertRaisesRegex(ValueError, "missing replacement"):
            plan(self.profile, profile=data)
        for panel in data["sheets"][0]["pieces"]:
            panel["rig"]["show"].insert(0, 0)
        self.assertEqual(plan(self.profile, profile=data)["visibility"],
                         {"Mesh": [], "A": [0, 1], "B": [0, 1]})
        panel["rig"]["donor"] = "Other"
        with self.assertRaisesRegex(ValueError, "preserved"):
            plan(self.profile, profile=data)

    def test_piece_can_reuse_registration_with_a_pinned_revision(self):
        baseline = plan(self.profile)
        image = self.root/"revision.png"
        Image.new("RGBA", (40, 40), (160, 80, 5, 245)).save(image)
        ref = {"file": image.name, "sha256": sha(image)}
        self.data["sheets"][0]["pieces"][0]["art"] = ref
        revised = plan(self.profile, profile=self.data)
        self.assertNotEqual(baseline["digest"], revised["digest"])
        self.assertEqual(baseline["panels"], revised["panels"])
        Image.new("RGBA", (39, 40), (160, 80, 5, 245)).save(image)
        with self.assertRaisesRegex(ValueError, "Stale"):
            plan(self.profile, profile=self.data)
        ref["sha256"] = sha(image)
        with self.assertRaisesRegex(ValueError, "Misaligned"):
            plan(self.profile, profile=self.data)

    def test_revise_cli_limits_changes_and_never_replaces_a_profile(self):
        image, target = self.root/"new.png", self.root/"revised.json"
        Image.new("RGBA", (40, 40), (160, 80, 5, 245)).save(image)
        def revision(*pieces):
            return run(parser().parse_args(["--profile", str(self.profile), "revise",
                                            str(image), str(target), *pieces, "--output", "Look2",
                                            "--brief", str(self.root/"sample.json")]))
        for pieces in [("A", "A"), ("missing",)]:
            with self.assertRaises(ValueError):
                revision(*pieces)
            self.assertFalse(target.exists())
        summary, fitted = revision("B")
        self.assertEqual(summary["states"], ["second"])
        self.assertEqual(fitted, plan(target))
        changed = read(target)
        self.assertEqual(changed["sheets"][0]["pieces"][1].pop("art"), {"file": image.name, "sha256": sha(image)})
        self.assertEqual(changed, dict(self.data, output="Look2"))
        with self.assertRaisesRegex(ValueError, "new profile"):
            revision("A")
        self.assertEqual(read(self.profile), self.data)

    def test_revise_cli_refuses_wrong_sheet_size_and_mismatched_brief(self):
        new = self.root/"small.png"
        Image.new("RGBA", (30, 40)).save(new)
        args = parser().parse_args(["--profile", str(self.profile), "revise", str(new),
                                    str(self.root/"unused.json"), "A", "--output", "Test2"])
        with self.assertRaisesRegex(ValueError, "Misaligned"):
            run(args)
        args.brief = self.root/"different.json"
        save(args.brief, dict(self.brief, id="first"))
        with self.assertRaisesRegex(ValueError, "requested outfit"):
            run(args)
        self.assertFalse(args.new_profile.exists())

    def test_compose_keeps_indices_and_inherits_shared_seams(self):
        brief = self.root/"next.json"
        save(brief, dict(self.brief, id="third", label="Three"))
        extra = {"version": 1, "id": "third", "output": "Variant", "reuse": ["A", "B"],
                 "sheets": [{"id": "Accessory", "file": "fabric.png", "transform": [1, 1, 0, 0],
                             "pieces": [{"id": "Pin", "rows": [[5, 8, 15], [12, 8, 15]],
                                         "rig": {"part": "PartPin", "region": "waist", "order": 510}}]}]}
        result = compose(self.profile, brief, extra)
        fitted = plan(self.profile, profile=result)
        self.assertEqual(fitted["visibility"], {"Mesh": [0], "A": [1, 2], "B": [1, 2], "Pin": [2]})
        self.assertEqual(fitted["seams"], [["A", "B", 1], ["A", "B", 2]])
        self.assertEqual(result["sheets"][-1]["pieces"][0]["rig"]["donor"], "Mesh")
        self.assertEqual(read(self.profile), self.data)
        with self.assertRaisesRegex(ValueError, "Missing shared"):
            compose(self.profile, brief, dict(extra, reuse=["bad"]))

    def test_psd_build_reuse_and_stale_failures(self):
        dest = self.root/"cut"
        self.assertFalse(prepare(self.profile, dest)["reuse"])
        self.assertTrue(prepare(self.profile, dest)["reuse"])
        self.assertEqual(material_check(dest)["seams"], 1)
        save(self.profile, dict(self.data, atlasSize=512))
        with self.assertRaisesRegex(ValueError, "changed"):
            prepare(self.profile, dest)
        save(self.profile, self.data)
        (dest/"A.png").write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "Stale"):
            material_check(dest)
        with self.assertRaisesRegex(ValueError, "files changed"):
            prepare(self.profile, dest)

    def test_runtime_keeps_old_pages_rejects_accidental_repaints(self):
        baseline = self.root/"reference.json"
        native = self.root/"raw.model3.json"
        (self.root/"previous.moc3").write_bytes(b"fixture-old")
        (self.root/"export.moc3").write_bytes(b"fixture-new")
        (self.root/"other.png").write_bytes(b"fixture-page")
        save(self.root/"display.json", {})
        save(self.root/"physics.json", {"PhysicsSettings": [{}]})
        save(baseline, {"FileReferences": {"Moc": "previous.moc3", "Textures": ["fabric.png"],
                                           "Physics": "physics.json"}})
        save(native, {"FileReferences": {"Moc": "export.moc3", "Textures": ["fabric.png", "other.png"],
                                         "DisplayInfo": "display.json"}})
        save(self.profile, dict(self.data, model=baseline.name, delivery={"manifest": "Model.model3.json"}))
        target = self.root/"app"
        result = stage(self.profile, native, target, "new")
        self.assertEqual(result["pages"], 2)
        self.assertEqual(result["physicsGroups"], 1)
        refs = read(target/"Model.model3.json")["FileReferences"]
        self.assertEqual(refs["Textures"][0], "fabric.png")
        self.assertEqual((target/refs["Moc"]).read_bytes(), b"fixture-new")
        self.assertFalse((target/"previous.moc3").exists())
        with self.assertRaisesRegex(ValueError, "new staging"):
            stage(self.profile, native, target, "new")
        broken = read(native)
        broken["FileReferences"]["Textures"][0] = "other.png"
        save(native, broken)
        with self.assertRaisesRegex(ValueError, "page 0 changed"):
            stage(self.profile, native, self.root/"other", "new")

    def test_retouch_uses_named_panels_and_a_fresh_public_page(self):
        before, after = self.root/"before", self.root/"after"
        prepare(self.profile, before)
        original = sha(before/"atlas.png")
        straight = [[0, 0], [255, 255]]
        self.data["sheets"][0]["tone"] = {
            "key": [1, 0, 0, 30, 50], "red": [[0, 0], [155, 175], [255, 255]],
            "green": straight, "blue": straight,
        }
        save(self.profile, self.data)
        prepare(self.profile, after)
        (self.root/"sample.moc3").write_bytes(b"fixture")
        manifest = self.root/"sample.model3.json"
        save(manifest, {"FileReferences": {"Moc": "sample.moc3", "Textures": ["before/atlas.png"]}})
        output = self.root/"result"
        args = parser().parse_args(["--profile", str(self.profile), "retouch", str(before), str(after),
                                    str(output), "A", "--manifest", str(manifest), "--tag", "test", "--page", "0"])
        with self.assertRaisesRegex(ValueError, "changed panels"):
            run(args)
        self.assertFalse(output.exists())
        args.pieces.append("B")
        summary, _ = run(args)
        self.assertEqual(sha(before/"atlas.png"), original)
        self.assertEqual(sha(output/"sample.moc3"), sha(self.root/"sample.moc3"))
        texture = read(output/manifest.name)["FileReferences"]["Textures"][0]
        self.assertEqual(texture, f"mobile/test-{summary['sha256'][:10]}/atlas.png")
        self.assertFalse((output/"before/atlas.png").exists())
        self.assertEqual(set(summary["panels"]), {"A", "B"})
        with Image.open(output/texture) as page, Image.open(before/"atlas.png") as old:
            data, previous = np.array(page), np.array(old)
            self.assertTrue(np.array_equal(data[:, :, 3], previous[:, :, 3]))
            self.assertTrue(np.all(data[:, :, 0][data[:, :, 3] > 0] == 175))
        with self.assertRaisesRegex(ValueError, "new destination"):
            run(args)

    def test_material_uses_exact_rig_page_layout_and_drawing(self):
        manifest = self.root/"sample.model3.json"
        moc = self.root/"sample.moc3"
        moc.write_bytes(b"synthetic geometry")
        atlas = self.root/"fabric.png"
        layout, mapping = self.root/"layout.json", self.root/"map.json"
        save(layout, {"atlas": {"size": 40}, "layers": [
            {"id": "Panel", "rect": [0, 0, 5, 5], "atlas": [10, 10]}]})
        save(manifest, {"FileReferences": {"Moc": moc.name, "Textures": [atlas.name]}})
        save(mapping, {"version": 1, "mocSha256": sha(moc), "page": 0, "textureSha256": sha(atlas),
                       "artSha256": sha(atlas), "layoutSha256": sha(layout),
                       "maps": [{"pieces": ["Panel"], "rows": [[0, 0, 0, 0, 4, 4], [4, 4, 0, 0, 4, 4]],
                                 "bias": [10, -5, 2]}]})
        dest = self.root/"result"
        args = parser().parse_args(["--profile", str(self.profile), "material", str(mapping),
                                    str(layout), str(atlas), str(dest), "--manifest", str(manifest)])
        summary, _ = run(args)
        self.assertEqual(summary["pieces"], 1)
        self.assertEqual(sha(dest/moc.name), sha(moc))
        self.assertEqual(sha(dest/manifest.name), sha(manifest))
        with Image.open(dest/atlas.name) as im:
            self.assertEqual(im.getpixel((10, 10)), (165, 94, 32, 255))
            self.assertEqual(im.getpixel((9, 10)), (155, 99, 30, 255))
        with self.assertRaisesRegex(ValueError, "new destination"):
            run(args)
        args.folder = self.root/"other"
        save(layout, {})
        with self.assertRaisesRegex(ValueError, "Registration"):
            run(args)
        self.assertFalse(args.folder.exists())
        moc.write_bytes(b"different geometry")
        with self.assertRaisesRegex(ValueError, "Rig mismatch"):
            run(args)

    def test_portable_package_distinct_identity_and_switches(self):
        motion = self.root/"idle.motion3.json"
        save(motion, {})
        manifest = self.root/"sample.model3.json"
        (self.root/"sample.moc3").write_bytes(b"non-runtime fixture")
        save(manifest, {"FileReferences": {"Moc": "sample.moc3", "Textures": ["fabric.png"],
             "Motions": {"Idle": [{"File": motion.name}]}, "Expressions": []}})
        template = self.root/"template.vtube.json"
        save(template, {"Name": "Original", "ModelFolder": "<VTS_MODEL_BASE_PATH_PLACEHOLDER>",
                        "FileReferences": {"Model": manifest.name},
                        "Hotkeys": [{"Action": "ToggleExpression", "File": "exp.exp3.json"}]})
        save(self.profile, dict(self.data, delivery={"vtsTemplate": template.name}))
        dest = self.root/"first"/"Candidate"
        archive = self.root/"candidate.zip"
        first = bundle(self.profile, manifest, dest, archive)
        self.assertEqual((first["switchActions"], first["maxHotkeyFadeMs"]), (2, 0))
        second = bundle(self.profile, manifest, self.root/"second"/"Candidate", self.root/"second.zip")
        self.assertEqual(first, second)
        self.assertEqual(validate(dest)["hotkeys"], 2)
        self.assertEqual(read(template)["Name"], "Original")
        for i, key in enumerate(read(dest/"Candidate.vtube.json")["Hotkeys"]):
            self.assertFalse(key["IsGlobal"])
            self.assertEqual(key["FadeSecondsAmount"], 0)
            exp = read(dest/"expressions"/key["File"])
            self.assertEqual(exp["Parameters"], [{"Id": "ParamStyle", "Value": i, "Blend": "Overwrite"}])
        config = dest/"Candidate.vtube.json"
        settings = read(config)
        settings["Hotkeys"][0]["FadeSecondsAmount"] = .009999999776482582
        config.write_text(json.dumps(settings), encoding="utf-8")
        self.assertEqual(validate(dest, self.data)["maxHotkeyFadeMs"], 10)
        damaged = dest/"expressions"/settings["Hotkeys"][0]["File"]
        original = damaged.read_text(encoding="utf-8")
        for field, value in (("FadeInTime", .1), ("FadeOutTime", .3), ("Value", 1),
                             ("Blend", "Add"), ("Id", "ParamOther"), ("Value", False)):
            with self.subTest(field=field, new_value=value):
                payload = json.loads(original)
                target = payload if field.startswith("Fade") else payload["Parameters"][0]
                target[field] = value
                damaged.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Expression fade|Invalid switch"):
                    validate(dest, self.data)
        damaged.write_text(original, encoding="utf-8")
        settings["Hotkeys"][0]["IsActive"] = False
        config.write_text(json.dumps(settings), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "No active toggle"):
            validate(dest, self.data)
        with self.assertRaises(FileExistsError):
            bundle(self.profile, manifest, dest)
        (dest/motion.name).unlink()
        with self.assertRaises(FileNotFoundError):
            validate(dest)


if __name__ == "__main__":
    unittest.main()
