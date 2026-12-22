# Temps et jetons par tenue

Le relevé commence une fois le dessin de référence choisi. Il se termine après le contrôle du modèle exporté, avant l’intégration dans l’application.

| Date | Modèle et tenue | Durée | Jetons hors cache | Jetons avec cache | Variation du quota sur 7 jours |
|---|---|---:|---:|---:|---:|
| 20 décembre 2026 | [Jade v57 · Gilet sauge et flanelle](#jade-v57) | 16 min 59 s | 163 490 | 14 104 425 | +1 point affiché |
| 22 décembre 2026 | [Jade v59 · Rose poudré](#jade-v59) | 19 min 51 s | 263 395 | 15 183 622 | +1 point affiché |

## Jade v57

Le 20 décembre 2026, de 21 h 57 min 20 s à 22 h 14 min 19 s UTC, la fabrication a duré **1 019 secondes**. Elle comprend la correction des motifs, la préparation des calques, le patron, les essayages, le rig, la reprise des animations et de la physique, l’export et le contrôle ciblé des rendus natifs. La sélection du concept, l’intégration dans Jade, la compilation, les installations, la vidéo de présentation, la documentation et la diffusion sont hors mesure.

| Compteur du fil sur l’intervalle | Jetons |
|---|---:|
| Entrées lues en cache | 13 940 935 |
| Entrées hors cache | 142 217 |
| Sorties | 21 273 |
| **Entrées hors cache et sorties** | **163 490** |
| **Toutes les entrées et sorties** | **14 104 425** |

Les lectures en cache représentent **98,99 % des entrées**. Le total inclut les relectures du contexte. La variation de quota provient de deux pourcentages entiers affichés pour le compte entier. Elle ne permet pas de déduire le coût exact de la tenue. Le premier relevé de jetons précède le départ d’environ cinq secondes. Le quota final a été relu vingt secondes après l’arrêt, avant l’intégration. Le coût propre aux deux appels d’illustration est inconnu.

### Ce que l’atelier a réutilisé

Le [patron v57](https://github.com/goldaj/jade-vtuber/commit/ca24a7ce3438ed1d10bfcd9ae737d433842bfe93) conserve les 26 pièces antérieures et en ajoute 12. La tenue reprend les bras et le raccord du cou de la v56. Le second des deux essayages a fermé les jours aux épaules et aux hanches. Les 21 mouvements et les 15 groupes de physique du modèle ont été conservés. Le Lab a ajouté le mouvement localisé des pans et du ruban. Le [contrôle automatisé des deux courses](https://github.com/goldaj/vtube-physics-lab/commit/da9b021cf5f96d3d06081185352b49699caf04e5) a été finalisé après le chronométrage.

Cette première observation sert de repère pour les prochaines créations. Sans essai comparable de la même tenue sans le Lab, le gain de temps ou de jetons reste inconnu. Voir le [bilan des raccords](05-ATELIER-TENUES.md#bilan-du-pilote).

## Jade v59

Du 22 décembre 2026 à 09 h 41 min 02 s au même jour à 10 h 00 min 53 s UTC, soit **1 191 secondes**. La sélection du dessin a précédé le départ. Ce relevé couvre la planche de matière, 14 calques sur un PSD, les ajustements, la séparation de l’accessoire, le rig, le raccordement des mouvements existants, l’export dans la session Cubism et la première vérification native. Les 21 animations et les canaux d’inertie ont été réutilisés. Aucun nouveau cycle d’animation n’a été dessiné. Les interfaces, la livraison et la documentation viennent ensuite.

| Compteur du fil | Jetons |
|---|---:|
| Entrées en cache | 14 920 227 |
| Entrées hors cache | 238 675 |
| Sorties | 24 720 |
| **Hors cache et sorties** | **263 395** |
| **Toutes les entrées et sorties** | **15 183 622** |

Les relevés du fil encadrant la fabrication, à 09 h 41 min 09 s et 10 h 00 min 48 s UTC, donnent **98,43 % des entrées en cache**. L’affichage du quota hebdomadaire partagé a progressé d’un point entre 09 h 41 min 43 s et 10 h 00 min 54 s. Ces pourcentages sont arrondis et les bornes diffèrent de quelques secondes du chronomètre. Le coût exact attribuable à cette tenue et la part du dessin restent inconnus.

Une reconstruction ultérieure avec l’outil final a pris 60,354 s sans cache de lot et produit le même CMO3. Cette durée concerne la découpe et le rig à partir du patron achevé. Elle exclut les choix artistiques et l’export de l’éditeur. Les [contrôles](05-ATELIER-TENUES.md) ont couvert 30 combinaisons dans trois poses. L’essai du propriétaire sur son téléphone reste ouvert.

## Ajouter une mesure

1. Relever aux deux bornes l’heure UTC, les compteurs cumulés du même fil et, si disponible, le pourcentage de quota utilisé sur la même période. Garder les relevés bruts et les niveaux du compte dans le rapport local du projet. Pour Jade v57, les fichiers s’appellent `Mesure-fabrication.json` et `Fabrication.md`.
2. Pour chaque compteur, soustraire la valeur initiale de la valeur finale. Les entrées incluent déjà les lectures en cache. Calculer le total hors cache par `entrées − cache + sorties` et le total complet par `entrées + sorties`. Vérifier le total complet contre la différence du compteur total.
3. Exprimer l’écart de quota en points. Si la période a changé, si un compteur a été réinitialisé ou si une mesure manque, indiquer « indisponible » pour le résultat concerné. Signaler les décalages de lecture et les pauses.
4. Ajouter une ligne au tableau et préciser le travail réutilisé, les nouvelles pièces, les essais, les interventions et les limites de comparaison. Distinguer une nouvelle tenue d’une retouche. Conserver les lignes antérieures.
