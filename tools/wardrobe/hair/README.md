# Atelier des mèches

Le [CLI](../hair_lab.py) transforme un profil de coiffure en géométrie animée et produit deux lecteurs autonomes. Le moteur hôte conserve l’animation du crâne, les expressions, les oreilles, la visibilité, les pages de texture et l’ordre de dessin. Les attaches sont recalculées sur la pose courante du modèle. La simulation ajoute la flexion des longueurs.

## Essayer en local

Depuis la racine du Lab, prendre Python 3.11 et Node 22 ou plus récent. Désigner un répertoire de travail local. La démonstration utilise un rectangle synthétique et cinq zones de mouvement.

```sh
python tools/wardrobe/hair_lab.py demo --out "$OUT" --trace
```

Ouvrir `Hair.html` hors ligne. Faire glisser la tête, relâcher, essayer la secousse puis le ralenti. Choisir une mèche, afficher les repères et régler la réponse. Chaque cercle indique une attache, chaque point plein la pointe. Le compteur affiche son écart à la pose de base en pixels du modèle. Les boutons de rétablissement reprennent les réglages chargés. **Exporter le profil** produit le JSON source à vérifier avant de recompiler.

Le réglage se fait sur une pose fixe. L’essai des vrais angles, des émotions et des collisions revient à l’intégration. Le sélecteur d’atlas accepte un fichier local de la dimension annoncée par le profil. `review(spec, data, sample, textures={page: path}, inserts=[…])` permet aussi à l’intégration de préparer un HTML privé avec ses pages et ses images de contexte au repos. Chaque insertion contient `bounds` [gauche, bas, droite, haut] en coordonnées de modèle, `z` dans l’ordre du renderer et `png` en URL de données. Le bouton Contexte masque ces images. Aucune connexion sortante. Conserver cette page et ses traces dans l’espace privé du personnage.

## Préparer une coupe

