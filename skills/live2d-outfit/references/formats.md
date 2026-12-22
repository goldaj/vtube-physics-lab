# Formats version 1

Le profil de l’avatar est la référence commune. La commande `inspect` sépare les paramètres, donneurs, déformateurs et ressources observés des repères anatomiques déclarés. Appelle `catalogue` pour retrouver les choix existants. Garde chaque fiche, feuille et patron près de leurs sources. Les fichiers de sortie doivent avoir leur propre nom.

## Fiche

Exemple de structure à adapter à la demande et aux noms publiés par le profil local.

```json
{
  "version": 1,
  "id": "bolero",
  "model": "AvatarIdentifie",
  "label": "Boléro de scène",
  "description": "Boléro court sur la tenue de scène, fermoir argenté.",
  "palette": ["marine", "argent"],
  "materials": ["velours", "métal"],
  "pieces": [
    {"name": "Boléro", "region": "bust", "fit": "fitted"},
    {"name": "Fermoir", "region": "bust", "fit": "attached"}
  ],
  "visibility": "exclusive"
}
```

`fit` vaut `fitted` pour le tissu solidaire, `free` pour le bord mobile, `attached` pour le bijou ou la pièce fixée. Les régions sont des clés du profil. Indique le `model` déjà identifié dans le contexte, en utilisant le nom du profil confirmé. Les champs `base`, `default`, `artDirection`, `preserve` et `targets` précisent le contexte. `brief` indique les omissions locales et les questions. Complète la fiche avec le contexte fourni avant de les poser.

## Étendre une garde-robe existante

Utilise ce chemin pour ajouter **une** valeur à la fin d’un axe de tenue déjà animé. Garde le profil de fabrication précédent intact. Donne à `source` le CMO3 actuel, à `rig.sourceSha256` son empreinte et à `model` une copie figée du manifeste qui correspond au CMO3. Le chemin de sortie `delivery.manifest` doit rester distinct. Conserve les valeurs et libellés historiques dans le même ordre. Un profil d’extension décrit uniquement les nouvelles feuilles.

```json
{
  "selector": {"id":"ParamOutfit","name":"Tenue","from":"ParamHair","states":["day","night","tea"]},
  "labels": ["Jour","Nuit","Thé"],
  "extend": {
    "visible": ["SleevelessArmLeft","SleevelessArmRight"],
    "accessory": {
      "selector": {"id":"ParamClip","name":"Barrettes","from":"ParamHair","states":["none","flower","bow"]},
      "labels": ["Sans","Fleur","Nœud"],
      "detach": {"HairFlower":[1]}
    }
  }
}
```

- Cet extrait se place dans `rig`. Omets `original` et `replaced`. La liste `extend.visible` énumère uniquement les maillages déjà pilotés par la tenue qui doivent rester présents sur la nouvelle valeur, par exemple les bras. Les éléments du corps sans axe de tenue restent intacts.
- Garde les identifiants de calques uniques. Ici les habits ont `show: [2]`. Pour le nœud, ajoute `selector: "ParamClip"` et `show: [2]` au rig de ce calque. Le même entier désigne deux axes distincts. L’ancien ornement quitte l’axe binaire de coupe grâce à `detach`. Pour réutiliser l’axe de barrette au lot suivant, garde sa définition et vide `detach`. Omets le bloc accessoire si la tenue ne touche aucun ornement. L’atelier conserve les axes de mouvement du donneur, même après l’axe de choix.
- Pour ajuster la largeur par hauteur, chaque ligne de `rails` donne `[yFeuille, xCentreFeuille, yCanevas, xCentreCanevas, échelleHorizontale]`. Les deux Y croissent strictement, couvrent le panneau entier et la largeur reste positive. Conserve un `transform` affine pour les UV du PSD. Les rails ne déforment que les formes du maillage.
- Utilise `inspect`, `catalogue`, `plan`, `pieces tea`, puis `build`. L’aperçu `render --layers` aide au placement statique. Seul l’export permet de juger les déformateurs et les masques réels. Passe ensuite `verify` avec le manifeste produit. Contrôle `maxSourceDriftPx`, les rapports d’aire strictement positifs, les attaches et `swayPx`. Une translation du parent de la barrette figure séparément dans `parentOffsetsPx`. Ne la compense pas une seconde fois.
- Une évolution du code, des matières ou du profil invalide le dossier de fabrication. Choisis un nouveau dossier. Des changements simultanés de plage de physique, de plusieurs valeurs ou de la topologie existante demandent un chantier distinct.

