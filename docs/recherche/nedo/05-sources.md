# 5. Bibliographie commentée et traçabilité

[Sommaire](README.md) · [Analyse de NeDO](01-nedo.md) · [Diagnostic](02-jade.md) · [Expériences](03-experiences.md) · [Protocole](04-protocole.md)

## Méthode de recherche

Revue ciblée arrêtée au 21 décembre 2026. Recherches par nom de méthode et affiliation, puis par problème de transfert. Les termes utiles comprennent *Neural Deformable Optimizer*, *Dalian*, *cloth learned iterative solver*, *divide and truncate*, *rig-space physics*, *performed 2D animation secondary motion*, *subspace clothing*, *complementary dynamics*, *Cubism physics*, *VTube Studio parameter injection*. Les méthodes comparées couvrent l’optimisation, le mouvement réduit, le passage du dessin au volume et les lecteurs cibles.

Priorité aux PDF des auteurs, pages de laboratoires, dépôts et tickets des mainteneurs et documentations des lecteurs. Les annonces, vidéos et démos seules ne servent pas à quantifier un gain. Cette revue narrative n’est ni une méta-analyse ni un recensement exhaustif. Les publications n’emploient pas un jeu d’essai, une qualité de référence ou un matériel commun. Aucun classement de vitesse entre travaux hétérogènes.

## NeDO et l’écosystème logiciel

