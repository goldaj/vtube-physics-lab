# Méthode · Sorties physiques distinctes pour le tricot et le ruban

[Sommaire](README.md) · [Plan initial](protocole.md) · [Résultats](resultats.md) · [Reproduction](reproduction.md)

## 1. Objet et traçabilité

**Unité d’étude** · Un avatar r21, une tenue frontale, une version de patron et de lecteur. Les milliers de points d’une trace mesurent une trajectoire. Ils ne constituent pas des observations humaines indépendantes. Les conclusions sont descriptives.

**Plan daté** · Le [premier protocole](https://github.com/goldaj/vtube-physics-lab/commit/d665382) a précédé le réglage dynamique. Un premier export a montré des défauts de réserve. L’[amendement](https://github.com/goldaj/vtube-physics-lab/commit/a8bf570) consigne les reprises déjà faites, les seuils et le rôle de B avant le réglage temporel. Les traces de contrôle étaient réservées pour évaluer ce réglage. Elles ont servi ensuite à la revue visuelle des raccords. Après cette revue, seul le dessin d’une réserve au poignet a changé. La comparaison de cadence en sous-pas, le chronométrage graphique et la mesure d’écart entre pointes par paire sont exploratoires.

**Origine** · [Jade v57 à 5036a45](https://github.com/goldaj/jade-vtuber/tree/5036a455130594a9b6f00058c4df2ee3ebe8d3c2/jade-modeling), puis conservation de la mise à jour parallèle du dressing à `2bbe73a`. Les ressources de `jade-modeling` sont identiques entre ces deux bases. Le témoin reste le véritable manifeste v57. Les [sources d’étude à 7d7be59](https://github.com/goldaj/jade-vtuber/tree/7d7be59c5eae244d27a9d202cb8e3df220d507b5/jade-modeling/recherche/hiver-v57) sont isolées de la livraison.

**Sources techniques** · Le [tutoriel de réglage Live2D](https://docs.live2d.com/en/cubism-editor-manual/physical-operation-setting/) guide le choix de l’entrée, du pendule et de la sortie. Le [manuel des réglages physiques](https://docs.live2d.com/en/cubism-editor-manual/switch-viewer-setting/) traite notamment de l’export des informations de cadence. Le [cadre scientifique de la simulation réduite](../../docs/recherche/nedo/04-protocole.md) motive la distinction entre la forme, la commande et la lecture. Le présent calcul est une adaptation 2D déterministe. Aucun réseau NeDO, entraînement, dépôt de poids, matériau mesuré ni solveur de contact 3D n’intervient.

## 2. Séparer dessin, appuis et mouvement secondaire

L’ancien panneau `JAD_R21_HIVER_RUBAN` comprenait une zone de flanelle, le nœud et ses pointes. Son nom ne suffisait pas pour choisir une pièce à déplacer. [decoupe.mjs](decoupe.mjs) relit la feuille et le patron après contrôle d’empreinte. Les coupes s’expriment dans l’image source enregistrée, les pivots dans le canevas de 3 840 × 5 000. La gauche et la droite sont celles de l’image.

| Calque après découpe | Quantité | Traitement |
|---|---:|---|
| Réserves, chaussons, jambes de flanelle, manches et revers | 10 | Attaches existantes. Prolongement des carreaux sous la maille des hanches. Revers mobile avec le bras. |
| `RUBAN` | 1 | Le nom est conservé pour la traçabilité. Il porte le fond de taille stable. |
| `GAUFRE`, `NOEUD` | 2 | Haut crème et centre du nœud distincts, solidaires de leur parent. |
| `LIEN_L`, `LIEN_R` | 2 | Une racine et un maillage par pointe, y compris le bord sombre de contact. |
| `MAILLE` | 1 | Une surface commune porte les deux pans, les poches et leurs motifs. La réserve de poignet suit le tracé du bord, sans entraîner le revers. |

Douze pièces deviennent seize pour l’hiver. Le jeu complet produit 42 calques de l’atelier. Les éléments imprimés sur le tricot restent liés à celui-ci. Le projet permet aussi de réutiliser le haut crème et le nœud indépendamment.

Pour chaque pointe, estimer un fond $B$ par prolongement local des rayures de gauche et de droite. Dans la bande de recouvrement, calculer une opacité minimale qui laisse la couleur du premier plan $F$ dans l’intervalle de stockage. Recomposer avec $C=\alpha F+(1-\alpha)B$. L’arrondi à huit bits est inclus dans la mesure. L’erreur maximale de 0,4902 niveau par canal concerne seulement les pixels extraits des deux pointes, avant atlas et filtrage. Elle ne mesure ni toute la tenue, ni l’exactitude du tissu auparavant caché.

Les limites de la maille sont cherchées dans deux bandes enregistrées du patron, puis lissées. La couleur ne sert pas de masque global. Les carreaux se prolongent derrière le bord et les réserves rejoignent les deux jambes. [essayage.py](essayage.py) contrôle la superposition avant export. [couverture.py](couverture.py) recommence après export en utilisant les positions et UV natives, le rasteriseur de contrôle [core_review](../../tools/wardrobe/core_review.py) et la texture finale. La zone complémentaire mesure 640 × 730 px à l’échelle du canevas, de −320 à +320 en x et de −40 à +690 en y depuis le repère du nœud arrondi. On compte les pixels d’alpha inférieur à 250 sur 255. Ce rectangle ne représente pas les contours extérieurs.

## 3. Construire les formes dans le repère du parent

### Maille

[formes.py](formes.py) utilise la grille de rendu issue du patron. La consigne $d_i$ combine deux fenêtres en x et y. Sur les rampes on interpole avec $s(u)=u^2(3-2u)$ pour $0\leq u\leq 1$. La course horizontale maximale est de 44 px. La composante verticale initiale vaut au plus 5,5 px, en sens opposé sur les deux pans. Les sommets de hauteur $y\leq1990$ sont fixés. Pour chaque arête au repos, $e_{ij}$ est la direction unitaire de $i$ à $j$. Les deux diagonales de chaque quadrilatère contribuent au calcul.

$$
q_*=\mathop{\rm argmin}_{q,\ q_{\rm fixé}=0}
\sum_i \|q_i-d_i\|^2
+k\sum_{(i,j)}\left[(q_j-q_i)\cdot e_{ij}\right]^2.
$$

Le premier terme conserve l’intention du dessin. Le second pénalise l’allongement axial au premier ordre. Calcul par gradient conjugué sur les degrés libres, tolérance relative $10^{-9}$, plafond de 600 itérations. On remet ensuite $q_*$ à la même excursion horizontale maximale que $d$. La tolérance concerne le système **avant** cette remise à l’échelle. Le critère de sélection porte sur la forme **après** remise à l’échelle. Le coefficient $k$ est numérique et dépend de la grille.

Les arêtes de mesure sont celles des triangles de rendu, comptées une seule fois, y compris en périphérie invisible. Le 95e centile regroupe les deux poses extrêmes. On mesure $|\ell'/\ell-1|$ et l’aire signée relative $A'/A$. L’algorithme retient la plus petite valeur du 95e centile parmi les candidats qui améliorent le témoin lisse, gardent $A'/A>0$ et un écart vertical maximal de 18 px pour la maille. Les attaches sont contrôlées dans le modèle exporté. Il s’agit d’une approximation élastique linéarisée et statique, sans masse ni frottement.

### Extrémités du lien

À partir de chaque pivot, $h$ est la distance vers le bas et $x$ l’écart latéral. La tangente tourne progressivement selon

$$
\theta(h)=\pm0{,}275\left[1-(1+h/21)\exp(-h/21)\right].
$$

La nouvelle ligne centrale est l’intégrale de $(\sin\theta,\cos\theta)$ de 0 à $h$, évaluée par quadrature de Gauss à 12 points. On ajoute $x(\cos\theta,-\sin\theta)$ pour conserver les sections normales. Les points au-dessus du pivot restent immobiles. La ligne centrale continue a une vitesse paramétrique unitaire aux formes extrêmes. Les bords, le maillage discret et les interpolations entre formes peuvent encore s’étirer. Les deux brins ne disposent d’aucune contrainte de collision.

### Export

[montage.py](montage.py) monte une copie de travail via les outils du Lab et l’adaptateur Jade. Il remplace la liaison de balancement de chaque surface concernée sans écrire dans une liaison partagée. Les paramètres `ParamJadeKnitHem`, `ParamJadeTieL` et `ParamJadeTieR` portent chacun trois clés de −1 à +1 croisées avec les quatre états de tenue. L’état 3 désigne l’hiver. Les 53 paramètres initiaux gardent leur ordre. Le CMO contient les formes communes. Les réglages temporels se trouvent dans les trois `physics3.json` de la branche Jade.

L’export a été effectué dans l’instance ouverte de Cubism Editor PRO 5.3.05, cible SDK 5.0. Les pages 00 à 03 de la livraison mobile sont réutilisées octet pour octet. La page 04 d’étude, le MOC3 et le CDI sont repris ensemble. Les variantes partagent ces fichiers. Il n’y a ni déformation de captures, ni interpolation générative du film.

## 4. Dynamique et séparation des gestes

[dynamique.py](dynamique.py) conserve les 15 groupes historiques, leur ordre et leurs destinations. Chaque pendule supplémentaire reçoit 78 % de l’appui, 17 % de l’angle Z du corps et 5 % de l’angle X du corps, avec les mêmes conventions que `PhysicsR21SkirtHem`. Les trois entrées sont de type X, réflexion active, position normalisée entre −10 et +10. Une sortie d’angle réfléchie, au sommet 1 et de poids 100 %, alimente chacune des nouvelles destinations. Les poids sont ceux du lecteur, sans conversion en unités SI.

[gestes.py](gestes.py) sépare trois sources. Les transitions prescrites suivent une demi-cosinus. Les temps sont mesurés en secondes.

| Série | Durée | Fonction et dernière immobilisation |
|---|---:|---|
| CAL | 8 | Réglage sur deux paliers et un retour. Dernier arrêt à 5,05. |
| TEST | 13 | Contrôle réservé avec changements d’appui asymétriques, corps incliné, regard, respiration et clignements. Les trois entrées du pendule sont fixes à partir de 10,55, après le décalage d’inclinaison de 92 ms. |
| IDLE | 36 | Les sept courbes de paramètres de la boucle v57 sont évaluées en Bézier cubique restreinte. Un cycle sans fondu ni autre intention. |

[reglage.py](reglage.py) évalue à 60 Hz 8 mobilités × 5 retards × 6 couples accélération/rayon. Le gain initial est 0,25. Pour chaque réponse, diviser par son maximum absolu sur CAL. Trois caractéristiques permettent de viser une lecture particulière.

1. Temps du minimum de la première fenêtre $t<2{,}1$ par rapport à la fin de la première transition à 1,2. Une valeur négative précède donc l’arrêt du corps.
2. Plus grand rebond de signe opposé dans cette même fenêtre, plancher nul.
3. Dernier échantillon au-dessus de 2 % du maximum absolu de la réponse, compté depuis 5,05, avec plancher nul.

On minimise la somme des carrés des écarts aux cibles divisés respectivement par 0,04 s, 0,075 et 0,22 s. Exclure les retours supérieurs à 1,95 s. L’ordre de grille départage les égalités. Le gain final remet la pointe de CAL à 0,74 pour la maille et 0,78 pour les liens. Les valeurs sont ensuite rejouées. Les cibles sont des choix d’animation. Le temps absolu de stabilisation dans les résultats emploie, lui, le seuil de 0,02 de la **demi-course du paramètre** pour toutes les commandes du cas.

Le contrôle de gain seul multiplie la sortie d’origine par 2,537676, avec écrêtage aux bornes. Sa pointe sur CAL est ainsi égale à celle de la nouvelle maille. L’équivalence avec le réglage de l’échelle de sortie a été contrôlée sur CAL dans le lecteur. Les autres gestes utilisent la mise à l’échelle de la trace d’origine. Ce contrôle conserve le défaut structurel du panneau de taille. Le passage A0 → A1 modifie à la fois la découpe, la forme et la réponse. A1 → A2 puis A2 → B ne modifient que les réponses des pointes.

## 5. Métrologie et limites

[lecteur.py](lecteur.py) utilise l’environnement Web installé, le lanceur de recette de Jade et une adresse de boucle locale éphémère. [rejeu.js](rejeu.js) fixe une horloge par trace. Le premier pas est égal au premier intervalle. Les paramètres du modèle sont réinitialisés avant chaque pose et les particules physiques sont conservées sur toute la série. La coiffure vaut 0. Les entrées sont contrôlées avant simulation. Chaque nouvelle série crée un système physique neuf. La boucle ne sollicite ni micro ni caméra.

[traces.py](traces.py) conserve localement les entrées, les paramètres après physique et les écarts entre cas. On rejoue CAL, TEST et IDLE à 60 et 30 Hz, extrémités comprises. Pour RAF, 91 intervalles de la fonction d’affichage locale sont répétés sur TEST. Pour PAUSE, on joint les instants 3,20 et 3,6667 de TEST en omettant les instants intermédiaires. Le solveur reçoit le pas entier. Ce test n’émule ni un changement d’application mobile ni le redémarrage du moteur.

[mesures.py](mesures.py) relit les paramètres dans le Core natif installé. Au neutre, on associe chaque cible au sommet de grille le plus proche. Les indices sont figés pour toute la trace. Les deux repères de maille coïncident à moins de 0,001 px entre modèles. Les pointes ont été remaillées et leurs sommets voisins diffèrent de quelques pixels entre A0 et le nouveau rig. A1, A2 et B utilisent les mêmes indices.

Pour soustraire l’effet du parent, on rejoue la pose à l’identique en annulant le canal textile de l’ancien modèle, ou les trois nouvelles sorties du nouveau modèle. Tous les autres paramètres sont conservés. Si $P$ est la position observée et $P_0$ la position de ce témoin, $D=P-P_0$. Le maximum de $\|D\|_2$ est une excursion depuis le parent. Le centile horizontal est celui de $|D_x|$. L’écart différentiel entre pointes est le maximum de $|D_{x,G}-D_{x,D}|$. La distance entre leurs centres projetés ne démontre pas l’absence de collision des contours. Le retour stable est le premier instant après lequel toutes les commandes du cas restent dans ±0,02 jusqu’à la fin de la trace. Ces mesures portent sur des repères locaux et des instants discrets.

## 6. Film et validation croisée

[film.py](film.py) et [film.js](film.js) soumettent les paramètres enregistrés au vrai MOC3, au Core Web et à WebGL. Un repère de manche est comparé aux positions indépendantes de la DLL à chaque rendu, tolérance 0,1 px. Les variantes alternent sur un seul MOC3 de recherche avec toutes les valeurs réécrites. La caméra suit le même point de référence pour tous les plans stabilisés. L’image et les vêtements ne subissent aucun recalage distinct par variante. Le mouvement est lu à 60 Hz et le film montre une image sur deux à vitesse réelle, toutes les images à demi-vitesse. Les repères et échelles par plan sont dans la constante `SCENES`.

[recette.py](recette.py) ouvre ensuite les trois manifestes par URL directe dans trois sessions neuves, sans remplacement manuel de l’objet physique chargé par le lecteur. Les textures doivent être valides et les valeurs de toute la trajectoire TEST à 60 Hz doivent coïncider avec celles du film. Cette seconde voie évite de confondre une bonne mise en scène hors ligne avec un paquet de modèle lisible.

Le contrôle visuel couvre des images ciblées, dont les deux poignets et les moments d’écart maximal. Le décodage intégral, le contrôle de synchronisation et la vérification des curseurs ne mesurent aucune préférence humaine.
