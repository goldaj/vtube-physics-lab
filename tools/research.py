"""GOLD-R&D ledger for VTube Physics Lab. Treat commands as opaque metadata."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
STUDIES = Path("research/studies")
ID = r"[a-z0-9][a-z0-9-]{0,62}"
DIGEST = r"[a-f0-9]{64}"
COMMIT = r"[a-f0-9]{40}"
TEXT = ("hypothesis", "primary_metric", "baseline", "decision_rule", "environment",
        "sample_plan", "uncertainty_plan", "budget", "stop_rule", "replication_plan",
        "scope", "provenance", "exclusions", "minimum_effect", "multiplicity")
ROLES = ("exploration", "validation", "reserved", "fixture", "formal")
PHASES = ("exploratory", "confirmatory", "formal", "data-audit")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def read(path):
    def invalid(value):
        raise ValueError(f"non-standard number: {value}")
    return json.loads(path.read_text(encoding="utf-8"),
                      object_pairs_hook=unique, parse_constant=invalid)


def string(value):
    return isinstance(value, str) and value.strip() and "TODO" not in value


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value)


def digest(content):
    return sha256(content).hexdigest()


def validate(manifest, protocol, name):
    check(isinstance(manifest, dict), "expected a JSON object")
    check(matches(ID, name) and manifest.get("id") == name, "invalid or mismatched ID")
    allowed = {*TEXT, "project", "id", "phase", "commit", "protocol_sha256",
               "registered_at", "commands", "data"}
    check(not manifest.keys() - allowed, "unexpected manifest fields")
    check(manifest.get("project") == "vtube-physics-lab", "wrong project")
    check(manifest.get("phase") in PHASES, "invalid phase")
    check(matches(COMMIT, manifest.get("commit")), "expected full commit SHA")
    check(string(protocol.decode("utf-8")), "empty or unfinished protocol")
    check(manifest.get("protocol_sha256") == digest(protocol), "protocol digest mismatch")
    stamp = manifest.get("registered_at")
    check(isinstance(stamp, str) and re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", stamp), "expected UTC timestamp")
    datetime.fromisoformat(stamp)
    for field in TEXT:
        check(string(manifest.get(field)), f"missing or incomplete {field}")
    commands = manifest.get("commands")
    check(isinstance(commands, list) and commands and all(map(string, commands)),
          "expected non-empty command descriptions")
    data = manifest.get("data")
    check(isinstance(data, list) and data, "missing data references")
    ids, roles = set(), {}
    for item in data:
        check(isinstance(item, dict), "invalid reference")
        key, signature, role = (item.get(k) for k in ("id", "sha256", "role"))
        check(matches(ID, key) and key not in ids, "invalid or duplicate data ID")
        check(matches(DIGEST, signature) and role in ROLES, "invalid data hash or role")
        check(roles.get(signature, role) == role, "one digest in different partitions")
        check(signature not in roles, "duplicate data digest")
        check(set(item) == {"id", "sha256", "role"}, "only data identifiers, hashes and roles")
        ids.add(key)
        roles[signature] = role
    if manifest["phase"] == "confirmatory":
        check("reserved" in roles.values(), "confirmation requires a reserved sample")


def register(root, plan_path, protocol_path, commit):
    plan = read(plan_path)
    check(isinstance(plan, dict), "invalid plan")
    check(not {"project", "registered_at", "protocol_sha256", "commit"} & plan.keys(),
          "remove generated fields from plan")
    protocol = protocol_path.read_text(encoding="utf-8").encode("utf-8")
    name = plan.get("id")
    plan.update(project="vtube-physics-lab", commit=commit, protocol_sha256=digest(protocol),
                registered_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    validate(plan, protocol, name)
    check(name not in check_history(root), "historical ID")
    parent = root / STUDIES
    check(not parent.is_symlink() and parent.resolve().is_relative_to(root.resolve()),
          "invalid study directory")
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / name
    check(not target.exists() and not target.is_symlink(), f"existing study: {name}")
    check_partitions([read(p) for p in parent.glob("*/manifest.json")] + [plan])
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        folder = Path(tmp) / name
        folder.mkdir()
        (folder / "protocol.md").write_bytes(protocol)
        (folder / "manifest.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2)
                                               + "\n", encoding="utf-8", newline="\n")
        folder.rename(target)
    return target


def check_history(root):
    index = read(root / "research/history.json")
    check(isinstance(index, list) and index, "missing historical inventory")
    ids = set()
    for entry in index:
        check(isinstance(entry, dict), "invalid historical entry")
        name = entry.get("id")
        check(matches(ID, name) and name not in ids, "duplicate or invalid historical ID")
        ids.add(name)
        check(entry.get("kind") == "retrospective", "history is retrospective")
        check(entry.get("lab") in ("L0", "L1", "L2", "L3", "N/A"), "invalid Lab level")
        check(entry.get("evidence") in ("N0", "N1"), "use a reviewed record to promote evidence")
        check(entry.get("reproduction") in (None, "R1"), "unverified replication")
        for field in ("scope", "limits"):
            check(string(entry.get(field)), f"missing {field}")
        check(isinstance(entry.get("references"), list) and entry["references"], "no sources")
        for rel in entry["references"]:
            check(string(rel) and not Path(rel).is_absolute(), "invalid relative path")
            path = root / rel
            check(path.resolve().is_relative_to(root.resolve()) and path.is_file(),
                  f"missing or external reference: {rel}")
    return ids


def check_partitions(manifests):
    """A reserved sample must not have been used in an earlier study."""
    reserved = {}
    for manifest in manifests:
        for item in manifest["data"]:
            if item["role"] == "reserved":
                signature = item["sha256"]
                check(signature not in reserved, "reserve already referenced by another study")
                reserved[signature] = (manifest["id"], manifest["registered_at"])
    for manifest in manifests:
        for item in manifest["data"]:
            signature = item["sha256"]
            if signature in reserved and item["role"] != "reserved":
                owner, stamp = reserved[signature]
                check(manifest["registered_at"] > stamp,
                      f'{owner}: reserve already referenced by {manifest["id"]}')

def verify(root):
    ids = check_history(root)
    records = []
    parent = root / STUDIES
    check(parent.is_dir() and not parent.is_symlink(), "missing studies")
    for folder in sorted(parent.iterdir()):
        check(folder.is_dir() and not folder.is_symlink(), "unexpected study entry")
        check(folder.name not in ids, "ID already in history")
        for filename in ("manifest.json", "protocol.md"):
            path = folder / filename
            check(path.is_file() and not path.is_symlink(), f"missing {path}")
        try:
            record = read(folder / "manifest.json")
            validate(record, (folder / "protocol.md").read_bytes(), folder.name)
            records.append(record)
        except ValueError as exc:
            raise ValueError(f"{folder.name}: {exc}") from exc
    check(records, "empty studies")
    check_partitions(records)
    return f"{len(ids)} retrospective, {len(records)} registered"


def unchanged(root, base):
    """Check existing registrations against the base tree, even if re-hashed."""
    check(matches(COMMIT, base), "expected full base SHA")
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root)
    paths = git("ls-tree", "-r", "--name-only", "-z", base, "--", STUDIES.as_posix())
    for name in paths.decode().split("\0"):
        if name and Path(name).name in ("manifest.json", "protocol.md"):
            path = root / name
            check(path.is_file() and path.read_bytes() == git("show", f"{base}:{name}"),
                  f"frozen registration changed: {name}. Create a new ID.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    verify_cmd = sub.add_parser("verify", help="check the register without running any experiment")
    verify_cmd.add_argument("--base", help="full base commit, must be available locally")
    register_cmd = sub.add_parser("register", help="freeze public plan metadata and protocol")
    register_cmd.add_argument("plan", type=Path)
    register_cmd.add_argument("protocol", type=Path)
    register_cmd.add_argument("--commit", required=True, help="full SHA of the code under test")
    args = parser.parse_args()
    try:
        if args.action == "register":
            print(register(ROOT, args.plan, args.protocol, args.commit))
        else:
            result = verify(ROOT)
            if args.base:
                unchanged(ROOT, args.base)
            print(f"STRUCTURE_OK ({result}). No experiments run or conclusions validated.")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Invalid research record: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