1. Vérifier la coiffure et les axes sur l’export avant de placer les ressorts. Suivre la hiérarchie du [tutoriel XY de Cubism](https://docs.live2d.com/en/cubism-editor-tutorials/xy/), la distinction entre volumes et mèches du [guide cheveux](https://vtubermodel.wiki/live2d/hair/) et l’enchaînement du [guide de physique](https://docs.live2d.com/en/cubism-editor-manual/physical-operation-setting/). Le Lab réemploie le pas de ressort amorti de `src/physics.mjs` avec deux étages par axe. Il ne modifie aucune table de physique Cubism.
2. Partir de [l’exemple complet](demo.py). Dans le projet du personnage, écrire un JSON `hair-v1` avec le préfixe de ses drawables, `drivers` et `panels`. Sur la fenêtre UV de chaque dessin, l’origine est en haut à gauche. Mesurer en pixels de texture. `flip` reflète l’abscisse dans cette fenêtre. `sheet` est la taille complète de la page en pixels.
3. Chaque commande porte un `id`, une plage `range` [hauteur de fin d’attache, hauteur de pleine liberté] et une `response` [fréquence en Hz, amortissement relatif, course latérale en pixels modèle, course verticale en pixels modèle, biais latéral]. Bornes respectives de 0,5 à 7, de 0,28 à 1,3, de 0 à 600, de 0 à 240 et de −1 à 1. Réserver les courses les plus amples aux extrémités. Les guides du volume indiquent aussi un `path` de couples [y,x] par y croissant. Les lister de gauche à droite sans croisement. Les deux voisins pondèrent chaque sommet.
4. Un panneau `mesh` contient le nom sans préfixe et les identifiants `guides`. Une géométrie déjà découpée conserve ses triangles par défaut. Pour répartir plusieurs guides sur une même face, voir [le volume arrière](#assouplir-le-volume-arrière). Pour ajouter des détails sur un rectangle de quatre sommets, indiquer `grid` [colonnes, rangées] de 2 à 80 cellules par axe. Le compilateur reprend la diagonale de l’original et ancre chaque point dans son triangle. Limites actuelles de 32 panneaux non masqués, 96 commandes et 16 000 sommets par panneau. Inspecter le budget sur la cible.
5. Pour chaque brin libre de `wisps` sur le rectangle ou sur la surface d’origine, créer une commande à plage [0,1] et sans `path`. `driver` la désigne. Décrire dans `curve` trois à vingt-six stations [x, y, rayon, x de peinture, y de peinture, rayon de peinture]. Les stations de la silhouette suivent une courbe de Catmull-Rom. Les échantillons de peinture doivent rester dans le dessin. Vérifier leur opacité sur l’atlas. Une section large se resserre jusqu’à la pointe. Une bordure optionnelle `rim` [x de peinture, y de peinture, épaisseur] emprunte un trait sombre au dessin. `over` place le brin devant son volume. La rotation incrémentale le long de la courbe préserve sa largeur. Un brin placé derrière doit rester visible aux angles utiles.
6. Si un raccord existant en bande de deux colonnes s’ouvre, `underlaps` contient [premier indice, dernier inclus, extension latérale, extension haute, extension basse] en pixels de texture. Utiliser uniquement sur le maillage original. Une sixième valeur facultative décale l’abscisse de lecture des guides en pixels signés, après `flip`. Elle ne modifie ni les UV ni la marge. Pour garder les yeux dégagés, `fit` accepte une entrée par `direction` (−1 ou 1). La courbe `x` [abscisse, décalage modèle signé] multiplie la courbe `y` [hauteur, poids de 0 à 1]. La correction suit l’angle et son inclinaison avant l’inertie. Un panneau de correction seule utilise `guides` vide.

## Assouplir le volume arrière

Si les pointes bougent et que le fond reste compact, isoler le panneau de fond. Comparer à une même hauteur deux bords et le centre sur des sommets d’origine. Pour chacun, soustraire la position déjà animée par le crâne de la position finale. Mesurer aussi la différence simultanée entre bord et centre. Un grand déplacement commun peut masquer un volume encore rigide.

- Répartir les guides de gauche à droite selon les lignes du dessin. Garder les racines solidaires du crâne. Progresser de la nuque amortie vers les masses latérales, puis vers le contour. Régler la hauteur de départ et la réponse avant d’ajouter des détails.
- Si une zone manque de sommets, ajouter `"subdivide": 2` ou `3` au panneau sans `grid`. Un entier de 1 à 8 divise chaque arête en autant de segments. Le coût en triangles est quadratique. Chaque nouveau sommet reste ancré dans un triangle d’origine par ses coordonnées barycentriques. Deux faces adjacentes partagent les mêmes points. Le calcul des poids utilise les guides à ces positions. Les bandes `underlaps` restent séparées et gardent leurs triangles. Une face à cheval sur une bande et le panneau est refusée.
- Pour une bande peinte 80 pixels plus à droite que sa position réelle, ajouter `-80` en sixième champ à son entrée `underlaps`. Confirmer le recouvrement en rotation puis sur inversion brusque. Examiner les deux extrémités de la bande.
- Pour une pointe libre, choisir un tracé `wisps` sur une zone UV continue, sans chevauchement ni triangle dégénéré. Le compilateur projette son tracé dans la surface, hors raccords, avant de lire les échantillons de couleur. L’extrapolation est limitée à une somme des poids barycentriques négatifs inférieure à 0,8 en valeur absolue. La racine doit être cachée et portée par le bon parent. Inspecter le profil en mouvement, y compris les mèches derrière le panneau.
- Contrôler `stress` et la parité. Si les voisins se croisent, diminuer l’écart de fréquence ou de course, élargir leur transition et revérifier les deux sens. Aucun changement de format ni de lecteur n’est nécessaire. Les indices d’origine et la pose statique du volume sont conservés.

## Compiler et vérifier

Pour un export autorisé, réutiliser l’environnement de [l’atelier](../README.md), sa dépendance Playwright, Chromium et le Core Web local du propriétaire. Le CLI partage le lecteur et le cache de `gesture.sampling`. Le cache est facultatif et reste hors Git.

```sh
python tools/wardrobe/hair_lab.py review --profile "$PROFILE" --moc "$MOC" --core "$CORE" --chromium "$CHROME" --cache "$CACHE" --out "$OUT" --trace
python tools/wardrobe/hair_lab.py build --profile "$PROFILE" --moc "$MOC" --core "$CORE" --chromium "$CHROME" --cache "$CACHE" --out "$OUT"
python tools/wardrobe/hair_lab.py verify --profile "$PROFILE" --moc "$MOC" --core "$CORE" --chromium "$CHROME" --cache "$CACHE" --out "$OUT" --parity "$ORG_JSON_JAR"
```

- `build` livre ensemble `hair.json`, `strands.js` et `StrandRig.java`. L’API `hair.production.deliver` accepte les chemins du consommateur. `verify` compare les trois fichiers octet par octet. `--parity` est facultatif et nécessite un JDK récent et une archive org.json locale. Il compare indices, UV, activation et toutes les coordonnées sur 180 étapes incluant pause et désactivation, avec une tolérance de 0,001 px.
- Le passage synthétique dure huit secondes, de 15 à 240 images/s via `--fps`. Il vérifie l’orientation, l’ancrage à 0,01 px et l’allongement maximal des sections libres à 5,5 %. Le reliquat de fin est fourni séparément. `--trace` sur demo, build ou review écrit `strand-trace.json` au format `motion-2d/v1`. Les paires `.root` et `.tip` comportent leurs cibles sans inertie à chaque date. Des sondes qui partagent un même pilote reçoivent des suffixes distincts.
- Contrôler à part les mouvements de la tête et du buste, la visibilité des iris, les mèches sous les oreilles, les accessoires, le col, les collisions et les changements de coupe pendant la parole. Un faible écart de racine à son parent ne prouve pas que le parent correspond au bon angle.

## Relier le lecteur

Confronter `export` à l’empreinte du MOC et `ppu` à son échelle. En cas d’incompatibilité garder la coupe d’origine. Appliquer le profil sur les sommets du modèle déjà animé, après l’habillage et les gestes. Utiliser une horloge en millisecondes, un appel `step(now, active, x, y, roll, turn, tilt)` par mise à jour. Fournir l’excitation horizontale et verticale normalisée, le roulis normalisé, l’orientation gauche/droite de −1 à 1 puis l’inclinaison en radians. Une même impulsion physique ne doit entrer qu’une fois. `active=false` désactive la vue. Une interruption de plus de 250 ms réinitialise les vitesses. Sous-pas de 1/120 seconde au maximum.

Sur le Web, `StrandMotion.attach(core, data)` donne `rig` et `destroy()`. Détacher dans l’ordre inverse des vues. En Java, réserver les tampons aux maxima des deux géométries avant de lancer le renderer. Associer `StrandRig.Panel.name` au drawable exact, contrôler `count`. Quand `active()` est vrai, présenter ensemble `pose(vertices)`, `uv`, `indices` et leurs tailles. Ces tableaux sont réutilisés. Ne conserver aucune copie de la pose d’une image à la suivante. Ne publier ni page de contrôle ni données du modèle dans le Lab.

## Tests locaux

```sh
npm test --prefix tools/wardrobe
python -m unittest discover -s tools/wardrobe/test -p "test_hair.py"
```
