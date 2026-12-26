# Gestes du corps · atelier et lecteurs

[Parcours de reprise](../../../skills/live2d-gesture/SKILL.md) · [Programme et suivi](../../../docs/GESTUELLE.md) · [Commande](../gesture_lab.py)

Un geste décrit une action en coordonnées du personnage. Un profil décrit son corps et les pièces de son dressing. Le lecteur reçoit le geste et la pose courante de Cubism. Le consommateur choisit le visage, les vêtements et les commandes autorisées.

## Essayer en deux minutes

Depuis la racine du Lab, avec Python 3.11+. Utiliser un dossier de travail hors du dépôt.

```sh
python tools/wardrobe/gesture_lab.py demo -o "$WORK/demo"
python -m unittest discover -s tools/wardrobe/test -p "test_gesture.py"
node --test tools/wardrobe/test/gesture.test.mjs
```

Ouvrir `demo/studio.html` localement. Les deux gestes, le profil, la référence neutre et le paquet compilé sont fournis sur des bandes géométriques. Pour lancer aussi la comparaison des lecteurs, ajouter `--json-jar "$ORG_JSON"` à `demo`. Elle requiert Node, un JDK et un JAR local de `org.json`.

## Préparer un personnage

1. Étudier une démonstration adaptée avant de retoucher le modèle. La [hiérarchie des déformateurs](https://docs.live2d.com/en/cubism-editor-manual/system-of-parent-child-relation/) sert à placer les pivots de la chaîne. Le [tutoriel sur les déformateurs](https://docs.live2d.com/en/cubism-editor-tutorials/deformer/) aide à distinguer la rotation du segment et l’ajustement du volume. Vérifier [l’ordre de dessin](https://docs.live2d.com/en/cubism-editor-manual/draworder/) au passage des bras devant le tronc.
2. Partir du profil de démonstration. Utiliser un CMO3 et son MOC3 de même version. Conserver localement les dessins, les textures, le fournisseur de rendu et les caches. Le relevé du MOC3 requiert Playwright, Chromium et le Core Web autorisé. Le lecteur du CMO3 utilise `cubism_document` de l’atelier existant.
3. Vérifier les écarts. `inspect` relève identifiants, ascendance, paramètres, visibilité, côté à l’écran, limites, texture, ordre et nombre de sommets. Une divergence source/export doit être résolue avant de produire le paquet. Le cache est indexé sur le contenu. Régénérer le relevé après réexport.

```sh
tool=tools/wardrobe/gesture_lab.py
python "$tool" inspect --profile "$PROFILE" --source "$CMO" --moc "$MOC" --core "$CORE" \
  --chromium "$CHROME" --cache "$WORK/cache" --save-sample "$WORK/rest.json" -o "$WORK/rig.json"
python "$tool" studio --profile "$PROFILE" --source "$CMO" --sample "$WORK/rest.json" \
  -o "$WORK/studio.html" "$A" "$B"
python "$tool" compose --profile "$PROFILE" --source "$CMO" --sample "$WORK/rest.json" \
  --mirror --speed 1.1 --fps 40 -o "$WORK/mirror.json" "$A"
python "$tool" build --profile "$PROFILE" --source "$CMO" --sample "$WORK/rest.json" \
  -o "$WORK/bundle.json" "$A" "$B"
python "$tool" compare --profile "$PROFILE" --source "$CMO" --sample "$WORK/rest.json" \
  --bundle "$WORK/bundle.json" --json-jar "$ORG_JSON" --work "$WORK"
```

Ici `A` et `B` désignent deux fichiers de geste. `--sample` remplace le prélèvement `--moc … --core …`. Répéter `build` avec `--check` pour détecter un paquet périmé. Le démonstrateur sans CMO utilise directement `production.produce`. Un consommateur qui embarque les lecteurs utilise `production.deliver` pour vérifier simultanément les copies JS et Java.

### Profil et transferts

- Le canevas est en pixels avec Y descendant. `unit` définit l’unité du personnage. `root` et `yoke` fixent les attaches du tronc. `R` est la droite de l’acteur, à gauche de l’image de face. `out` indique le signe horizontal extérieur.
- Renseigner les centres épaule, coude, poignet dans `arms` et la chaîne genou, cheville, point d’appui dans `legs`. Calibrer `envelope` pour les épaules, les ourlets et la couverture aux chevilles. Les groupes du profil décrivent comment projeter les autres pièces. Les panneaux qui couvrent les deux bras demandent une séparation des ailes de manche.
- Les rôles `skin` et `sleeve` partagent le coude. `cap` suit l’épaule, `cuff` le bas de manche. Le compilateur découpe les triangles au repos et stocke des poids barycentriques vers les sommets donneurs. Les coordonnées UV et la pose animée suivent ces mêmes poids. Régler rayon de recouvrement, décalage d’un coude épais et zone sous le poignet selon la pièce.
- Réserver des indices de dessin masqués sur toutes leurs clés, jamais utilisés comme masques. Un même indice ne peut recevoir deux morceaux. Décrire le rectangle, le pivot de poignet et l’échelle de chaque vue de main dans l’atlas. Le lecteur choisit une seule vue à la fois. Après une modification de topologie, réinspecter et recalibrer les pièces concernées.
- Le lecteur suppose deux chaînes bras et jambes, une pose de départ debout et des réserves adaptées. Une autre morphologie exige une calibration et une recette. Les contrôles de régression de ce lot couvrent la démonstration et le consommateur r21.

### Monter une main dans une manche

1. Observer le geste en dessin, puis vérifier sa silhouette des deux côtés. Pour une présentation paume en haut, repérer le poignet, le pouce, la base des doigts et leur extrémité. Dans une vue de profil, le pouce se détache au-dessus de la paume et pointe vers l’extérieur du buste. Pour un salut face caméra, la lecture est différente. Définir les côtés sur le personnage avant le miroir. [Dessin de la main](https://tips.clip-studio.com/en-us/articles/8196) · [Rotation et déformation dans Cubism](https://docs.live2d.com/en/cubism-editor-tutorials/deformer/) · [Articulations et maillages](https://docs.live2d.com/en/cubism-editor-manual/skinning/).
2. Sur chaque dessin de l’atlas, mesurer `pivot` en pixels depuis le haut gauche, `rootWidth` sur la largeur peinte au poignet et `axis` en degrés depuis la verticale montante, positif vers la droite. Calibrer `scale` sur l’avant-bras et la main au repos. `edge` règle le déport latéral, la longueur et la largeur pendant le retournement. Si une main utilise `rootWidth`, le renseigner pour toutes. Un ancien profil sans cette clé conserve ses quadrilatères.
3. `build` prépare 18 lignes transversales par main. Le lecteur garde la racine dans l’axe de l’avant-bras et augmente la flexion vers les doigts sur cinq colonnes. Un seul dessin est visible à la fois. À l’import Web, passer l’image à `ArticulatedMotion.skinAtlas(data, image)` avant le premier envoi à la carte graphique. Sur Android appliquer le même dégradé d’alpha `blend` en mode `DST_IN` limité à `rect` sur le bitmap mutable. La partie qui s’efface doit rester à l’intérieur de la peau du poignet.
4. Si l’ouverture est peinte dans la manche, tracer `opening.rim` sur le bord intérieur visible, de gauche à droite dans le canevas au repos. `opening.slot` réserve la face arrière. L’ordre croissant place son `rank` derrière la peau, la main au rang 20 puis le devant de la manche. Une pièce de revers déjà séparée garde le rôle `cuff`. Une manche qui emporte un bout de poche reçoit un `innerEdge` du haut vers le bas, pour enlever uniquement la partie côté torse. Les deux découpes conservent les UV du donneur animé. `seatAtRest` les active aussi au repos.
5. Pour une manche courte peinte sur le tronc, tracer les deux `seam` aux mêmes hauteurs. `lap` couvre le raccord et décroît vers l’aisselle. `roll` donne les hauteurs de transition et `bias` son décalage selon la distance horizontale à l’épaule. `crown` contient trois hauteurs, la largeur d’influence et la remontée du sommet pendant la rotation. `tuck` retire les deux ailes sous des manches longues quand les deux bras sont couverts. `underCap` sur la peau limite ce qui reste sous une manche courte. Vérifier la jonction au coude en raccourci et en flexion complète.
6. Rejouer au repos, à mi-retournement, à l’accent, au maintien et au retour. Vérifier le cadrage serré et le plan large. `MotionValidator.instrument(...).landmark(slot,x,y)` projette le point dessiné de l’atlas à travers les triangles rendus. Utiliser des assertions anatomiques propres au personnage dans le consommateur. `sample` vérifie aussi l’aire orientée des paumes, le nombre de mains et la place des deux bords de manche. Comparer les deux lecteurs avec `compare` et regarder les plans complets en mouvement.

## Composer et rejouer

Dans Pose Studio, choisir un geste, arrêter le temps sur l’accent puis retoucher une courbe et exporter son JSON. Réimporter ou recompiler le fichier. Le schéma représente les articulations et les contacts. Le contrôle artistique se fait dans le lecteur avec les dessins réels.

- `id` stable, `duration` en ms de 320 à 15 000, `accent` strictement intérieur, `hold` facultatif entre l’accent et la fin. Les clés `[ms, valeur]` sont strictement croissantes. Les extrémités au repos sont implicites. Interpolation adoucie, compilation à 40 Hz par défaut, vitesse 0,4 à 2,5 et échantillonnage 10 à 120 Hz.
- Tronc et bassin · `sway rise lean hips bend twist`. Par côté · `lift arm fore curl wrist turn knee step tip travel`. Angles en degrés, déplacements en pourcentage de l’unité. `curl` raccourcit la projection de l’avant-bras et `turn` pilote la présentation de la main. Consulter les limites dans [motion.py](motion.py).
- Pour un contact, donner `side`, `target` au repos, `branch` de flexion, `start`, `stop` et `ramp`. Renseigner le `mesh` pour suivre la cible pendant l’animation. Le solveur à deux segments signale une cible hors portée à la compilation. Les intervalles d’un même poignet doivent être disjoints, rampes incluses. Le miroir échange les côtés, l’ancrage, la branche et les signes latéraux.
- Web · installer `ArticulatedMotion.attach(core, data, atlas)` après les règles du dressing. Appeler `player.start(value, side, now, options)` puis `step(now, speaking, tight)` avant le rendu, avec le même temps monotone en ms. `side` accepte `left`, `right` ou `auto`. `phrase` autorise l’attente de la voix au seul point de maintien. `keep` prolonge une tenue compatible. Relayer les notifications, projeter les prises tactiles, restituer les méthodes via `destroy()` au déchargement.
- Android · écrire l’adaptateur `MotionRig.Input` du renderer et utiliser [MotionPlayer](java/MotionPlayer.java) et [MotionRig](java/MotionRig.java). L’index de l’atlas vient du consommateur. Conserver les couleurs, la visibilité, les masques et l’ordre du dressing. Ajouter l’inertie une seule fois à la simulation existante.

## Articuler le bras et comparer deux passages

Commencer avec les bandes synthétiques. Le mode historique de `demo` reste disponible sans option. Dans le nouvel exemple, ouvrir `studio.html`, choisir `R.fore` et comparer **Passage fluide** à **Arrêt à chaque clé** vers 340 ms. Utiliser le ralenti, le miroir et le plan serré. **Annuler** restaure le type de courbe et **Exporter** l’écrit avec le geste.

```sh
python tools/wardrobe/gesture_lab.py demo --articulated -o "$WORK/bras"
python tools/wardrobe/gesture_lab.py trace --bundle "$WORK/bras/bundle.json" --clip lift --step 20 -o "$WORK/bras.trace.json"
```

1. **Construire le mouvement.** Faire partir le transfert d’appui et la clavicule, puis le bras, l’avant-bras et la main. Décaler aussi la descente. Placer les clés en suivant le trajet du poignet, à mi-chemin et au point de retour. Utiliser `interpolation: "flow"` pour des tangentes cubiques monotones aux clés de passage. La pente est nulle au repos, sur palier et lors d’un changement de direction. L’absence de clé de mode ou `"ease"` conserve les arrêts au format historique.
2. **Projeter le volume.** Renseigner `articulate: true` sur chaque bras du profil. Les positions des articulations proviennent de la pose courante. Régler `fore` et `curl` ensemble. `curl` réduit la longueur projetée de l’avant-bras selon le facteur `1 − curl`, de 1 à 0,34. Au passage vers la caméra, raccourcir aussi la projection de la paume et alléger la rotation du poignet. Éviter les doigts en double, le saut d’orientation de la paume et le coude en pointe. Conserver un seul dessin de main visible à tout instant.
3. **Habiller la même chaîne.** Régler `drape` entre 0 et 1, uniquement sur les calques `cap` et `sleeve` d’un bras articulé. Partir de 0 pour les parties rigides, augmenter pour les tissus amples. Le bord d’épaule s’enroule, le pli intérieur se comprime et la face opposée garde du volume. La vitesse de chaque avant-bras entraîne sa manche avec une décroissance de 92 ms, remise à zéro après un saut de plus de 160 ms. Le revers reste fixé au poignet. Déformer le maillage source avant de réinterpoler les sommets des panneaux découpés. Une inversion sur une pièce étroite impose de revoir le montage.
4. **Comparer.** Pour chaque version déjà compilée, générer une trace au même pas avec le même nom de geste. `--mirror` réfléchit l’action en gardant les noms anatomiques. Le format `motion-2d/v1` donne les six centres en pixels sur le canevas de référence, image finale incluse. Sortie neuve obligatoire, 10 000 images maximum. Le fichier ne contient ni texture ni copie de modèle. Il reste propre au consommateur. Cette mesure précède les corrections de contact du lecteur, la caméra et le mouvement des vêtements. Pour vérifier leur effet, utiliser ensuite la recette sur le rendu réel.
5. **Comparer hors ligne avec un lecteur compatible** si disponible. La commande suivante produit deux trajectoires synchronisées. La géométrie seule ne valide ni le style, ni le port du tissu.

```sh
node "$TOOLKIT/skills/animation-quality-testing/scripts/inspect.mjs" "$WORK/apres.json" --compare "$WORK/avant.json" --chain R.shoulder,R.elbow,R.wrist --view "$WORK/paire.html"
```

Repères étudiés pour ce montage. [Décalage entre segments chez AWN](https://www.awn.com/tooninstitute/lessonplan/overlapping.htm), [hiérarchie des déformateurs Live2D](https://docs.live2d.com/en/cubism-editor-tutorials/deformer/) et [dessin des plis chez Clip Studio](https://www.clipstudio.net/how-to-draw/archives/157926). Les coefficients de pli et les seuils de test sont propres à ce lecteur.

## Vérifier et livrer

`diagnose` échantillonne la chaîne toutes les 16 ms. Il refuse un repos discontinu, une dérive de longueur ou d’appui supérieure à 0,001 unité et un avant-bras projeté sous 30 % de sa longueur. `compare` utilise la pose réelle et les mêmes scénarios pour confronter les deux lecteurs. Il ne valide ni le GPU ni le dessin.

```sh
python tools/wardrobe/gesture_lab.py check "$WORK/frames.json" -o "$WORK/issues.json"
python tools/wardrobe/gesture_lab.py sheet "$WORK/sheet.json" -o "$WORK/gallery.html"
```

- `check` attend une liste de mesures. Chaque entrée contient une clé de rejeu `key` et au moins un contrôle. Les `anchors` portent `name`, deux points `left` et `right`, et éventuellement `tolerance` (2 px par défaut). `order` est le rang de chaque maillage, `overlaps` les couples arrière/avant. Pour chaque objet de `meshes` donner `name`, `rest`, `posed` et `triangles`. Le contrôle signale inversions, aplatissements et étirements supérieurs à 2,2. Une anomalie écrit le rapport et termine en erreur.
- Utiliser [sweep.js](sweep.js) dans le lecteur du consommateur pour parcourir les états effectivement portés. Regrouper après résolution des couches, sur les mêmes donneurs, attaches et rangs relatifs. Inclure les extrêmes, le passage par le centre, les poses de contact, les changements de tenue, la prise et la coupure de parole.
- `sheet` produit un HTML autonome. Exemple minimal de manifeste placé à côté d’une capture réelle.

```json
[{"image":"pose.png","title":"Salut","note":"Manche longue","replay":{"id":"wave","ms":850,"side":"left"},"issues":[]}]
```

Pour une anomalie, conserver aussi le cadrage, l’expression, la composition de la tenue, le temps et la version du profil. Les images doivent être des PNG sous le dossier du manifeste. Les preuves locales ne rejoignent pas le dépôt de l’outillage.
