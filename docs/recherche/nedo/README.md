# Peut-on employer NeDO pour les vêtements Live2D de Jade ?

**Étude de faisabilité du 21 décembre 2026 · VTube Physics Lab · Jade v57**

**Suite expérimentale du même jour.** Le [pilote du gilet v57](../../../experiments/hiver-v57/README.md) met en œuvre la comparaison A0, A1 et A2, avec une troisième proposition exploratoire pour les deux pointes du lien. Dans ce film, B désigne les brins. La voie B du document de faisabilité étudie la géométrie à commandes constantes. La [mesure sur les arêtes](../../../experiments/hiver-v57/resultats.md) en est une première étape hors ligne. Cette page conserve les conclusions d’origine.

**Oui, surtout comme source de méthodes pour préparer les mouvements.** Le premier essai recommandé consiste à donner au ruban une inertie indépendante des pans du gilet dans Cubism. Le solveur 3D complet deviendrait utile comme référence hors ligne si des plis ou des contacts difficiles résistent à une simulation plus simple. Aucune modification du modèle, du lecteur ou des tenues dans ce lot.

## Les trois résultats qui orientent la décision

| Preuve | Résultat | Ce qu’on peut décider |
|---|---|---|
| [Jade v57, mesure native L1](02-jade.md) | Les 2 252 sommets de la maille et du ruban suivent une seule direction de mouvement secondaire à parent fixe. Dans un extrait Web de six secondes, la commande parcourt 0,56 % de sa plage. | Mesurer l’excitation réelle et permettre un déphasage avant de changer de solveur. |
| [Expérience numérique L0](03-experiences.md) | Sur trois bandes synthétiques, à six itérations, le filtre appris donne 0,28 % d’erreur de trajectoire. En quadruplant la raideur, elle passe à 54,99 %, puis à 0,73 % après recalibrage. Une base déterministe de six modes reste sous 0,03 % sur ces deux cas. | Comparer d’abord des modèles réduits par matière et vérifier leur comportement sur des gestes réservés. Ces chiffres ne prédisent aucune amélioration visuelle chiffrée sur Jade. |
| [Littérature et logiciels](01-nedo.md) | Le [Neural Deformable Optimizer de Dalian et NVIDIA](https://ankachan.github.io/Projects/NeDO/) résout une dynamique 3D fournie. Le débit publié concerne la simulation sur RTX 4090. L’auteur [recommande de réserver les poids du 5 décembre et les exemples à la recherche non commerciale](https://github.com/zhojyu/nedo/issues/3#issuecomment-7509725111). | Garder les formes et paramètres natifs en lecture. Évaluer une référence 3D avec des ressources autorisées seulement si elle change la qualité visible. |

À 1 240 pixels de hauteur pour le canevas, la contribution estimée du canal seul sur cet extrait atteint environ **0,036 px pour le gilet et 0,031 px pour le ruban**. Le modèle complet bouge aussi avec le buste et les bras. La mesure ne donne ni l’amplitude totale à l’écran, ni une mesure sur téléphone.

## Parcours de lecture

1. [Méthode NeDO et analyse critique](01-nedo.md) · physique, apprentissage, collisions, performances, écarts entre implémentations et licences.
2. [Diagnostic de Jade](02-jade.md) · patron, mouvements actifs, ordre des calculs, MOC3 et chaîne d’export.
3. [Expériences et reproduction](03-experiences.md) · hypothèses, équations, témoins, erreurs et limites. [Code synthétique](experience.py) · [résultats](experience.json) · [sonde native](sonde.py) · [mesures](sonde.json).
4. [Architecture et expérience à conduire](04-protocole.md) · réglage natif, simulation réduite, proxy 3D, critères d’arrêt et perception.
5. [Bibliographie commentée](05-sources.md) · références primaires et versions examinées.

## Prochain choix

Comparer sur les mêmes gestes enregistrés **A0** (gilet actuel), **A1** (entrée ou gain corrigé) et **A2** (même entrée, réponses distinctes du tricot et du ruban). Si A1 suffit, conserver la solution simple. Si A2 est préféré mais que la silhouette manque encore de souplesse, essayer la simulation réduite et reprojeter dans le rig. L’évaluation en session VTube Studio, sur téléphone et l’appréciation de Jade en mouvement restent ouvertes. L’essai sur un autre humanoïde demeure reporté.

Les programmes d’étude ne sont pas inclus dans le lecteur ni dans le flux normal de fabrication. Leur exécution ne requiert aucun modèle neuronal distribué par un tiers.
