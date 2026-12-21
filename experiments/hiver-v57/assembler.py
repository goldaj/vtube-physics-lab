"""Recomposer un essai autonome à partir des deux dépôts. Aucun déploiement."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil

from dynamique import load_base, cases
from lecteur import read, digest

MOC = "Jade_Hiver_Etude.moc3"
CDI = "Jade_Hiver_Etude.cdi3.json"
PAGE = "texture_04.png"


def write(path, data):
    if path.exists():
        if read(path) != data:
            raise FileExistsError("Fichier déjà présent et différent : " + path.name)
        return
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def asset(root, rel):
    path = (root / rel).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"Chemin absent ou extérieur à la livraison : {rel}")
    with path.open("rb") as f:
        if f.read(45).startswith(b"version https://git-lfs"):
            raise ValueError(f"Récupérer le contenu LFS de {rel}")
    return path


def deploy(repo, profile, out, calibration=None, editor=None):
    if not calibration:
        # A profile beside an edited PSD or a stale export is a different experiment.
        checks = read(profile.parent / "empreintes.json")
        for name, value in checks.items():
            if digest(asset(profile.parent, name)) != value:
                raise ValueError(f"Empreinte de l’étude différente pour {name}")
    cfg, base, _ = load_base(repo, profile)
    runtime = profile.parent / "runtime"
    root = (repo / cfg["manifest"]).parent
    original = read(repo / cfg["manifest"])
    refs = original["FileReferences"]
    assert len(refs["Textures"]) == 5
    info = profile.parent / "parametres.json"
    if calibration:
        settings = {k: v["setting"] for k, v in read(calibration)["configuration"].items()}
        write(info, settings)
    variants = cases(cfg, base, read(info))
    assert variants["A0"] == base
    ids = {p["Id"] for p in read(runtime / CDI)["Parameters"]}
    assert {cfg["hem"], *(t["parameter"] for t in cfg["ties"])}.issubset(ids)
    if calibration:
        for name in ("A1", "A2", "B"):
            write(runtime / f"{name}.physics3.json", variants[name])
    for name in ("A1", "A2", "B"):
        if read(runtime / f"{name}.physics3.json") != variants[name]:
            raise ValueError(f"Physique publiée différente du calcul pour {name}")
    # Package one copy of each unique resource. No reference can escape the output.
    files = {p: asset(root, p) for p in refs["Textures"][:4]}
    for group in refs["Motions"].values():
        for entry in group:
            files[entry["File"]] = asset(root, entry["File"])
    for entry in refs["Expressions"]:
        files[entry["File"]] = asset(root, entry["File"])
    for item in (MOC, CDI, PAGE, "A1.physics3.json", "A2.physics3.json", "B.physics3.json"):
        if item in files:
            raise ValueError(f"Conflit de noms avec le témoin : {item}")
        files[item] = asset(runtime, item)
    out.mkdir(parents=True, exist_ok=False)
    for name, file in files.items():
        dest = out / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, dest)
        assert digest(dest) == digest(file)
    for name in ("A1", "A2", "B"):
        manifest = deepcopy(original)
        f = manifest["FileReferences"]
        f.update(Moc=MOC, DisplayInfo=CDI, Physics=f"{name}.physics3.json")
        f["Textures"][-1] = PAGE
        write(out / f"{name}.model3.json", manifest)
        f = read(out / f"{name}.model3.json")["FileReferences"]
        assert read(asset(out, f["Physics"])) == variants[name]
        assert [digest(asset(out, p)) for p in f["Textures"][:-1]] == [
            digest(asset(root, p)) for p in refs["Textures"][:-1]
        ]
    if editor:
        editor.mkdir(parents=True, exist_ok=False)
        src = profile.parent / "source"
        for item in ("Jade_Hiver_Etude.cmo3", "Jade_Hiver.psd"):
            shutil.copyfile(asset(src, item), editor / item)
        sibling = (repo / cfg["pattern"]).parent.parent
        for item in (
            "jade_cubism_v005_r21_rig_only_v2.psd",
            "Jade_Nocturne.psd",
            "Jade_Parure.psd",
            "Jade_Souliers.psd",
        ):
            shutil.copyfile(asset(sibling, item), editor / item)
    print(f"{len(files)} ressources, 3 manifestes, {len(ids)} paramètres. Hiver = 3.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["repo", "profile", "out"]:
        p.add_argument(key, type=Path)
    p.add_argument(
        "--calibration",
        type=Path,
        help="Initialisation, écrit les réglages absents dans la branche",
    )
    p.add_argument(
        "--editor", type=Path, help="Dossier neuf pour les sources complètes côte à côte"
    )
    deploy(**vars(p.parse_args()))
