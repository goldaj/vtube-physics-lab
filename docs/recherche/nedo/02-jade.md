# 2. Diagnostic du gilet de Jade v57

[Sommaire](README.md) · [Sonde L1](sonde.py) · [Mesures](sonde.json) · [Expériences](03-experiences.md)

Le gilet d’hiver est le cas de travail. Il permet de comparer un tricot ample et un ruban plus léger sur une même animation. L’analyse quantifiée porte sur le modèle de diffusion publique v57. Aucun accès à une texture privée n’est nécessaire. Les propositions concernant les autres pièces sont des hypothèses.

## Chaîne observée

Références gelées au commit [Jade 385dfeb](https://github.com/goldaj/jade-vtuber/tree/385dfeb7f486a654b42c6b4732ab97a162614002) et au [Lab 7268b20](https://github.com/goldaj/vtube-physics-lab/tree/7268b208bd7ed492362365a85b76e7304318f2ee). Les liens relatifs au Lab pointent vers les fichiers de travail.

1. Le [patron du ruban](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/jade-modeling/assets/live2d/r21_professional_art/working_v005/tenues/patron.json#L3222-L3278) prévoit un débattement de $(11,-0{,}8)$ pixels de canevas. Les [deux pans de maille](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/jade-modeling/assets/live2d/r21_professional_art/working_v005/tenues/patron.json#L3790-L3835) utilisent $(13,1{,}8)$ et $(13,-1{,}8)$. Le donneur de buste leur apporte le mouvement principal. Les trois zones empruntent `ParamJadeSkirtSway`.
2. [rig.py](../../../tools/wardrobe/rig.py#L171-L258) pondère les déplacements spatialement, construit trois formes de balancement et ajoute le sélecteur discret. [quality.py](../../../tools/wardrobe/quality.py#L220-L247) force la commande aux extrêmes, vérifie le déplacement et recherche les triangles retournés. Les [poses d’appui](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/jade-modeling/assets/live2d/r21_professional_art/working_v005/tenues/patron.json#L3933-L3957) imposent +0,87 et −0,93. Ce contrôle statique vérifie que le tissu **peut** bouger.
3. En lecture, [PhysicsR21SkirtHem](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/jade-modeling/assets/live2d/r21_professional_art/livraison/Jade_r21_v45_1/Jade_r21_v45/Jade_r21_v45.physics3.json#L1349-L1429) utilise les entrées `ParamJadeWeightShift`, `ParamBodyAngleZ` et `ParamBodyAngleX` avec des poids de 78, 17 et 5. Après normalisation, un segment mobile de rayon 8, mobilité 0,58, retard 0,81 et accélération 1,6 fournit une sortie angulaire à l’échelle 0,48. Ces coefficients ne donnent pas directement une amplitude en pixels. Le fichier ne fixe pas `Meta.Fps`.
4. Le [manifeste actif](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/jade-modeling/assets/live2d/r21_professional_art/livraison/Jade_r21_v45_1/Jade_r21_v45/Jade_r21_mobile.model3.json) est sélectionné depuis [avatar_r21.py](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/src/jade_runtime/avatar_r21.py#L14), y compris pour le [lecteur PC](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/src/jade_runtime/avatar_renderer.py#L106-L119). Compter les fichiers réellement référencés change l’interprétation du répertoire.

| Manifeste du dépôt Jade | Fichiers de mouvement distincts | Durée nominale cumulée | WeightShift | BodyAngleZ | BodyAngleX | SkirtSway |
|---|---:|---:|---:|---:|---:|---:|
| Mobile v57, reproduit par la sonde | 21 | 68,58 s | 1 | 0 | 0 | 0 |
| [Classique v45](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/jade-modeling/assets/live2d/r21_professional_art/livraison/Jade_r21_v45_1/Jade_r21_v45/Jade_r21_v45.model3.json), témoin historique | 19 | 105,89 s | 19 | 3 | 12 | 0 |

Les quatre dernières colonnes comptent les fichiers contenant la courbe, indépendamment de son amplitude. Pour le mobile, seul le repos de 36 secondes porte une des trois entrées. Les 20 variantes expressives peuvent encore agir via un mélange avec le repos, le suivi ou des commandes programmatiques. Aucun de ces fichiers ne fournit de positions de tissu de référence. Un paquet VTS préparé séparément doit être inspecté à son tour.

### Le moment d’application compte

- Sur [Android](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/android/jade/src/fr/goldaj/jade/Avatar.java#L515-L581), la physique à la ligne 543 suit la secousse et précède certaines contributions de balancement et de posture. Le choix de tenue précède la mise à jour finale du modèle. Une modification ajoutée après la physique ne peut pas l’exciter rétroactivement sur cette image.
- Sur le [Web](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/src/jade_runtime/mobile_web/avatar.js#L895-L906), une [inclinaison volontaire](https://github.com/goldaj/jade-vtuber/blob/385dfeb7f486a654b42c6b4732ab97a162614002/src/jade_runtime/mobile_web/avatar.js#L423-L435) peut être ajoutée tardivement. Une mesure du corps visible après cette addition surestime potentiellement l’entrée reçue par le tissu. Journaliser les deux instants avant de changer l’ordre, qui concerne aussi les cheveux et les bras.
- Dans [VTube Studio](https://github.com/DenchiSoft/VTubeStudio), relever les réglages effectifs du modèle, la cadence, l’option Legacy et la puissance des groupes. L’API publique documente des entrées à mapper via `InjectParameterDataRequest` et des surcharges temporaires de force et de vent, de 0,5 à 5 s, via `SetCurrentModelPhysicsRequest`. Aucune commande documentée dans cette API ne remplace le maillage complet à chaque image. Un plugin devrait conserver son autorisation, rafraîchir ses entrées et libérer le contrôle proprement. Une sortie physique native évite cette dépendance.

## Expérience réelle L1, géométrie seule

[sonde.py](sonde.py) lit le MOC3 du manifeste via [core_review.py](../../../tools/wardrobe/core_review.py). Elle force `ParamJadeOutfit=3`, remet les autres paramètres à leur défaut et balaie $u=$ `ParamJadeSkirtSway` de −1 à +1 par pas de 0,125. Elle observe les sommets après la mise à jour de Cubism Core. Aucune physique temporelle n’est exécutée par cette sonde.

Pour chaque sommet, on mesure $d_i=[x_i(1)-x_i(-1)]/2$ et l’écart maximal à $x_i(0)+u d_i$. On empile dans une matrice les 17 vecteurs de déplacement concaténés de la maille et du ruban, relativement au neutre. Un calcul en double précision sur les sorties du Core donne $\sigma_2/\sigma_1=2,116\times10^{-5}$. L’écart à la droite reste sous 0,0005 pixel. À cette précision, l’espace observé n’a qu’une direction utile. Le rang linéaire et le nombre de commandes seraient deux notions différentes sur une courbe non linéaire.

| Panneau | Sommets | Gain maximal par unité de $u$ | Erreur linéaire max. | Course estimée sur l’extrait, canevas | À 1 240 px de hauteur de toile |
|---|---:|---:|---:|---:|---:|
| Maille | 1 465 | 13,12403 px | 0,000489 px | 0,14699 px | 0,03645 px |
| Ruban | 787 | 11,02912 px | 0,000483 px | 0,12353 px | 0,03063 px |

Les dix autres panneaux d’hiver visibles restent sous 0,01 pixel de déplacement dans cette manipulation isolée. Avec les parents fixes, le ruban ne peut pas continuer à osciller indépendamment quand les deux pans ont retrouvé le neutre. Une meilleure résolution temporelle ne crée pas ce degré de liberté.

### Ce que représente la colonne de droite

Le relevé local antérieur `Extrait-Web.json` de la recette Jade v57 couvre 144 images, 720 × 1 280, six secondes à 24 Hz réguliers, avec curiosité, regard, repos et hochement de tête. Son résumé donne des étendues de 0,4511 pour WeightShift, 0,17 pour ArmFollow et **0,0112 pour SkirtSway**. Ce sont des maxima moins minima au point d’observation Web. Les signaux complets et la vidéo restent privés. Ces trois plages ne permettent ni corrélation ni estimation d’un retard. L’échantillon ne couvre même pas un cycle complet de repos.

Le Core indique une toile de 3 840 × 5 000. L’étendue de commande occupe $0,0112/2=0,56$ % de la plage nominale. Pour une hauteur de toile affichée $H$ choisie à titre d’illustration,

$$
D_\text{écran}\simeq \max_i\|d_i\|\times(\max u-\min u)\times H/5000 .
$$

Le calcul emploie $H=1240$ et un parent neutre. La course complète de −1 à +1 donnerait environ 6,51 px de maille et 5,47 px de ruban à cette échelle. La valeur de 0,03645 px isole **uniquement la contribution de ce canal**. Elle n’est ni un suivi des pixels rendus ni le déplacement total du gilet. Le cadrage, les déformateurs parents, le filtrage, le zoom et la cadence réels en changent la perception. Ne pas multiplier arbitrairement la puissance par l’inverse de 0,56 %. Un geste vif pourrait saturer et une autre tenue partage la sortie.

## Incidences sur les outils

| Élément | Limite observée | Action si la piste est retenue |
|---|---|---|
| [rig_grid](../../../tools/wardrobe/rig.py#L192-L258) | Un seul donneur au repos pour le mouvement ajouté, morph targets refusées. Pour quatre états et trois clés par axe, une grille complète coûte $4\cdot3^k$ formes, donc 12, 36, 108 sur un même maillage. | Conserver un axe par maillage existant. Maille et ruban distincts permettent deux sorties indépendantes sans croiser leurs grilles. Étudier les [Blend Shapes](https://docs.live2d.com/en/cubism-editor-manual/blend-shape/) seulement si un maillage requiert plusieurs corrections additives et que toute la chaîne les préserve. |
| [runtime_pack.py](../../../tools/wardrobe/runtime_pack.py#L103-L128) | L’assemblage garde les références de base et remplace MOC, CDI et page supplémentaire. Une nouvelle physique de l’export ne se propage pas automatiquement. | Prévoir une option explicite pour une physique versionnée, vérifier ses destinations, l’absence de doubles écritures et les groupes conservés, puis relire la référence livrée. |
| [quality.py](../../../tools/wardrobe/quality.py#L220-L247) | Aire et course forcée valident la construction. | Mesurer en plus la course naturelle, le retard, le retour au repos, la saturation et les raccords sur la même séquence. |
| [Banc actuel](../../../src/garment-benchmark.mjs) et [physique](../../../src/physics.mjs) | Petit cas synthétique, échantillonnage par défaut de 200 ms, durée limitée à 15 s et entrées simplifiées. | Ajouter un lecteur de traces horodatées indépendant pour les cycles de 36 s et le rythme irrégulier. Conserver le banc comme témoin L0. |

La [documentation Cubism sur les paramètres](https://docs.live2d.com/en/cubism-sdk-manual/parameters/) et [la physique](https://docs.live2d.com/en/cubism-sdk-manual/physics/) motive une cible commune aux lecteurs. Les courbes ou sorties physiques pilotent des déformations préparées dans le modèle. La fréquence d’évaluation et la séquence réelle des écritures restent des objets de mesure.
