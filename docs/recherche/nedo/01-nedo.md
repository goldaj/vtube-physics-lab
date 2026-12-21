# 1. Ce que calcule NeDO

[Sommaire](README.md) · [Jade v57](02-jade.md) · [Expériences](03-experiences.md) · [Méthode proposée](04-protocole.md) · [Bibliographie et périmètre](05-sources.md)

## Objet et statut de la preuve

Jingyu Zhou, Chenyang Zhou, Junjie Cao, Miles Macklin et Anka He Chen présentent en 2026 **Neural Deformable Optimizer**, ou NeDO. Les trois premiers auteurs sont à la Dalian University of Technology, les deux derniers chez NVIDIA. Le [site des auteurs](https://ankachan.github.io/Projects/NeDO/) propose une citation de type `misc`. Le texte étudié est leur [manuscrit de 22 pages](https://ankachan.github.io/files/nedo.pdf). Aucune hypothèse de validation indépendante par des pairs ne fonde la décision.

La question résolue est la suivante. Étant donnés une surface discrète, un état de repos, des masses, des vitesses, des lois d’effort et un environnement de contact, comment trouver rapidement une nouvelle configuration à chaque pas ? Le réseau propose une **correction numérique**. L’utilisateur du solveur doit encore déterminer le patron, les coutures, les attaches, la matière, les mouvements, les profondeurs et le rendu. Un changement de texture, un raccord dessiné trop court ou une ombre incrustée demandent d’autres interventions.

## Du mouvement à une suite de minimisations

Le [§3, équations 1 à 12](https://ankachan.github.io/files/nedo.pdf#page=3) emploie Euler implicite. En notant $X$ les positions, $M$ la matrice des masses, $V$ les vitesses, $h$ le pas et $a_g$ la gravité, on peut écrire le problème à un facteur constant près

$$
Y=X_t+hV_t+h^2 a_g,\qquad
G(X)=\frac{1}{2h^2}\|X-Y\|_M^2+E(X),\qquad
X_{t+h}\approx\arg\min_X G(X).
$$

- Le premier terme retient l’inertie. La position de départ de l’optimisation peut différer de la prédiction libre $Y$.
- Les termes de membrane et de flexion résistent à l’étirement, au cisaillement et au changement d’angle entre triangles adjacents. La membrane utilise une variante néo-hookéenne stable. Les paramètres et l’échelle géométrique sont déterminants.
- Le contact entre sommet et triangle ou entre arêtes ajoute une pénalité cubique dans la zone d’activation. Le frottement régularise une loi de Coulomb. Les effets d’une variation de frottement se voient sur le châle de la figure 6. Un changement de solveur ne détermine pas ce coefficient.
- On cherche une bonne solution locale sous budget d’itérations. Diminuer le résidu $\|\nabla G\|$ mesure la stationnarité de ce modèle. Ni l’exactitude des matériaux ni la fidélité au dessin de Jade ne se déduisent de cette quantité.

### Une itération apprise

1. Calculer le gradient physique courant. Pour chaque sommet, réunir ce gradient, les $k$ gradients précédents et les $k$ déplacements précédemment **appliqués**. Avec $k=3$ et trois coordonnées, cela représente 21 composantes vectorisées. Les gradients sont normalisés par la moyenne quadratique du gradient courant sur la maille entière. Les déplacements utilisent l’échelle précédente.
2. Encoder localement, moyenner les représentations des sommets voisins reliés par une arête, puis appliquer le bloc résiduel. Cette communication topologique est distincte du voisinage spatial de collision. Les efforts de contact font déjà partie du gradient.
3. Une tête prédit un vecteur de direction $d_i$ par sommet. Une autre agrège les sommets et ajuste le pas positif $s_k=s_{k-1}\exp(\ell_k)$. La proposition vaut $\Delta X_i=s_k d_i$. Dans le texte, l’échelle initiale vaut $10^{-4}$ et les historiques commencent à zéro, puis traversent les pas de temps. Plusieurs objets peuvent garder des échelles distinctes tout en partageant les interactions.
4. Filtrer la proposition pour respecter les contacts, conserver le déplacement réellement effectué et recommencer. Un changement brutal de tenue justifierait de remettre l’historique concerné au repos.

Le réseau ne reçoit pas la Hessienne. L’analyse du [§5, figures 28–29 et table 3](https://ankachan.github.io/files/nedo.pdf#page=12) est compatible avec un préconditionnement appris, un choix adaptatif de longueur de pas et une mémoire des directions précédentes. Les auteurs observent un avantage sur les modes souples du problème testé. Leur interprétation ne constitue pas un théorème de convergence sur d’autres énergies.

### Pourquoi les collisions exigent un traitement séparé

Une pénalité finie laisse mathématiquement possible une traversée. [Divide and Truncate, Chen et al.](https://ankachan.github.io/Projects/DAT/) construit des régions de déplacement admissibles et tronque les mouvements dangereux à partir d’un état valide. NeDO applique cette logique à l’initialisation et aux mises à jour. La détection des paires et l’absence initiale d’intersection sont essentielles. Pendant l’apprentissage, la troncature est désactivée. Le texte reconnaît le problème des forces de contact sur des couches déjà croisées.

Le [§6](https://ankachan.github.io/files/nedo.pdf#page=14) précise que la résolution couplée peut écarter le corps de la pose imposée. Sur Jade, déplacer l’épaule pour sauver une manche dégraderait les raccords du personnage. Nous proposons de garder la pose autoritaire, réduire le mouvement du tissu et revenir à la dernière forme valide en cas de conflit. Les superpositions destinées à masquer une couture sont autorisées en projection.

## Résultats publiés et portée

L’entraînement minimise le potentiel après une mise à jour sur un ensemble d’états échantillonnés. Il ne requiert pas de trajectoires de tissu cibles. Les auteurs utilisent néanmoins **15 vêtements monocouches et 56 séquences corporelles**. Le modèle annoncé compte 113 574 paramètres et 96 canaux internes. Le papier rapporte 500 000 étapes, 98 minutes sur RTX 4090, PyTorch et Warp, calcul neuronal FP16, état de simulation FP32 et accélérations CUDA. Voir [§§3.3–4 et annexe](https://ankachan.github.io/files/nedo.pdf#page=17).

| Scène du papier | Sommets / triangles | Itérations par pas | Moyenne / max. par pas | Débit effectif publié |
|---|---:|---:|---:|---:|
| Two layers | 23,1 k / 45,4 k | 5 | 3,08 / 4,74 ms | 64,98 i/s |
| Two layers | idem | 20 | 7,04 / 10,81 ms | 28,40 i/s |
| Breakdancing | 14,0 k / 27,4 k | 5 | 4,80 / 70,93 ms | échec |
| Breakdancing | idem | 20 | 9,28 / 17,22 ms | 21,55 i/s |

Données des [tables 1](https://ankachan.github.io/files/nedo.pdf#page=9) et [4](https://ankachan.github.io/files/nedo.pdf#page=18). Le pas de ces scènes vaut 1/300 s. Une image nominale à 60 Hz en requiert cinq. À 3,08 ms par pas, cela fait environ 15,4 ms de **simulation** par image, soit environ 65 images simulées par seconde. Les chiffres arrondis expliquent le petit écart. Cela laisse environ 1,3 ms sur 16,67 ms en série pour tout le reste. Le maximum d’un pas ne donne pas le p95 d’une image. La capture, le rendu, la voix et l’application Jade ne sont pas inclus. Les séquences menées à terme sont rapportées sans intersection dans le comparatif. Le cas échoué interdit d’extrapoler cette observation à tout mouvement.

Trois résultats aident au choix industriel.

- **Comparaison à temps égal.** Le [§4.4, figure 24](https://ankachan.github.io/files/nedo.pdf#page=10) rapporte sur les cas étudiés un résidu inférieur d’environ deux ordres de grandeur à VBD et quatre à Newton-CG. Toute traduction de ces facteurs en vitesse d’affichage ou en réalisme perçu serait infondée.
- **Ablations.** Dans la [table 2](https://ankachan.github.io/files/nedo.pdf#page=11), le rapport de gradient final sur initial passe de 0,634 en une seule prédiction à 0,046 pour la référence itérative, 0,056 sans échange entre voisins et 0,044 avec trois pas d’historique. La référence de cette table utilise un seul pas d’historique. Sans historique, l’entraînement échoue dans leur configuration. Une mémoire courte mérite donc un essai avant un réseau profond.
- **Coût global.** À dix itérations sur Two layers, la [figure 32](https://ankachan.github.io/files/nedo.pdf#page=18) attribue 53,5 % du temps à la détection, 11,4 % à DAT et 15,8 % au réseau. Même en supprimant tout le temps du réseau et en gardant les autres coûts constants, le gain théorique plafonnerait à $1/(1-0,158)\approx 1,19$ sur cette scène. Pour Jade, réduire le nombre de contacts et de degrés de liberté est une hypothèse plus prometteuse.

## Quel logiciel pourrait-on employer ?

| Source vérifiée au 21 décembre 2026 | Éléments à reproduire | Conséquence |
|---|---|---|
| [Version autonome 7fdfb8c](https://github.com/zhojyu/nedo/tree/7fdfb8c074c44d8257089f992e37cb431ed58933) | Entraînement disponible, Linux NVIDIA CUDA 12 testé. Le [réseau](https://github.com/zhojyu/nedo/blob/7fdfb8c074c44d8257089f992e37cb431ed58933/nedo/nn/network.py) emploie un historique de longueur 1, neuf entrées et des échelles par groupe. | Bonne base de recherche 3D isolée. Le README corrigé indique 48 min 47 s pour le poids du 5 décembre et environ 9 à 10 Go de mémoire GPU pour l’entraînement. Conserver cette mesure séparée des 98 min du manuscrit. |
| [Newton-Neural, PR 8](https://github.com/newton-physics/newton-neural/pull/8), [tête a0099d8](https://github.com/newton-physics/newton-neural/tree/a0099d8d2faeb7fc177c76e8a40367f9f275c210/newton_neural/_src/nedo) | Brouillon au relevé. Intégration à SolverVBD, historique de longueur 3, entrée logarithmique d’amplitude, 22 entrées, poids distincts. | Ne pas échanger les poids entre implémentations. Figer les dépendances avant comparaison. |
| [Port Web tiers 574f9d9](https://github.com/scottstts/NeDO-Web-Sim/tree/574f9d99c3f1283480f7e383a054dbe2345ba957) | Le rendu WebGL peut coexister avec un calcul interactif WebGPU. | Une démo Three.js ne valide ni le lecteur Web de Jade, ni Android, ni VTube Studio. |

Les [configurations des exemples](https://github.com/zhojyu/nedo/tree/7fdfb8c074c44d8257089f992e37cb431ed58933/examples/configs) divergent aussi. Two layers utilise un rayon de requête de 8 mm contre 7 dans la table 4. Breakdancing utilise 15 itérations avec des options spécifiques de corps et de mains. Les auteurs signalent la [variabilité des exécutions](https://github.com/zhojyu/nedo/issues/4#issuecomment-7533850373) et [l’indisponibilité des scripts du papier](https://github.com/zhojyu/nedo/issues/4#issuecomment-7579833044). Une réplication doit préciser la révision, la scène et tous les paramètres effectivement utilisés.

### Droits et poste de travail

Le [dépôt autonome](https://github.com/zhojyu/nedo/tree/7fdfb8c074c44d8257089f992e37cb431ed58933#license) déclare le code sous Apache 2.0. Dans [sa réponse sur les usages](https://github.com/zhojyu/nedo/issues/3#issuecomment-7509725111), le premier auteur recommande de traiter `2026-12-05.pt` et `nedo-examples.zip` comme réservés à la recherche non commerciale. Il mentionne les mouvements issus d’[AMASS](https://amass.is.tue.mpg.de/license.html) et les corps dérivés de [SMPL](https://smpl.is.tue.mpg.de/modellicense.html). Ce constat ne tranche pas les droits de tous les autres poids. Vérifier séparément leur provenance et leurs conditions avant toute diffusion ou exploitation commerciale. La solution maison peut utiliser des formes procédurales et des données autorisées du projet.

La GTX 1070 locale dispose de 8 Gio sous Windows, sous la mémoire annoncée pour la recette complète d’entraînement. Cela ne démontre ni l’impossibilité d’une inférence réduite ni sa compatibilité. Aucun entraînement CUDA, téléchargement de corpus ou chargement de poids dans Jade pendant cette étude. Si un test 3D devient justifié, commencer en environnement séparé avec la [sphère procédurale](https://github.com/zhojyu/nedo/blob/7fdfb8c074c44d8257089f992e37cb431ed58933/examples/configs/sphere.yaml), des poids autorisés et un relevé de mémoire. La sphère évite les personnages externes, elle ne change pas les conditions des poids.
