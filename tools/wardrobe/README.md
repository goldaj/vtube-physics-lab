# Atelier de tenues Live2D

Pour le mouvement des cheveux et les accessoires solidaires du crâne, suivre [l’atelier des mèches](hair/README.md). Il partage le lecteur de géométrie des gestes.

Un modèle possédant déjà plusieurs tenues accepte un [profil d’extension](../../skills/live2d-outfit/references/formats.md#étendre-une-garde-robe-existante). `build` ajoute une valeur en conservant les grilles d’animation existantes. `verify` recroise poses, coupes, tenues et accessoires dans Cubism Core. Les [mesures de fabrication](../../docs/auto-clothing/06-MESURES-FABRICATION.md) distinguent la durée du lot du temps d’une reconstruction.

Pour ajouter de l’inertie à un modèle déjà habillé, appeler `secondary.apply(document, recipe)` avant `document.save(...)` et exporter la physique renvoyée par `secondary.physics(base, recipe)`. La recette appartient au dépôt du personnage. Elle indique un paramètre modèle (`template`), un pendule à un segment (`input`) et les `channels` à ajouter. Chaque canal précise `name`, `group`, `parameter`, `settings` (mobilité, délai, accélération, rayon, gain) et les `panels` par identifiant `mesh`. Choisir des `zones` comme pour `sway` ou un `pivot` avec longueur de transition `bend` en pixels et angle `degrees` pour un pendant.

Chaque pièce doit posséder sa propre grille référencée, sans cible de morphing, et un repère affine au repos. Les trois clés −1, 0 et +1 se combinent avec chaque pose existante. Contrôler au centre l’identité des positions et des opacités, puis les attaches et les triangles aux extrêmes sur le MOC exporté.

Le [tableau des temps et des jetons par tenue](../../docs/auto-clothing/06-MESURES-FABRICATION.md) donne les résultats sur Jade et la méthode de calcul. Il couvre la fabrication entière, y compris les essayages et le rig. Les durées renvoyées par chaque commande ne couvrent que son exécution.

Pour [animer un pan de tissu](../../skills/live2d-outfit/references/formats.md#animer-un-pan-de-tissu) sur un donneur au repos, `rig.sway` crée trois formes pilotées par un paramètre existant. `verify` compare le mouvement mesuré sur l’export au déplacement attendu et renvoie le maximum par pièce dans `swayPx`. Il contrôle aussi les attaches fixes et la géométrie aux deux extrêmes.

Le réglage [`rig.limbFit`](../../skills/live2d-outfit/references/formats.md#ajuster-un-membre-continu) permet d’ajuster un bras et sa main sur un maillage continu tout en maintenant la couture du haut. Le patron conserve les proportions validées pour les prochaines tenues. Les points du PSD restent dans leur repère source.

Utiliser la [fiche de diagnostic](../../skills/live2d-outfit/references/raccords.md) en préparant la coupe. La commande `impact AVANT/layers.json APRES/layers.json --only ID` limite une retouche à un état et indique les déplacements d’atlas. Omettre `--only` pour identifier les tenues à contrôler après une correction de la base. Pour une manche ajustée, [déclarer la marge extérieure et le resserrement éventuel](../../skills/live2d-outfit/references/formats.md#ajuster-un-bord-à-un-membre). Les sorties `edgePx` de `layers` et de `verify` indiquent les extrêmes observés.

Pour donner les mêmes bras ou jambes à la tenue initiale et aux suivantes, voir [le partage de la base](../../skills/live2d-outfit/references/formats.md#partager-la-base-avec-la-tenue-initiale). `pieces` distingue les éléments d’origine encore visibles et les nouveaux panneaux réutilisables.

[Skill de Codex](../../skills/live2d-outfit/SKILL.md) · [Formats du patron](../../skills/live2d-outfit/references/formats.md) · [Guide de fabrication et d’export](../../skills/live2d-outfit/references/atelier.md) · [Backlog](../../docs/auto-clothing/05-ATELIER-TENUES.md)

Pour une tenue, indique le modèle et décris la silhouette. Par exemple, « $live2d-outfit, crée pour Jade une robe de scène noire avec jupe évasée, liseré et ceinture grenat, manches bouffantes et broche argentée. Conserve ses deux coiffures. » Le skill interprète la demande, réunit les ambiguïtés utiles, produit ou adapte le dessin avec l’outil d’illustration autorisé et s’appuie sur les commandes locales pour les opérations répétitives.

## Installation sur Windows

Prévoir Python 3.11, Node 22 ou supérieur et Git LFS pour les ressources du projet de modèle. Depuis la racine du Lab, avec les chemins du poste local.

```powershell
$mod = Join-Path $repoModele 'jade-modeling'
$profil = Join-Path $mod 'assets\live2d\r21_professional_art\working_v005\tenues\patron.json'
$adaptateur = Join-Path $mod 'tools'
& .\tools\wardrobe\setup.ps1 -ProfilePath $profil -Adapter $adaptateur -Core $bibliothequeCore -LinkSkill
```

`$repoModele` est le dépôt de Jade et `$bibliothequeCore` la DLL Cubism Core de la version cible déjà installée. Les arguments de profil, d’adaptateur et de Core sont facultatifs pour les tests synthétiques. L’installation par défaut utilise `D:\Codex` pour Python, les temporaires et les caches. Les chemins spécifiques au poste figurent dans `tools\vtube-physics-lab\atelier.local.json` sous cette racine, en dehors du dépôt. Une jonction vers le skill versionné évite une copie concurrente. Pour une installation différente, définir `WARDROBE_HOME` et, si nécessaire, `WARDROBE_LAB` et `WARDROBE_PYTHON`. Avec `-UseInstalled`, seules la validation et la configuration locale sont effectuées. Si le skill ne figure pas encore dans la session, appeler son lanceur directement.

## Travailler localement

```powershell
$outil = 'skills/live2d-outfit/scripts/outfit.py'
python -B $outil inspect
python -B $outil brief
python -B $outil pieces gothic
python -B $outil plan
python -B $outil build $lot
python -B $outil --report $rapport verify $lot
python -B $outil render $image --state gothic --pose appui-gauche
python -B $outil vts $dossierVts --zip $archive
```

Ce parcours reproduit le patron déjà intégré à Jade et vérifie le modèle déjà exporté. Les variables de sortie désignent des emplacements neufs. Pour une nouvelle création, intercaler le dessin, `scan`, `compose`, l’essayage, l’export dans Cubism et la préparation `runtime` décrits dans le guide. Une option globale comme `--profile`, `--adapter`, `--core` ou `--report` précède la commande. Les commandes écrivent un résumé JSON monoligne et renvoient un code non nul à l’échec.

| Action | Résultat et limites |
|---|---|
| `inspect`, `catalogue`, `pieces ID` | Décrire la source et les donneurs observés, le catalogue, les panneaux réutilisables et les raccords. Un manifeste seul permet un inventaire limité. |
| `brief [fiche]`, `scan PNG` | Séparer questions artistiques et omissions locales. Relever les contours et zones ambiguës de la feuille, filtrables par boîte et couleur. |
| `compose`, `plan` | Étendre un patron dans un nouveau fichier, préserver les indices et hériter des coutures communes. Prévoir les panneaux visibles, les donneurs et la taille de l’atlas. |
| `revise PNG NOUVEAU_PATRON ID... --output NOM [--brief FICHE]` | Retoucher les pièces désignées sur une même feuille de dimensions identiques. Le patron d’origine reste disponible. La réponse donne les choix qui utilisent les panneaux concernés. [Exemple et contrôles](../../skills/live2d-outfit/references/formats.md#retouche-de-panneaux-existants). |
| `layers`, `check`, `render --layers` | Découper les ouvertures, préparer les réserves, écrire les PSD, ranger les matériaux dans un atlas et contrôler les correspondances alpha. L’essayage au repos est approximatif. |
| `build` | Créer dans un répertoire neuf les mêmes couches et un CMO3. Ajouter un sélecteur aux grilles, transmettre les déformations et écrire une preuve de reprise. Réutiliser uniquement un lot intact. |
| `retouch AVANT APRES DOSSIER_NEUF PANNEAUX --page N --tag VERSION --manifest MODELE` | [Reporter une retouche de couleur](../../skills/live2d-outfit/references/formats.md#corriger-une-couleur-sur-un-rig-livré) sur un atlas de même géométrie. Vérifier le nombre de pixels par pièce, la conservation de la couverture et le MOC3. |
| `material RECALAGE CALQUES PNG DOSSIER_NEUF --manifest MODELE` | [Recaler une variante sur une page](../../skills/live2d-outfit/references/formats.md#variante-de-texture-sur-le-même-rig), avec les mêmes UV et le même MOC3. Vérifier les raccords et le rétablissement de la page publique. |
| `verify --raw`, `runtime`, `verify` | Contrôler le MOC3 brut, puis assembler une livraison séparée conservant les actifs de la référence. Vérifier géométrie, UV, dessins, poses déclarées, transitions et fichiers liés. |
| `vts`, `check-vts` | Préparer à partir du modèle du projet un profil VTube Studio distinct, des expressions sans fondu et un ZIP reproductible. Relire le paquet et ses raccourcis. Avec le patron, contrôler aussi le paramètre et la valeur de chaque action de tenue et de coiffure. |

### Relire une installation VTube Studio

`check-vts` sans patron vérifie les fichiers référencés. Avec `--profile` ou `WARDROBE_PROFILE`, il vérifie pour chaque choix une action active, un seul paramètre, la valeur prévue, le mode `Overwrite` et les deux fondus nuls du fichier d’expression. `switchActions` donne le nombre d’actions actives associées. `maxHotkeyFadeMs` mesure séparément la durée maximale enregistrée dans leurs réglages. Le paquet de Jade donne 0 ms avant ouverture et le profil relu sur ce poste donne 10 ms pour les cinq commandes. Les cinq expressions sont inchangées. Ce résultat porte sur les fichiers. Le comportement à l’écran demande un essai interactif. Ne remplace pas les raccourcis ni le profil de l’utilisateur.

### Limites actuelles

Le rig utilise le sérialiseur du propriétaire et ses déformateurs. Le module de confiance `wardrobe_adapter.py` du dépôt cible expose les fonctions d’archive, de géométrie et de grilles. Le Lab ne redistribue ni SDK, ni dessin personnel, ni réglage d’installation. La réimportation requiert de conserver les chemins relatifs des PSD. Une version différente de l’éditeur, une grille incomplète, une source sans gabarit d’image simple ou une nouvelle physique sans donneur nécessitent une adaptation. Un atlas supplémentaire est disponible par construction, de 256 à 4 096 pixels de côté. Le rendu de contrôle lit la géométrie avec le Core puis utilise une rastérisation logicielle. Observer le lecteur final pour les matériaux et la lumière.

La première série a été éprouvée sur une seule source éditable et ses deux coiffures. Le choix discret est vérifié sur fichiers. Les gestes et la physique sont préservés par empreinte. La validation animée, les autres morphologies et l’usage sans adaptation sur tout humanoïde restent ouverts.

## Tests sans modèle privé

```powershell
npm test
npm ci --prefix tools/wardrobe --ignore-scripts --no-fund --no-audit
npm test --prefix tools/wardrobe
python -m pip install -r tools/wardrobe/requirements.txt
python tools/wardrobe/preflight.py
python -m unittest discover -s tools/wardrobe/test -p "test_*.py"
```

Utiliser le Python de l’environnement isolé ou un environnement de test neuf. Les témoins géométriques et les échantillons de tissu sont créés par les tests. Les sorties privées, exports de travail et dépendances installées restent hors du suivi Git.
