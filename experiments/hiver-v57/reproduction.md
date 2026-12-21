# Reproduire le pilote Hiver v57

[Sommaire](README.md) · [Méthode](methode.md) · [Résultats](resultats.md)

## Choisir le point de départ

| Besoin | Commande | Produit |
|---|---|---|
| Comparer les résultats livrés | Double-clic sur `Comparer.html` dans le rapport local | Deux vues synchrones du même MP4. Conserver les deux vidéos à côté de la page. |
| Ouvrir les trois modèles et la source | `pilote.py JADE SORTIE` | `lecture/` avec trois manifestes, `edition/` avec le CMO et ses cinq PSD. Python standard et fichiers LFS récupérés suffisent. |
| Refaire seulement les découpes et le rig | Ajouter `--mode sources` | En plus, `atelier/` avec les calques, l’aperçu d’essayage et le projet régénéré. Comparaison exacte du PSD et du CMO3. |
| Mesurer, tourner et vérifier à nouveau | `--mode complet` avec les chemins ci-dessous | Le même atelier, les trois modèles, les films, le lecteur et le bilan local. Le lanceur réutilise le MOC3 déjà exporté. Il ne pilote pas le bureau. |

Le [lanceur](pilote.py) crée une sortie neuve hors des deux dépôts, vérifie les empreintes des fichiers nécessaires et s’arrête dès qu’un calcul échoue. Il ne publie rien. Pour éviter des résultats incomplets, conserver les assertions Python actives.

## Références et environnement

