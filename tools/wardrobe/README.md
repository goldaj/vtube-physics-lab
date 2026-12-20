# Préparer l’atelier de vêtements 2D

[Backlog de fabrication](../../docs/auto-clothing/05-ATELIER-TENUES.md) · [Banc de mesure du mannequin](../../docs/GARMENT_QUALITY_BENCHMARK.md)

Ce dossier réunit les outils réutilisables du Lab. Pour l’instant, seul le **contrôle de préparation** est disponible. Il fonctionne en lecture seule. Il vérifie Node, Python et les dépendances épinglées, puis ouvre, si demandé, les PSD locaux pour compter les calques et relever les dimensions. Il ne valide ni le rendu, ni les droits, ni la connexion à un éditeur.

## Environnement de référence Windows

Depuis la racine du Lab, avec Python 3.11 et Node 22 ou supérieur. La variable `$env:VIRTUAL_ENV` n’est pas nécessaire. Adapter la racine si l’installation locale diffère. L’environnement Python, les caches et les fichiers de travail vivent en dehors de Git.

```powershell
$racine = 'D:\Codex'
$env:TEMP = Join-Path $racine 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $racine 'caches\pip'
$env:npm_config_cache = Join-Path $racine 'caches\npm'
$atelier = Join-Path $racine 'tools\vtube-physics-lab\wardrobe-py311'
$py = Join-Path $atelier 'Scripts\python.exe'
if (!(Test-Path -LiteralPath $atelier)) { python -m venv $atelier }
& $py -m pip install --only-binary=:all: -r tools/wardrobe/requirements.txt
& $py -m pip check
& $py -B tools/wardrobe/preflight.py
npm run check
npm test
node tools/run-garment-quality.mjs
```

PyYAML sert aussi à valider le futur skill avec `quick_validate.py` de `skill-creator`. Le Lab ne redistribue ni l’éditeur, ni son plugin, ni les modèles ou le Core.

## Lecture facultative de sources locales

```powershell
& $py -B tools/wardrobe/preflight.py --psd $sourceCorps --psd $sourceCoiffure
```

Définir les deux variables avec les chemins des fichiers locaux voulus ou ne fournir qu’un seul `--psd`. Les entrées sont numérotées dans l’ordre des arguments. `canvas` contient largeur et hauteur en pixels. `roots` compte les calques et dossiers de premier niveau et `descendants` inclut chaque dossier et son contenu. Le JSON ne contient ni chemin, ni nom de calque, ni image. Le code de sortie vaut zéro pour un contrôle réussi et un en cas d’écart. Un pointeur Git LFS doit être matérialisé avant lecture.

Deux canevas différents demandent de retrouver leurs origines et transformations d’import. Un redimensionnement global ferait dériver les attaches. Garder les sources, rapports détaillés et rendus réels dans l’espace de travail du modèle. La CI du Lab utilise des exemples synthétiques.