## Ajout d’état

Structure indicative avec des coordonnées fictives. Pour chaque pièce, choisis les coordonnées de la feuille réelle. Inclure dans `reuse` toutes les pièces **déjà découpées** qu’il faut conserver, y compris les portions de peau visibles. Une robe complète ne doit pas recouvrir une autre robe. Si un vêtement de référence et le corps ne forment qu’une image, séparer les éléments utiles. La référence originale reste accessible à l’état zéro.

```json
{
  "version": 1,
  "id": "bolero",
  "output": "Avatar_vNext",
  "reuse": ["BodyNeck", "BodyArms", "StageDress", "StageBoots"],
  "sheets": [{
    "id": "StageCoat",
    "file": "coat.png",
    "transform": [2, 2, 100, 40],
    "pieces": [
      {"id": "Coat", "rows": [[16, 20, 214], [66, 16, 218], [118, 30, 204]],
       "rig": {"part": "PartCoat", "region": "bust", "order": 508, "cell": 16}},
      {"id": "Clasp", "rows": [[48, 108, 126], [68, 108, 126]],
       "rig": {"part": "PartCoat", "region": "bust", "order": 509, "cell": 7, "pin": [334, 156]}}
    ]
  }],
  "seams": [["Coat", "Clasp"]]
}
```

- `pieces ID` donne les panneaux réutilisables de cet état et son rapport `GarmentDescriptor` détaille les attaches. `brief` peut lire une fiche isolée. Pour `compose`, le brief, les PNG et le nouveau patron sont voisins du patron d’origine. Les coutures entre deux panneaux réutilisés sont reprises automatiquement. Déclare les nouvelles coutures dans `seams`. `compose` attribue le prochain indice, les empreintes des PNG, les dimensions, le donneur et les visibilités. Les indices précédents ne changent pas. Une retouche sur place d’un patron existant exige de reporter l’empreinte de `scan` et de garder les `show` explicites. Une fiche seule ne définit pas la géométrie.
- `scan --box x y droite bas` limite l’analyse. Les bords droit et bas sont exclus. `--rgb rMin gMin bMin rMax gMax bMax` isole une gamme de couleurs. Le rapport enregistre les composantes, leurs pixels et les lignes simplifiées. Si `review` est vrai, plusieurs intervalles peuvent occuper la même ligne. Séparer les panneaux ou définir les trous au lieu de remplir l’espace négatif.
- `rows` contient des triplets `[y,gauche,droite]` ordonnés par y croissant, en pixels de l’image, origine en haut à gauche. `holes` soustrait des séries de triplets. `extend` fixe les deux lignes limites de prélèvement du tissu sous une couture. `fade` donne les hauteurs d’estompe en haut et en bas. `underpaint` fournit des masques explicites à combler derrière un détail détachable. Pour le fermoir, nettoyer d’abord son empreinte sur le corsage. `trim` suit un ruban contrasté dans une boîte aux bornes inclusives. Les seuils de canal se règlent en lisant la feuille.
- `transform` indique échelle X, échelle Y, translation X et translation Y vers le canevas. Une pièce peut redéfinir la transformation. `rig.shear` est une paire [pente, ligne pivot] dans l’image. `rig.pin` est en pixels du **canevas**. `rig.cell` contrôle la taille de grille, de 3 à 128 pixels. Un nombre plus petit densifie le maillage. Vérifier la marge d’atlas après chaque ajout.
- Déclare les bons raccords dans `seams`. Une nouvelle feuille recouvrant toutes les anciennes pièces du dessin indique un mauvais découpage. Examine visuellement les raccords même si les aires de contact sont positives. Consigne une demande de nouveau déformateur en l’absence de donneur. Les clés et la physique existantes sont conservées.