- **Zhou, Zhou, Cao, Macklin et Chen, 2026.** [Neural Deformable Optimizer](https://ankachan.github.io/Projects/NeDO/) · [PDF des auteurs](https://ankachan.github.io/files/nedo.pdf) · [autre accès au manuscrit](https://zhoujingyu.com/nedo.pdf#page=1). Les équations 1 à 12 motivent l’expérience. Les figures 24, 29 et 32 et les tables 1 à 4 étayent les affirmations de précision, coût et limites. Les performances n’ont pas été reproduites ici.
- **Chen, Hsu, Ayman et Macklin, 2026.** [Divide and Truncate](https://ankachan.github.io/Projects/DAT/). La faisabilité géométrique est un problème distinct du prédicteur de déplacement. Cette brique suppose des primitives et une configuration initiale cohérentes.
- **Chen, Liu, Yang et Yuksel, 2024.** [Vertex Block Descent](https://graphics.cs.utah.edu/research/projects/vbd/). Témoin itératif par blocs de sommets pour Euler implicite. Pertinent en 3D à budget de temps borné. À distinguer du Jacobi scalaire de notre expérience.
- **Implémentation autonome**, [révision 7fdfb8c](https://github.com/zhojyu/nedo/tree/7fdfb8c074c44d8257089f992e37cb431ed58933). [Caractéristiques du réseau](https://github.com/zhojyu/nedo/blob/7fdfb8c074c44d8257089f992e37cb431ed58933/nedo/nn/network.py#L25-L151), [préconditions de calcul](https://github.com/zhojyu/nedo/blob/7fdfb8c074c44d8257089f992e37cb431ed58933/nedo/config.py#L100-L103), [Two layers](https://github.com/zhojyu/nedo/blob/7fdfb8c074c44d8257089f992e37cb431ed58933/examples/configs/two-layers.yaml) et [Breakdancing](https://github.com/zhojyu/nedo/blob/7fdfb8c074c44d8257089f992e37cb431ed58933/examples/configs/breakdancing.yaml). Le dépôt fournit l’entraînement. Les configurations et temps de cette livraison doivent être identifiés à part.
- **Reproduction et droits.** [Retour sur la dérive au repos](https://github.com/zhojyu/nedo/issues/1#issuecomment-7460848515), [discussion sur les figures 24 et 29](https://github.com/zhojyu/nedo/issues/4), [précisions sur le poids du 5 décembre et les exemples](https://github.com/zhojyu/nedo/issues/3#issuecomment-7509725111), [AMASS](https://amass.is.tue.mpg.de/license.html) et [SMPL](https://smpl.is.tue.mpg.de/modellicense.html). Les commentaires renseignent l’intention des auteurs. Les textes de licence et les autorisations s’appliquent aux ressources identifiées.
- **Intégrations.** [Newton-Neural PR 8](https://github.com/newton-physics/newton-neural/pull/8), [état examiné](https://github.com/newton-physics/newton-neural/tree/a0099d8d2faeb7fc177c76e8a40367f9f275c210/newton_neural/_src/nedo), [NeDO-Web-Sim tiers](https://github.com/scottstts/NeDO-Web-Sim/tree/574f9d99c3f1283480f7e383a054dbe2345ba957). Ni la branche de développement ni la démonstration Web ne sont des dépendances du Lab.

Les métadonnées des archives de poids ont été inspectées sans exécuter les modèles. Pour distinguer les fichiers examinés, voici leurs empreintes SHA-256. Elles identifient les versions, sans établir une autorisation de réutilisation.

| Distribution | Fichier | SHA-256 |
|---|---|---|
| Autonome | `2026-12-05.pt` | `2be06733c735120e89ad008b1a79e216290a3026db9b83d5cb6389e06b3c498f` |
| Autonome | `2026-12-08.pt` | `5df65e05d5b5f9247aa3b35abc78bd22505d395375afcaa14f8263476f85762a` |
| Newton-Neural | `nedo_deformable.pt` | `996f533c008d34505de1a81e0e2b02581ab55c5fdf078156def78f7103ef2e2d` |

## Travaux qui changent le choix pour Jade

| Référence primaire | Apport | Limite de la transposition |
|---|---|---|
| Willett et al., UIST 2017, [Secondary Motion for Performed 2D Animation](https://pixl.cs.princeton.edu/gfx/pubs/Willett_2017_SMF/index.php), [fig. 1](https://pixl.cs.princeton.edu/pubs/Willett_2017_SMF/paper.pdf#page=1) | Éléments physiques simples sur illustration en couches, robe et tutu, contrôle en direct. Précédent le plus proche du pilote. | La liaison entre calques et rig Cubism est à construire. |
| Hahn et al., 2012, [Rig-Space Physics](https://studios.disneyresearch.com/2012/08/05/rig-space-physics/) et [formulation efficace, 2013](https://cgl.ethz.ch/publications/papers/paperHahn13.php) | Simuler dans les degrés de liberté d’animation, produire des courbes éditables, réutiliser une linéarisation. | Une commande absente du rig ne peut pas être retrouvée par optimisation. |
| Zhang et al., 2020, [Complementary Dynamics](https://www.dgp.toronto.edu/projects/complementary-dynamics/) et Benchekroun et al., 2023, [Fast Complementary Dynamics via Skinning Eigenmodes](https://arxiv.org/abs/2303.11886) | Préserver le mouvement principal et réserver une base aux effets secondaires. | Une base empirique 2D n’hérite pas automatiquement des propriétés du modèle 3D. |
| Hahn et al., 2014, [Subspace Clothing Simulation Using Adaptive Bases](https://studios.disneyresearch.com/2014/07/27/subspace-clothing-simulation-using-adaptive-bases/) | Séparer la pose et les écarts du vêtement, adapter la base à la pose. | Coût de fabrication et raccord entre bases à comparer à une base fixe. |
| Jain et al., 2010, [Augmenting Hand Animation with Three-Dimensional Secondary Motion](https://la.disneyresearch.com/publication/augmenting-hand-animation-with-three-dimensional-secondary-motion/) | Volumes pilotés par le dessin, contacts et jupe simulée. | Profondeur et correspondances guidées par l’artiste. Il faut encore exporter dans le rig. |
| Rivers et al., 2010, [2.5D Cartoon Models](https://dspace.mit.edu/entities/publication/5f707aa6-c1ee-4d0b-aa5e-06916c13a971) et Dvorožňák et al., 2020, [Monster Mash](https://doi.org/10.1145/3414685.3417805) | Vues dessinées ou volumes suggérés par le contour et l’ordre des couches. | Plusieurs géométries restent compatibles avec la même illustration. |
| Igarashi et al., 2005, [As-Rigid-As-Possible Shape Manipulation](https://www.dgp.toronto.edu/`tomer/store/papers/rigid2005.pdf) | Maintenir localement la forme des motifs sur un dessin triangulé. | La déformation spatiale seule ne produit pas d’inertie. |
| Macklin, Müller et Chentanez, 2016, [XPBD](https://mmacklin.com/xpbd.pdf) | Souplesse des contraintes, multiplicateurs accumulés, réduction de la dépendance au pas. | Convergence et amortissement à vérifier au budget retenu. |
| Bouaziz et al., 2014, [Projective Dynamics](https://www.tiantianliu.cn/papers/bouaziz14projective/bouaziz14projective.html) | Projections locales et système global réutilisable quand sa matrice est constante. | Matériaux et contacts doivent se prêter à cette formulation. |
| Li et al., 2021, [C-IPC](https://ipc-sim.github.io/C-IPC/) | Contacts robustes avec épaisseur, friction et limites d’étirement. | Référence coûteuse pour géométrie explicite. Le chevauchement de calques 2D peut être intentionnel. |
| Holden et al., 2019, [Subspace Neural Physics](https://static-wordpress.akamaized.net/montreal.ubisoft.com/wp-content/uploads/2019/08/27140237/deep-cloth-paper.pdf#page=3) | Apprendre directement une évolution réduite. | Données de référence et dérive temporelle à contrôler. |
| Grigorev et al., CVPR 2023, [HOOD](https://openaccess.thecvf.com/content/CVPR2023/papers/Grigorev_HOOD_Hierarchical_Graphs_for_Generalized_Modelling_of_Clothing_Dynamics_CVPR_2023_paper.pdf#page=1) | Dynamique vestimentaire 3D apprise par graphes hiérarchiques. | Le prédicteur temporel remplit un rôle différent de l’optimiseur interne de NeDO. |

## Interfaces et preuves locales

- Live2D, [paramètres](https://docs.live2d.com/en/cubism-sdk-manual/parameters/), [physique](https://docs.live2d.com/en/cubism-sdk-manual/physics/), [ordre d’utilisation du framework Web](https://docs.live2d.com/en/cubism-sdk-manual/use-framework-web/) et [formes additives](https://docs.live2d.com/en/cubism-editor-manual/blend-shape/). L’implémentation réelle de Jade détermine quelles écritures arrivent avant chaque mise à jour.
- DenchiSoft, [API publique VTube Studio](https://github.com/DenchiSoft/VTubeStudio), sections sur `InjectParameterDataRequest`, `GetCurrentModelPhysicsRequest` et `SetCurrentModelPhysicsRequest`. Les contraintes rapportées concernent cette interface documentée.
- [Diagnostic par fichier et par révision](02-jade.md), [protocole numérique et limites de reproduction](03-experiences.md), [historique de fabrication du Lab](../../auto-clothing/05-ATELIER-TENUES.md). Les mesures locales sont celles de cette étude, sauf l’étendue de commande Web signalée comme relevé antérieur. Les deux scripts, leurs résultats et les hypothèses sont archivés ici. Aucune archive de modèle, trace utilisateur ou ressource propriétaire n’est jointe.
