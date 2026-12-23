"""Contract tests on temporary registrations, without access to any model."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import research


class Ledger(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "research").mkdir()
        (self.root / "source.md").write_text("source")
        self.history = self.root / "research/history.json"
        self.history.write_text(json.dumps([dict(kind="retrospective", id="archive",
            lab="L0", evidence="N1", reproduction=None, scope="synthetic", limits="test only",
            references=["source.md"])]))
        self.base = research.ROOT / research.STUDIES / "mesh-report-audit-01"
        self.record = research.read(self.base / "manifest.json")
        self.plan = {k: v for k, v in self.record.items()
                     if k not in ("project", "registered_at", "commit", "protocol_sha256")}
        self.plan["id"] = "case-01"
        self.plan_path = self.root / "plan.json"
        self.protocol = self.root / "plan.md"
        self.protocol.write_bytes(b"synthetic\r\n")

    def register(self):
        self.plan_path.write_text(json.dumps(self.plan))
        return research.register(self.root, self.plan_path, self.protocol, self.record["commit"])

    def test_roundtrip_normalizes_line_endings_and_never_executes(self):
        self.plan["commands"] = [f"touch {self.root / 'should-not-exist'}"]
        target = self.register()
        self.assertEqual((target / "protocol.md").read_bytes(), b"synthetic\n")
        self.assertEqual(research.verify(self.root), "1 retrospective, 1 registered")
        self.assertFalse((self.root / "should-not-exist").exists())

    def test_no_overwrite_of_history_or_record(self):
        self.register()
        with self.assertRaisesRegex(ValueError, "existing"):
            self.register()
        self.plan["id"] = "archive"
        with self.assertRaisesRegex(ValueError, "historical"):
            self.register()

    def test_tampering(self):
        folder = self.register()
        (folder / "protocol.md").write_bytes(b"adjusted after seeing data")
        with self.assertRaisesRegex(ValueError, "digest"):
            research.verify(self.root)

    def test_incomplete_or_invalid_metadata(self):
        for field, value in (("id", "../case"), ("phase", "completed"), ("commands", []),
                             ("budget", "TODO"), ("data", []), ("primary_metric", "  "),
                             ("commit", "latest"), ("registered_at", "2026-02-31T12:00:00Z"),
                             ("additional_path", "local-models/")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                research.validate({**self.record, field: value},
                                  (self.base / "protocol.md").read_bytes(), self.record["id"])

    def test_partitions(self):
        self.plan["phase"] = "confirmatory"
        with self.assertRaisesRegex(ValueError, "reserved"):
            self.register()
        item = self.plan["data"][0]
        self.plan["data"].append(dict(item, id="other", role="reserved"))
        with self.assertRaisesRegex(ValueError, "partitions"):
            self.register()
        self.plan["data"][1]["sha256"] = "c" * 64
        self.register()

    def test_no_private_path_or_duplicate_data(self):
        self.plan["data"].append(copy.copy(self.plan["data"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.register()
        self.plan["data"].pop()
        self.plan["data"][0]["path"] = "/private"
        with self.assertRaisesRegex(ValueError, "identifiers"):
            self.register()

    def test_duplicate_keys_and_invalid_values(self):
        for raw in ('{"id":"a","id":"b"}', '{"x":NaN}'):
            self.plan_path.write_text(raw)
            with self.assertRaises(ValueError):
                research.read(self.plan_path)

    def test_duplicate_digest_under_another_id(self):
        self.plan["data"].append(dict(self.plan["data"][0], id="duplicate"))
        with self.assertRaisesRegex(ValueError, "duplicate data digest"):
            self.register()

    def test_prior_exploration_disqualifies_reserve(self):
        self.plan["data"][0]["role"] = "exploration"
        self.register()
        self.plan["id"] = "case-02"
        self.plan["phase"] = "confirmatory"
        self.plan["data"][0]["role"] = "reserved"
        with self.assertRaisesRegex(ValueError, "reserve already referenced"):
            self.register()
        self.assertFalse((self.root / research.STUDIES / "case-02").exists())

    def test_history_references(self):
        (self.root / "source.md").unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            research.check_history(self.root)

    def test_preserve_old_registrations_even_when_rehashed(self):
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()
        folder = self.register()
        git("init", "-q")
        git("add", "research")
        git("-c", "user.name=Tests", "-c", "user.email=tests@example.invalid",
            "commit", "-qm", "registration")
        base = git("rev-parse", "HEAD")
        research.unchanged(self.root, base)
        shutil.rmtree(folder)
        self.protocol.write_bytes(b"changed")
        self.register()
        research.verify(self.root)
        with self.assertRaisesRegex(ValueError, "frozen"):
            research.unchanged(self.root, base)


if __name__ == "__main__":
    unittest.main()
