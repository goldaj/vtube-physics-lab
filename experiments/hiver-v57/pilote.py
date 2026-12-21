"""Point d'entrée de l'expérience. Aucun SDK ni contenu du modèle embarqué."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from lecteur import HERE, digest, read

FILM = "Comparatif-Jade-Hiver"
BOARD = "Plans-synchronises"


def main(args):
    repo = args.jade.resolve()
    out = args.sortie.resolve()
    profile = repo / "jade-modeling" / "recherche" / "hiver-v57" / "profil.json"
    if out.exists() or any(out.is_relative_to(r) for r in [repo, HERE.parents[1]]):
        raise ValueError("Choisir un nouveau répertoire de travail hors des deux dépôts")
    if not profile.is_file():
        raise ValueError("La branche Jade doit contenir la recherche hiver-v57")
    full = args.mode == "complet"
    rebuild = args.mode in ("sources", "complet")
    if full:
        if not (
            args.sdk
            and args.sdk.is_dir()
            and all(x and x.is_file() for x in [args.core, args.chromium, args.lecteur])
        ):
            raise ValueError("Fournir --sdk, --core, --chromium et --lecteur")
        if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
            raise ValueError("FFmpeg et ffprobe sont requis pour le film")
    if rebuild and not shutil.which("node"):
        raise ValueError("Node 22 ou plus récent est nécessaire à la découpe")
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE", "0") not in ("", "0"):
        raise ValueError("Conserver les assertions Python pendant les mesures")
    out.mkdir(parents=True)
    env = os.environ.copy()
    env.update(
        TEMP=str(out),
        TMP=str(out),
        TMPDIR=str(out),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
    )
    env["PYTHONPATH"] = os.pathsep.join(
        map(
            str,
            [
                repo / "jade-modeling" / "tools",
                HERE.parents[1] / "tools" / "wardrobe",
                repo / "tools",
                env.get("PYTHONPATH", ""),
            ],
        )
    ).rstrip(os.pathsep)

    def run(name, *params):
        print("·", name, flush=True)
        executable = "node" if name.endswith(".mjs") else sys.executable
        subprocess.run([executable, str(HERE / name), *map(str, params)], env=env, check=True)

    bundle = out / "lecture"
    run("assembler.py", repo, profile, bundle, "--editor", out / "edition")
    if not rebuild:
        return
    work = out / "atelier"
    run("decoupe.mjs", repo, profile, work)
    run("essayage.py", work, profile)
    run("montage.py", repo, profile, work, work / "rig")
    for item in ["Jade_Hiver.psd", "Jade_Hiver_Etude.cmo3"]:
        if digest(out / "edition" / item) != digest(work / "rig" / item):
            raise ValueError(f"{item} divergent. Comparer les sources avant toute nouvelle mesure.")
    print("PSD et CMO3 conformes à la branche Jade.", flush=True)
    if not full:
        return
    media = out / "rapport"
    data = media / "donnees"
    data.mkdir(parents=True)
    for name in ("separation.json", "montage.json"):
        shutil.copyfile(work / name, data / name)
    if args.intervalles:
        shutil.copyfile(args.intervalles, data / "intervalles.json")
    setup = (repo, profile, args.sdk, args.chromium)
    run("reglage.py", *setup, data / "reglage.json")
    settings = {k: v["setting"] for k, v in read(data / "reglage.json")["configuration"].items()}
    if settings != read(profile.parent / "parametres.json"):
        raise ValueError("Calibrage divergent. Vérifier la pile Web et l'ordre des candidats.")
    run("traces.py", *setup, bundle, data)
    run("mesures.py", repo, profile, bundle, args.core, data)
    run("couverture.py", bundle, args.core, data)
    run("recette.py", repo, args.sdk, args.chromium, bundle, data)
    run("cadence.py", *setup, bundle, data)
    run("cout.py", *setup, bundle, data)
    for stem, flags in [(FILM, []), (BOARD, ["--board"])]:
        run("film.py", repo, args.sdk, args.chromium, bundle, data, media / (stem + ".mp4"), *flags)
        shutil.copyfile(media / (stem + ".json"), data / (stem + ".json"))
    shutil.copyfile(HERE / "comparer.html", media / "Comparer.html")
    run("verifier_lecture.py", media, args.lecteur)
    run("bilan.py", repo, profile, bundle, data, media / "resultats.json")
    run("courbes.py", data, media / "Mouvement.svg")
    print("Rapport terminé", media)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("jade", type=Path, help="Racine de la branche Jade de recherche")
    p.add_argument("sortie", type=Path, help="Nouveau dossier local hors dépôt")
    p.add_argument("--mode", choices=["paquets", "sources", "complet"], default="paquets")
    p.add_argument(
        "--sdk", type=Path, help="Dossier contenant les quatre bibliothèques Web de Jade"
    )
    p.add_argument("--core", type=Path, help="Bibliothèque native installée")
    p.add_argument("--chromium", type=Path, help="Exécutable de rendu compatible Playwright")
    p.add_argument(
        "--lecteur",
        type=Path,
        help="Exécutable Chromium avec H.264 pour contrôler le lecteur local",
    )
    p.add_argument(
        "--intervalles", type=Path, help="Bloc RAF antérieur facultatif, intervalles en ms"
    )
    main(p.parse_args())