## Partager la base avec la tenue initiale

Consulte `pieces` pour savoir quels membres existent déjà. Pour une nouvelle tenue, privilégie leur réemploi via `reuse`. Quand le dessin de départ comporte un membre et un accessoire fusionnés, la première séparation requiert un nouvel export.

- Dans le patron, liste dans `rig.replaced` les seuls identifiants de `original` dont le dessin doit disparaître de tous les états. Chaque pièce d’origine reste disponible pour transmettre ses déformations.
- Chaque remplaçant indique ce `donor` et ajoute `0` à `show`. Un bras commun peut avoir `[0, 1, 2]`. Une jambe `[0, 1]` peut porter un soulier `[0]` ou un pied nu `[1]`. Place les pièces du même donneur côte à côte dans l’ordre de dessin. Vérifie le raccord sous le vêtement avec `seams`.
- L’atelier refuse le double affichage et le retrait sans remplaçant. À l’export, il contrôle l’ordre initial en regroupant les pièces consécutives du même donneur. Les profils qui omettent `replaced` gardent le rendu initial.
- Si l’ombre d’une mèche est imprimée sur la peau, délimite sa réserve avec `underpaint`. Le seuil facultatif `edge.minAnchor` de 0 à 255 écarte les sources trop sombres sur le canal `relativeTo` sans agrandir la zone de correction. Préserve l’ombre naturelle du menton.

## Ajuster un membre continu

`piece.rig.limbFit` s’applique à un membre qui descend sur le canevas de repos. Les valeurs sont exprimées en pixels de ce canevas après placement du panneau. L’éditeur garde la grille de texture d’origine. Les positions ajustées servent à l’aperçu, aux raccords et à la construction des formes du rig. L’exemple décrit le côté gauche de l’image de Jade r21 v56.

```json
{
  "rootY": 1260, "lockY": 1615, "ramp": 120,
  "joint": [1342, 2475], "lengthScale": 0.94,
  "blendY": 2170, "tipScale": 0.90, "axisSlope": -0.32,
  "drift": [[1615, 1915, 3], [1870, 2475, 11]]
}
```

- `rootY` et `joint` repèrent le départ et le centre du poignet d’origine. `lengthScale` donne le rapport des hauteurs entre ces deux repères. Toute la zone au-dessus de `lockY` reste fixe. La compression augmente progressivement sur la hauteur `ramp`. Le Lab refuse une inversion du membre.
- Entre `blendY` et le poignet, la largeur converge en douceur vers `tipScale`, autour de la pente locale `axisSlope` (écart horizontal par pixel vertical). La main entière est ensuite réduite uniformément autour du poignet.
- Chaque entrée facultative de `drift` est un triplet début Y, fin Y, déplacement horizontal signé. Les déplacements progressifs s’additionnent. Pour le côté droit de Jade, le poignet est à X 2500, la pente vaut 0,32 et les déplacements valent −3 puis −11. Relever chaque côté sur le modèle concerné.

Toujours repartir du dessin d’origine avec le patron courant. Si une nouvelle base intègre déjà la retouche dans ses pixels, recalibrer les repères avant de réutiliser le réglage. Mesurer les manches ajustées avec `edgeFit` et consulter `impact` sans filtre de tenue pour une base partagée. Les matériaux privés qui utilisent la même géométrie suivent le nouveau rig après recalage local.

## Ajuster un bord à un membre

Extrait du `rig` de la manche située à gauche sur le dessin de Jade. Le [guide des raccords](raccords.md) précise comment choisir les valeurs sur une nouvelle coupe.

```json
{
  "taper": [396, 450, 460, 0.303],
  "edgeFit": {
    "against": "JAD_R21_BARE_ARM_L",
    "side": "left",
    "band": [1522, 1559],
    "limits": [0, 14]
  }
}
```

