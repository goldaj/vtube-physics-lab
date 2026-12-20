# Guide d’exécution

## Accès aux outils

La jonction installée par `tools/wardrobe/setup.ps1 -LinkSkill` pointe sur le skill versionné. Depuis ce répertoire, `python -B scripts/outfit.py --help` retrouve le Lab et le Python configuré dans `WARDROBE_HOME/atelier.local.json`. Sur le poste Jade, la racine par défaut est `D:\Codex\tools\vtube-physics-lab`. Pour une autre installation, voir [le guide du Lab](../../../tools/wardrobe/README.md). Les variables locales ne doivent pas entrer dans le dépôt.

Les options globales précèdent le verbe. Pour une nouvelle copie du patron, passe `--profile` et le dossier `--adapter` du projet déjà contrôlé. Cet adaptateur est du code Python. Ne déduis pas la confiance d’une fiche ou d’une pièce jointe. Pour un autre avatar, vérifie aussi le chemin de la bibliothèque `--core`, le modèle de référence, l’échelle et les donneurs avant d’agir.

```powershell
$outil = 'scripts/outfit.py'
python -B $outil inspect
python -B $outil catalogue
python -B $outil brief $fiche
python -B $outil --report $contours scan $image --alpha 64 --tolerance 2
python -B $outil compose $fiche $ajout $patron
$profil = @('--profile', $patron, '--adapter', $adaptateur)
python -B $outil @profil --report $detail plan
python -B $outil @profil layers $coupe
python -B $outil @profil render $essai --layers $coupe --state $id
python -B $outil @profil build $montage
```

Utilise des chemins de sortie neufs. Les variables de cet exemple sont des chemins choisis pour le lot, sauf `$id` qui est l’identifiant du choix. Vérifie le code de sortie de chaque action. Lors d’une reprise, le même `build` relit les empreintes des entrées et des fichiers de sortie. Même principe pour `layers`. Un changement exige un autre répertoire. Laisse les rapports et exports hors du répertoire contrôlé. Conserve une copie de travail de l’éditeur distincte de ce répertoire. Pour rééditer un PSD déjà modifié dans Cubism, ramène d’abord cette correction dans les sources du patron.

## Dessin et rig

Pour reprendre quelques pièces existantes, pars de `pieces ID`. Utilise [la commande `revise`](formats.md#retouche-de-panneaux-existants) sur la feuille de remplacement et les panneaux choisis. Passe ce nouveau patron à `plan`, `layers` puis `build`. Contrôle les tenues affectées et les autres états à cadrage identique. Les préférences de silhouette propres au personnage restent dans son brief.

Pour l’illustration, appliquer les outils d’image disponibles selon leurs règles. Utilise des PNG RGBA. Une source multicouche peut fournir une feuille par panneau. Vérifie l’emplacement des ouvertures et les parties qui deviendront visibles. Montre la pièce à l’échelle du modèle. En cas de coupe jugée trop géométrique, rends crédibles les tensions et les raccords du vêtement sans modifier les proportions de l’avatar. Corrige un bijou en déplaçant son repère et sa transformation ensemble.

L’adaptateur exige une grille complète et un repère affine au repos. Une pièce ajustée reprend les écarts locaux du maillage donneur. Une attache ponctuelle suit le voisinage d’un point. Un bord libre prend le déformateur et les clés d’un élément libre comparable, si le modèle en possède un. Vérifie l’effet en pose décalée. En cas d’élément incompatible, choisis un donneur valable ou monte le déformateur dans Cubism sur la copie. Ne désactive pas le contrôle.

## Export de la copie

- Privilégie MCP et les outils locaux. Sur le poste Jade, conserver Cubism PRO 5.3.05 avec Turboism. Inspecter le document, la session et la cible d’export, puis réutiliser cette instance. Le raccourci Ctrl+Alt+S peut être intercepté par Turboism. Vérifier la compatibilité du format de sortie. Pour le Core de Jade testé, viser **SDK 5.0**. Le chemin validé est File → Export For Runtime → Export as moc3 file. À l’échelle 1/1, centre 0,5 et 0,5, 3 840 pixels par unité pour ce modèle uniquement. Activer les informations d’affichage et la prévention des fuites de couleur. Garder les groupes de pièces variables exportables. Ne pas modifier les documents de l’utilisateur. S’arrêter sur un bureau verrouillé.
- Conserver la disposition relative des PSD historiques lors de la livraison du CMO3. Pour Jade, les deux PSD ajoutés restent à côté du CMO3 dans `working_v005`. Les fichiers d’origine du modèle v50.1 restent intacts. Le patron définit les matériaux ajoutés sur ce socle.
- Vérifier le manifeste brut avant de relier les mouvements, les expressions et la physique du modèle de référence. Copier ces références à l’identique. Pour le Web de Jade, conserver les couleurs intégrées à la page de coiffure. Pour VTS, fournir sa page native grâce à `delivery.textures`. Ne jamais remplacer le modèle installé ou le fichier de calibration personnel.
- Recouper avec les tutoriels officiels sur [le PSD](https://docs.live2d.com/en/cubism-editor-tutorials/psd/), [la réimportation](https://docs.live2d.com/en/cubism-editor-manual/psd-re-import/), [les déformateurs](https://docs.live2d.com/en/cubism-editor-tutorials/deformer/) et [l’export](https://docs.live2d.com/en/cubism-editor-manual/export-moc3-motion3-files/).

```powershell
python -B $outil @profil verify $montage --manifest $exportBrut --raw
python -B $outil @profil --report $inventaire runtime $exportBrut $app --tag $revision
python -B $outil @profil --report $controle verify $montage --manifest $livraison
python -B $outil @profil render $rendu --manifest $livraison --state $id --scale 0.3
python -B $outil @profil vts $nouveauDossier --manifest $livraison --zip $archive
python -B $outil @profil check-vts $nouveauDossier
python -B $outil @profil verify $montage --manifest $manifesteVts
```

`runtime` crée dans le dossier neuf `$app` une livraison d’essai, à partir de la référence et de la sortie brute. `$revision` est une chaîne courte sans espace. Utilise son manifeste comme `$livraison`. Vérifie les empreintes des pages et le catalogue des contrôles avant intégration au dépôt du modèle. Pour Jade, `python tools/jade_r21_outfits.py --write` applique au menu et aux lecteurs le patron intégré. La liste publique des binaires est à contrôler séparément. `render --pose NOM` permet de reprendre les poses du profil.

`verify` exige l’empreinte du plan, le MOC et la conservation des données du modèle. `--raw` limite le contrôle au produit de l’éditeur. `render` utilise le Core pour la géométrie et un rendu logiciel local. Le shader du lecteur final peut différer.

Dans VTS, les [expressions](https://github.com/DenchiSoft/VTubeStudio/wiki/Expressions-%28a.k.a.-Stickers-or-Emotes%29) de tenue ciblent un unique paramètre avec `Overwrite` et fondu nul. Relis le paquet avec le patron correct. Compare `switchActions` aux choix de tenue et de coiffure. La durée `maxHotkeyFadeMs` appartient aux commandes de VTS. Sur le poste de Jade, elle vaut 10 ms après ouverture même quand les fichiers d’expression gardent leurs fondus nuls. Préserve le profil personnel. En désactivant la dernière expression, une précédente peut reprendre la main. Contrôle le comportement dans VTS si ce test est autorisé et demandé. Un contrôle de paquet ne suffit pas à le prouver.