- Lab sur `develop`, répertoire `experiments/hiver-v57`. Consigner `git rev-parse HEAD` avec toute nouvelle exécution. Le [code de l’atelier](../../tools/wardrobe/README.md) est une dépendance.
- Jade à la révision [7d7be59](https://github.com/goldaj/jade-vtuber/commit/7d7be59c5eae244d27a9d202cb8e3df220d507b5), désormais incluse dans `develop`. La branche initiale `codex/jade-hiver-dynamique` a été retirée. Pour reproduire le pilote, ouvrir un répertoire de travail détaché à ce commit avec `git worktree add --detach <dossier-neuf> 7d7be59` depuis Jade. Les modes de fabrication ont besoin de la feuille d’hiver et des ressources du patron existant, en plus de la source de recherche. Récupérer les contenus Git LFS dans le dossier dédié.
- Environnement de mesure Windows, Python 3.11.1, NumPy 2.4.6, Pillow 12.3.0, Node 24.22.3, pngjs 7.0.0 et ag-psd 30.2.0. Les fichiers du Lab figent les versions pour les [dépendances Python](../../tools/wardrobe/requirements.txt) et [Node](../../tools/wardrobe/package-lock.json).
- Pour le rendu, Playwright Python 1.66.1, Chromium 161.0.8219.4 en arrière-plan, PIXI 6.5.10 et Core Web 6.0.1. Le répertoire SDK doit contenir les exemplaires autorisés de `pixi.min.js`, `pixi-unsafe-eval.min.js`, `live2dcubismcore.min.js` et `cubism4.min.js` utilisés par Jade. La DLL Core native déjà installée sert à relire les sommets. Les empreintes de ces dépendances sont dans `resultats.json`. Ne pas copier ces bibliothèques dans le dépôt.
- Export manuel de la source avec Cubism Editor PRO 5.3.05. Vidéo FFmpeg 2025-02-20, révision `bc1a3bfd2c`, encodeur libx264. Vérification du MP4 dans Edge 159.0.4402.72 en mode sans fenêtre. Le navigateur de rendu et celui qui vérifie le décodage H.264 peuvent être différents. Les titres utilisent Georgia et Segoe UI. L’absence de ces polices modifie le dessin des légendes.

### Assemblage léger

Exemple PowerShell depuis la racine du Lab. Définir `JADE_ETUDE` avec le chemin du dossier de travail Jade indiqué plus haut. Choisir le Python local adapté à l’étape. Les exemples utilisent les racines habituelles du poste.

```powershell
$lab = (Get-Location).Path
$exp = Join-Path $lab 'experiments/hiver-v57'
$jade = (Get-Item -LiteralPath $env:JADE_ETUDE).FullName
$py = 'D:\Codex\tools\vtube-physics-lab\wardrobe-py311\Scripts\python.exe'
$run = Join-Path 'D:\Codex\tmp' ('gilet-' + [guid]::NewGuid().ToString('N'))
$env:TEMP = 'D:\Codex\tmp'
$env:TMP = $env:TEMP
$env:PYTHONDONTWRITEBYTECODE = '1'
git -C $jade rev-parse HEAD
git -C $jade lfs pull --include="jade-modeling/recherche/hiver-v57/**,jade-modeling/assets/live2d/r21_professional_art/**"
& $py "$exp/pilote.py" $jade $run
```

Le manifeste public du témoin reste en place dans Jade. Ouvrir `lecture/A1.model3.json`, `lecture/A2.model3.json` ou `lecture/B.model3.json` dans un lecteur compatible et mettre `ParamJadeOutfit` à 3. Par défaut, la robe verte est visible. Pour éditer, ouvrir le CMO3 de `edition/` auprès des cinq PSD. Les correspondances de la cinquième texture sont propres à ce rig. Une texture externe d’un autre atlas doit rester hors de cet ensemble.

### Refaire la source et exécuter les contrôles synthétiques

Si les dépendances existent déjà, les conserver. Sinon installer dans un environnement local dédié, en utilisant le [guide de l’atelier](../../tools/wardrobe/README.md). Pour une installation minimale, les commandes suivantes supposent un environnement Python de recherche isolé.

```powershell
$env:PIP_CACHE_DIR = 'D:\Codex\caches\pip'
$env:npm_config_cache = 'D:\Codex\caches\npm'
& $py -m pip install -r "$lab/tools/wardrobe/requirements.txt"
npm.cmd ci --prefix "$lab/tools/wardrobe" --ignore-scripts --no-fund --no-audit
& $py "$exp/test_etude.py" -v
$run = Join-Path 'D:\Codex\tmp' ('gilet-' + [guid]::NewGuid().ToString('N'))
& $py "$exp/pilote.py" $jade $run --mode sources
```

Les sept contrôles unitaires sont synthétiques. Ils couvrent l’attache et la symétrie du lien, la projection à excursion constante, la consigne nulle, les destinations exclusives, l’horloge et les courbes, les bornes du film et les pointeurs LFS. Ils ne valident pas la qualité d’une image.

La reconstruction emploie les outils `jade-modeling/tools` de la branche et `tools/wardrobe` du Lab. Le lanceur configure les chemins pour ses processus enfants. L’essai initial depuis un répertoire neuf a reproduit la source de 73 771 242 octets et le PSD de 5 865 966 octets, empreintes incluses. La matrice des calques, les coupes, le réglage choisi et les résultats des autres raideurs se trouvent dans `atelier/layers/layers.json`, `atelier/separation.json` et `atelier/montage.json`.

### Refaire les mesures et les deux vidéos

Ajouter Playwright à l’environnement d’analyse s’il est absent. Le chemin de son installation locale peut aussi être préfixé à `PYTHONPATH`. Fournir l’exécutable de Chromium correspondant, celui d’un lecteur compatible H.264 et les bibliothèques installées. Rendre `ffmpeg` et `ffprobe` accessibles dans le PATH. Les variables de l’exemple désignent des chemins locaux, sans clé ni service externe.

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = 'D:\Codex\caches\playwright'
# Uniquement dans un environnement qui en a besoin.
& $py -m pip install 'playwright==1.66.1'
& $py -m playwright install chromium
$env:HIVER_D3D = '1'
$run = Join-Path 'D:\Codex\tmp' ('gilet-' + [guid]::NewGuid().ToString('N'))
$opts = @('--mode','complet','--sdk',$env:JADE_WEB_SDK,
          '--core',$env:JADE_CUBISM_CORE,'--chromium',$env:JADE_CHROMIUM,
          '--lecteur',$env:JADE_LECTEUR_H264)
if ($env:JADE_INTERVALLES) { $opts += @('--intervalles',$env:JADE_INTERVALLES) }
& $py "$exp/pilote.py" $jade $run @opts
```

`HIVER_D3D=1` demande le rendu D3D11 dans le studio de mesure sous Windows. Si cette variable est absente, le studio demande SwiftShader. La page de recette utilisée pour relever les commandes passe par le mode logiciel. Le test démarre un serveur sur `127.0.0.1` avec un port libre et le ferme avec le navigateur. Les barres d’adresse, les comptes et les onglets habituels restent hors de l’essai. L’expérience mesure la boucle locale avec `requestAnimationFrame` si `--intervalles` est omis. Pour une répétition stricte du mouvement irrégulier, réutiliser `donnees/intervalles.json` du rapport initial.

### Comparer deux exécutions

Pour une comparaison stricte, fournir le même fichier d’intervalles locaux. [repetition.py](repetition.py) contrôle neuf documents de mesure et les données de tous les NPZ. Le script compare le type de chaque tableau et ses valeurs, indépendamment des en-têtes ZIP. Les chronométrages et l’encodage sont traités à part. Il aligne les flux décodés dans FFmpeg, vérifie le nombre de trames et relève les statistiques SSIM et PSNR par image. Les fichiers d’origine sont préservés.

```powershell
& $py "$exp/repetition.py" $rapportInitial "$run/rapport" "$run/repetition.json"
```

Utiliser `$rapportInitial` pour le dossier qui contient les deux MP4 d’origine et son sous-dossier `donnees`. Le rapport de répétition porte sur un même poste et le même export d’éditeur. Pour une nouvelle charge machine, comparer les distributions de temps séparément.

### Que faire si la source est modifiée ?

Ce parcours est distinct de la reproduction stricte. Travailler dans un autre dossier en préservant les originaux et leurs empreintes. Étudier le [tutoriel de physique Live2D](https://docs.live2d.com/en/cubism-editor-manual/physical-operation-setting/) avant toute modification. Vérifier la révision du patron, le sens de chaque masque et les pivots avant de recalibrer. Si l’illustration change, les points de la recette v57 ne sont plus présumés valides.

1. Appeler [decoupe.mjs](decoupe.mjs) avec `JADE PROFIL ATELIER_NEUF`, [essayage.py](essayage.py) avec `ATELIER PROFIL` puis [montage.py](montage.py) avec `JADE PROFIL ATELIER ATELIER/rig`. Le CMO intermédiaire commun est lié au hash de la spécification locale. Repartir d’un répertoire neuf après un changement.
2. Ouvrir une copie de `rig/Jade_Hiver_Etude.cmo3` dans la session Cubism existante. Contrôler l’état 3, la neutralité des trois nouveaux canaux et leurs positions extrêmes. Exporter à part par **File → Export for Runtime → Export as moc3**, compatibilité SDK 5.0, échelle 1/1, centre 0,5 sur chaque axe, 3 840 pixels par unité, feuilles 4 096 et sortie CDI. Conserver le débordement des couleurs aux contours. Ne pas remplacer le témoin. Seule la page d’habillement 04 de cet export rejoint le paquet de recherche avec le MOC3 et le CDI. Les pages 00 à 03 mobiles restent inchangées.
3. Ne pas confondre la fiche de l’éditeur et le paquet mobile. [assembler.py](assembler.py) conserve les 21 mouvements et les trois expressions, vérifie les composants et fabrique les trois manifestes. Le CMO commun définit les formes, le choix temporel est dans les fichiers physiques. Pour **initialiser un autre profil de recherche neuf**, exécuter [reglage.py](reglage.py) avec `JADE PROFIL SDK CHROMIUM SORTIE_JSON`, puis `assembler.py JADE PROFIL LECTURE_NEUVE --calibration SORTIE_JSON`. La commande refuse de réécrire un réglage existant différent. Établir un nouveau manifeste d’empreintes des entrées au format de la branche Jade avant une reproduction de ce nouveau lot.
4. Capturer CAL, TEST et IDLE, vérifier le noyau natif et la couverture, puis recharger chaque manifeste. Examiner les changements d’appui et les raccords du vêtement avant tout rendu long. [film.py](film.py) accepte `JADE SDK CHROMIUM LECTURE DONNEES SORTIE` et `--proof` pour un dossier de vues fixes ou `--board` pour la vidéo quadrillée. `--bench` ne crée qu’un extrait de diagnostic.
5. Garder la décision humaine séparée des contrôles. Un export sans erreur ne constitue pas un choix du propriétaire ni une validation en séance VTS.

### Dépannage

| Symptôme | Action utile |
|---|---|
| Empreinte du témoin divergente, référence absente | Vérifier le commit tel qu’indiqué plus haut et les contenus LFS. Le modèle public doit rester celui qui a servi au témoin. |
| Le CMO s’ouvre sur une autre robe | Choisir le paramètre de tenue à 3. Ne pas changer sa valeur initiale pour une mesure. |
| La maille révèle une ligne verte, un jour ou un recul de manche | Vérifier séparément la taille reconstituée, le bas des côtes, les revers et la poche dans le patron. Réexaminer la sortie de `couverture.py` et les images aux extrêmes. |
| La première vue se fige au chargement de la seconde | Contrôler `checkRig` dans [rejeu.js](rejeu.js). Le banc initialise 96 Mio avant de charger les deux MOC3 via [la fonction publique d’initialisation mémoire](https://github.com/Live2D/CubismWebFramework/blob/develop/src/live2dcubismframework.ts#L155). Ne pas garder un film issu d’une vérification échouée. |
| L’ordre de dessin est absent | Vérifier la version de Core. Le banc reprend le repli de `avatar.js` vers `getRenderOrders` avec vérification du nombre d’objets. |
| Le montage est décodable mais `Comparer.html` reste vide | Ouvrir le fichier depuis le disque dans un navigateur disposant du H.264. Garder les deux noms de MP4 d’origine et vérifier les dimensions du second, 2 560 × 1 440. |
| Exécution interrompue | Conserver les journaux d’erreur localement. Écarter le fichier partiel du rapport. Les sorties de film refusent de remplacer un chemin déjà occupé. |

## Dictionnaire des fichiers locaux

- `lecture.json` conserve les versions, les erreurs communes et les pics des commandes. Pour chaque série de `n` instants, le NPZ contient `t`, `inputs`, `source`, `ids`, `common[n,53]` et `signals[n,3,3]`. Les deux derniers axes de `signals` correspondent aux cas A1, A2, B puis à maille, pointe gauche, pointe droite.
- `geometry/*-points.npz` contient `world[5,n,7,2]` pour A0, gain seul, A1, A2, B et `parent[2,n,7,2]` pour le rig initial et le rig candidat. Les sept repères sont l’ourlet gauche, l’ourlet droit, les deux pointes, le nœud, la flanelle et la manche gauche. Dernier axe en x, y sur le canevas. `geometrie.json` donne les indices et les positions neutres.
- `couverture.json` décrit les neuf zones d’essai, `recette.json` la relecture des paquets, `cadence.json` les sous-pas et `cout.json` les coûts agrégés. Les traces suffixées `2x`, `-isolated` ou `-fps` servent aux tests supplémentaires. `cout-brut.json` permet d’analyser la dispersion des temps.
- `Comparatif-Jade-Hiver.json` et `Plans-synchronises.json` donnent les plans, les comptes, les durées de calcul, les lots d’encodage et les empreintes des vidéos. Le lecteur prend ses quatre vues dans une grille de deux par deux, dans l’ordre A0, A1, A2, B de gauche à droite puis de haut en bas.
- [courbes.py](courbes.py) dessine localement `Mouvement.svg` à partir des sommets de `geometry/test60-points.npz`. Le trait vertical indique 4,10 s du geste d’appui, la même pose qu’à 20,70 et 29,20 s du film. Pour refaire la figure sans rendu, utiliser `python courbes.py DONNEES SORTIE.svg`.
- [bilan.py](bilan.py) produit les seuls agrégats destinés au Lab. `tracks.*.conditions.*.maxDist` et `dx95` se lisent dans l’ordre abrégé `metrics`. Les paramètres et les distances ne partagent pas d’unité. Les empreintes de vidéos identifient les fichiers livrés. Une autre carte graphique, une autre police ou un autre encodeur peuvent modifier ces empreintes à trajectoires identiques.