- `taper` est facultatif. En pixels du **dessin source**, indique les hauteurs de début et de fin, l’abscisse du pivot, puis la fraction de resserrement dans [0, 1[. La courbe progressive laisse intacte la zone du haut. La grille de lecture de la texture reste affine. Les formes du rig portent la déformation. Le contrôle UV après export détecte une grille de lecture déformée par erreur.
- `edgeFit` est indépendant de `taper`. `against` désigne un autre panneau de l’atelier visible dans tous les états du vêtement. `side` vaut `left` ou `right` **dans l’image**. `band` utilise les ordonnées du **canevas du modèle**, borne supérieure exclue. Choisir une bande pleine du bord, entre les plis et l’extrémité irrégulière des festons. Les deux pièces doivent s’y rejoindre ligne par ligne.
- `limits` indique les deux bornes incluses du dépassement signé, en pixels du modèle. Une valeur négative indique que le membre ressort. Vérifier séparément la marge de chaque côté en fonction du dessin et de son aisance. Ne pas appliquer les réglages de la dentelle à une manche ample.
- `layers` et `check` mesurent les masques assemblés. `verify` vérifie aussi l’ordre et la géométrie exportée, puis relève les extrêmes dans `edgePx` en suivant le déplacement vertical moyen du panneau sur les poses déclarées. Une forte rotation ou un membre croisé se contrôle visuellement. Les limites s’appliquent aux seules bandes déclarées.
- `impact AVANT/layers.json APRES/layers.json` compare par identifiant les empreintes des panneaux, leur placement, leur rig et leurs états. L’ajout d’un état qui réemploie le même panneau ne modifie pas les états précédents. `repacked` compte les déplacements d’atlas séparément. `--only ID` refuse les changements de dessin, de visibilité ou de géométrie dans une autre tenue. Un recalage privé reste à contrôler séparément.

## Envelopper un membre

Pour une ouverture de manche ou de chaussette, ajouter sur la pièce de devant, au même niveau que `rows`, un tracé tel que `"upperEdge": [[10, 34], [17.5, 37], [25, 34]]`. Indiquer des points `[x,y]` en pixels source, par abscisses strictement croissantes. Le patron interpole la coupe sur cette plage seulement et conserve l’antialiasing. La pièce arrière reprend les mêmes axes et recouvre toute la ligne. Voir les [contrôles de raccord](raccords.md#ouverture-et-accessoires-superposés).

Si un accessoire existant contient aussi de la peau peinte, `runtime` peut réserver une version ajourée sur la nouvelle page mobile. Renseigner `delivery.openFronts` sur la fiche. Exemple schématique pour un dessin plus rouge que le cuir.

```json
{
  "sourcePage": 2,
  "sha256": "<empreinte de la page source>",
  "rects": [[24, 32, 144, 224]],
  "opening": {"endY": 128, "channel": 0, "relativeTo": 1, "threshold": [2, 10]}
}
```

Les pages doivent avoir les mêmes dimensions. Les rectangles `[gauche,haut,droite,bas]` en pixels de texture excluent la droite et le bas. Réserver quatre pixels libres autour de chacun sur la nouvelle page. Au-dessus de `endY`, la différence entre les canaux RVB indiqués (0 à 2) commande la transparence entre les deux seuils. En dessous, la matière reste intacte. Vérifier le résultat en gros plan sur une base claire et foncée. Les UV restent ceux de la pièce initiale. Le lecteur choisit la page ajourée uniquement quand la matière sous-jacente est portée. L’export brut de l’éditeur reste inchangé.

## Animer un pan de tissu

`piece.rig.sway` lie une partie du maillage à un paramètre existant. Ce réglage convient à un ourlet ou à un cordon. Le donneur a une seule forme au repos, sans liaison directe ni `pin`. Son parent peut suivre le buste. Choisis pour le tissu un paramètre distinct de ceux qui déplacent déjà ce parent. Conserve les donneurs articulés pour les manches et le pantalon.

Extrait du cordon de Jade, exprimé en pixels du canevas posé.

```json
{
  "sway": {
    "parameter": "ParamJadeSkirtSway",
    "zones": [
      {"x": [1780, 1852, 1995, 2058], "y": [1935, 2220, 2234, 2342], "delta": [11, -0.8]}
    ]
  }
}
```

Chaque axe comporte quatre bornes `a < b <= c < d`. Le poids passe progressivement de zéro à un entre a et b, reste à un jusqu’à c puis retombe à zéro en d. Les poids des deux axes se multiplient. Les déplacements des zones s’additionnent. Laisse les points de couture hors des zones mobiles. Le rig crée trois clés aux valeurs minimale, de repos et maximale du paramètre, avec les déplacements opposé, nul et indiqué. Le choix discret de tenue reste indépendant.

Vérifie que la physique ou un mouvement existant entraîne ce paramètre. L’essayage sur calques sert au placement. Sur le MOC3, `verify` vérifie les deux courses, les points fixes et l’orientation des triangles. `swayPx` indique le déplacement maximal mesuré par pièce. Ces courses forcées ne mesurent pas l’amplitude habituelle du suivi en direct.

## Retouche de panneaux existants

Utilise `revise` pour une correction locale d'un dessin. Un exemple avec la veste et son fermoir sur une même feuille est donné ci-dessous.

```powershell
python -B $outil revise $image $patronSuivant Coat Clasp --output Avatar_v2 --brief $fiche
```

Le PNG doit être à côté du patron, aux dimensions exactes de la feuille et dans le même repère. L’outil crée un patron voisin, renseigne `art.file` et `art.sha256` sur les pièces choisies et indique les états affectés. Il conserve les masques de la feuille, les repères, les donneurs et les autres pièces. Une retouche sur un panneau partagé touche chaque tenue qui l'utilise. Vérifie la liste renvoyée. Pour un élément qui doit varier entre deux états, utilise deux panneaux à visibilité exclusive.

Le brief facultatif désigne un état existant qui utilise tous les panneaux choisis. Garde des noms distincts pour le PNG de retouche, le patron de travail et le CMO3. Compare les bords sous les bras et les raccords du vêtement sur `render --layers`. Un cadrage de même taille peut décaler le dessin. Ajuste alors les `rows` ou la transformation sur la copie. Si l’alpha fait varier les cellules visibles, le maillage peut changer même à placement d’atlas identique. Reconstruis puis contrôle l’export dans le Core.

## Corriger une couleur sur un rig livré

Quand le même défaut apparaît sur plusieurs tenues, comparer le panneau isolé, son ordre de dessin et les valeurs de `show`. Si les variantes partagent la même peau, corriger la pièce commune une fois. Vérifier aussi les coiffures qui peuvent dévoiler la zone. Garder un rendu de référence tel quel.

1. Refaire `layers` avec le patron précédent dans `AVANT`. Conserver le manifeste exporté correspondant.
2. Corriger le patron en copie. Sur une pièce, `underpaint` retire par exemple la trace d’une mèche mobile au moyen d’une petite réserve intérieure. Pour harmoniser une feuille, comparer sur une même pose des zones équivalentes de l’image de référence et du rendu. Contrôler le cou, les extrémités, les ombres et les coutures.
3. La propriété facultative `tone` d’une feuille contient trois courbes `red`, `green`, `blue` de points `[entrée,sortie]` couvrant 0 à 255, avec entrées croissantes et sorties non décroissantes. `key` vaut `[r,g,b,bas,haut]`. Le score r×R + g×V + b×B détermine une transition douce entre absence de correction et application complète. Cela permet d’exclure des tissus à partir de couleurs mesurées. `strength` peut faire varier l’intensité avec des points `[y,poids]` en coordonnées de la feuille et des poids de 0 à 1. Le réglage intervient après le nettoyage de la pièce et avant la génération du PSD et de l’atlas. Le modèle garde les transparences. La disposition des calques transmet la courbe à `material`, qui l’applique au nouvel échantillon avant son mélange avec la base déjà traitée.
4. Après `layers` et le rendu de contrôle, exécuter `build` dans `APRES` pour conserver les sources éditables. Utiliser ensuite `retouch AVANT APRES NOUVEAU_DOSSIER PANNEAU_1 PANNEAU_2 --page 4 --tag raccord-v2 --manifest MODELE`. Adapter le numéro de page, le tag et la liste exacte des identifiants modifiés. Le résultat garde le MOC3 et attribue une nouvelle adresse à la page. Contrôler ce résultat avec `verify APRES --manifest NOUVEAU_MODELE` sur le patron corrigé et avec `render`.
5. Si un autre calque, une transparence, un bord libre ou le placement UV doit changer, refaire le montage et l’export dans Cubism. Le transfert direct ne traite qu’une page à placement constant. Il refuse les changements de couverture. Une couleur de bord semi-transparent doit provenir exactement de la courbe déclarée. L’opacité de l’export SDK reste celle d’origine.
6. Vérifier les états hors correction par comparaison pixel à pixel. Refaire les variantes dépendantes à partir de la nouvelle page et de son `layers.json` vérifié. Contrôler les empreintes des fichiers sources et le MOC3 avant de mettre à jour les deux empreintes du plan de recalage. Conserver les données privées hors dépôt.

## Variante de texture sur le même rig

Utilise `material` si la silhouette, les UV, le paramètre, les déformateurs et les ordres de dessin conviennent déjà. Pour une nouvelle découpe ou des pièces qui dépassent, reprends plutôt le patron avec `compose` ou `revise`. Garde le dessin fourni et le dossier de fabrication hors des dépôts quand le modèle doit rester local.

```powershell
python -B scripts/outfit.py material $recalage $calques $dessin $nouveauDossier --manifest $modele
python -B scripts/outfit.py render $preuve --manifest $variante --state $etat
```

`$calques` est le `layers.json` issu de la fabrication de cette page. `$variante` désigne le manifeste du même nom dans le nouveau dossier. Le fichier de recalage suit ce format, illustré par un exemple synthétique. Remplacer les empreintes par les 64 chiffres hexadécimaux SHA-256 des fichiers d’entrée.

```json
{
  "version": 1, "page": 2,
  "mocSha256": "<MOC3>", "layoutSha256": "<layers.json>",
  "textureSha256": "<atlas exporté>", "artSha256": "<dessin PNG>",
  "clear": ["Insigne"],
  "maps": [{
    "pieces": ["Manteau"],
    "rows": [[20, 15, 30, 25, 70, 65], [90, 87, 28, 22, 72, 71]],
    "bias": [0, 0, 0], "fade": [20, 24, 86, 90]
  }]
}
```

- `page` est l’indice dans `FileReferences.Textures` à partir de zéro. Les empreintes lient le plan à sa géométrie et au dessin.
- Chaque ligne commence par la hauteur sur la feuille de découpe puis la hauteur correspondante sur le dessin. Les paires suivantes donnent les abscisses sur la feuille puis sur le dessin. Placer les mêmes repères de gauche à droite sur chaque ligne et couvrir les raccords. Les deux séries de coordonnées sont croissantes. L’outil interpole entre repères et prolonge le bord aux extrémités.
- Chaque panneau apparaît une seule fois. `clear` retire les accessoires explicitement énumérés. `bias` ajuste les trois canaux de couleur pour harmoniser deux sources. Les parties échantillonnées doivent être opaques. Un fond blanc peut entrer dans le cadre. Vérifier les contours au rendu.
- `fade` dose la couleur et `opacity` atténue la couverture avec quatre hauteurs. La première paire règle la montée de zéro à un et la seconde le retour à zéro. Sans ces options, l’outil applique la nouvelle couleur sur l’alpha de la page d’origine.

La commande produit un dossier autonome, sans écraser un dossier existant. Seule la page désignée change. Tester l’état donneur au repos et en appui avec les deux coiffures utiles. Une application qui monte cette page à la demande doit remettre sa texture initiale en quittant l’état. Le manifeste ne crée aucune entrée de menu à lui seul.

## Contrats de sortie

`BodyRigDescriptor` sépare `observed`, `declared` et `unavailable`. Le `FitPlan` contient la fiche, les panneaux, les donneurs, les visibilités et les coutures. `layers.json` contient les fichiers, placements et empreintes. `rig.json` récapitule sommets et formes clés. `receipt.json` sert à la reprise. Le `RenderReport` rassemble les mesures post-export avec la portée de la vérification. Pour intégrer le catalogue à une application, garder les ID persistants et transmettre uniquement leur valeur entière avant l’évaluation du modèle. Prévoir un repli pour une version antérieure.
