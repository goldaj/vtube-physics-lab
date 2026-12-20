"""Run the pinned tool environment from a skill symlink or explicit Lab checkout."""
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    home = Path(os.environ.get("WARDROBE_HOME", "D:/Codex/tools/vtube-physics-lab"))
    config = home/"atelier.local.json"
    prefs = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    lab = Path(os.environ.get("WARDROBE_LAB", Path(__file__).resolve().parents[3]))
    cli = lab/"tools"/"wardrobe"/"atelier.py"
    python = Path(os.environ.get("WARDROBE_PYTHON", prefs.get("python", sys.executable)))
    if not cli.is_file() or not python.is_file():
        raise SystemExit("Set WARDROBE_LAB and WARDROBE_PYTHON or run tools/wardrobe/setup.ps1")
    env = os.environ.copy()
    # Do not silently use the default avatar adapter for an explicit foreign profile.
    own_profile = any(arg == "--profile" or arg.startswith("--profile=") for arg in sys.argv[1:])
    for name in ("profile", "adapter", "core", "temp", "cache"):
        if prefs.get(name) and not (own_profile and name in ("profile", "adapter")):
            env.setdefault("WARDROBE_"+name.upper(), str(prefs[name]))
    if env.get("WARDROBE_TEMP"):
        env["TEMP"] = env["TMP"] = env["TMPDIR"] = env["WARDROBE_TEMP"]
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_MAX_THREADS="1", OMP_NUM_THREADS="1")
    return subprocess.call([str(python), "-B", str(cli), *sys.argv[1:]], env=env)


if __name__ == "__main__":
    raise SystemExit(main())
