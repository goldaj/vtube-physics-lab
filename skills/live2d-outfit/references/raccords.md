# Coupe, matière et raccords

Ouvre la ligne qui correspond au travail du jour. Les choix artistiques de Jade sont propres à ce profil. Les opérations sur les panneaux et les contrôles de bord se réutilisent sur un autre avatar.

## Ouverture et accessoires superposés

1. Séparer le revers derrière le membre et la dentelle devant. Utiliser le même donneur et les mêmes lignes d’ajustement des deux côtés de l’ouverture. Couper la partie avant avec [`upperEdge`](formats.md#envelopper-un-membre).
2. À l’assemblage, insérer la chaussure devant les pieds ou les chaussettes, puis le revers du pantalon devant les chaussures. Préserver les rangs intermédiaires. Une permutation de deux rangs peut remettre les orteils au premier plan. Traiter les deux côtés ensemble si les conventions droite/gauche diffèrent.
3. Contrôler les ouvertures de la chaussure avec et sans collant. Pour une bride qui inclut la peau, utiliser le panneau ajouré du lecteur. Garder la partie structurelle du pantalon visible quand un accessoire remplace le nœud.
4. Tester l’ordre des pièces visibles pour chaque assemblage proposé. Contrôler aussi les pixels du modèle de près sur fond contrasté et en appui sur chaque jambe.

## Avant de dessiner

1. Repère la dernière référence validée et la tenue initiale dans le projet et son journal. Relève les proportions à cadrage constant, tête, épaules, poitrine, coudes, poignets, taille, genoux et chevilles. L’échelle de l’écran du téléphone dépend du zoom.
2. Sur Jade, la robe verte donne le teint et le volume modeste de la poitrine. Utilise la base actuelle pour les membres. La référence Local autorisée peut guider les proportions et les volumes sur le poste. Garde ses fichiers, aperçus et réglages hors du dépôt, de l’APK et des services externes. Utilise les références publiques validées si elle est indisponible.
3. Distingue la peau visible, les vêtements remplacés, les accessoires et les parties cachées à compléter. Demande uniquement les choix esthétiques encore ouverts. Si le propriétaire veut approuver le dessin avant fabrication, attends sa validation. Un dessin validé fixe la coupe et la matière. Conserve les bras, les mains, le visage et le rig déjà approuvés.
   Pour Jade, les deux bras v56 partagés par les tenues sont la référence. La distance verticale entre l’épaule et le poignet vaut 94 % de celle de la v55 et chaque main est à 90 % sur ses deux axes. Ces valeurs sont déjà appliquées. Sur une manche longue, reprends la position actuelle du coude et du poignet, même si la source de dessin contient encore les anciennes proportions.
4. Pour une nouvelle tenue de Jade ou quand un chronométrage est demandé, relève l’heure UTC, les jetons du fil et le quota affiché après validation de la référence, puis dès le dernier contrôle natif de la tenue, du rig et des mouvements demandés. Arrête la mesure avant l’intégration applicative. Garde les relevés bruts en local. Ajoute les résultats agrégés au [tableau du Lab](../../../docs/auto-clothing/06-MESURES-FABRICATION.md#ajouter-une-mesure). Distingue entrées en cache, entrées hors cache, sorties et variation du quota en points. Signale les mesures indisponibles.

## Gilet et pantalon ample

- Sépare le revers de manche arrière de l’avant. Utilise le même donneur de bras pour les deux. Contrôle les deux poignets avec un appui latéral. La marge de 29 à 36 pixels observée sur la maille ample de Jade v57 dépend de sa coupe. La dentelle gothique a une marge beaucoup plus étroite.
- Prolonge la matière sous les coutures du col et des hanches. Un triangle de fond visible entre deux pièces demande une réserve sous la pièce mobile. Rattache chaque jambe et chaque chausson au bon côté du modèle en tenant compte de la symétrie à l’écran.
- Sur une veste ouverte, délimite les deux pans séparément pour conserver le tombé du centre. Le ruban a sa propre zone mobile sous son attache. [Contrôle les extrêmes dans le MOC3](formats.md#animer-un-pan-de-tissu).
- En cas de redistribution de l’atlas, vérifie les identifiants, les rectangles source et le contenu des pièces réutilisées. Recalcule les variantes privées sur la nouvelle page avec la nouvelle carte avant de les activer.

## Diagnostic par symptôme

| Observation | Action sur le patron ou le dessin | Contrôle court |
|---|---|---|
| Poitrine ou bras qui changent de volume | Conserver la silhouette de la référence. Ajuster le tissu autour des repères. Comparer les coudes, poignets et mains avec la base à la même échelle. | Isoler le corps et réafficher le vêtement. |
| Mains trop grandes ou doigts trop bas | Contrôler séparément la longueur du membre et la taille de son extrémité. Modifier une seule fois les panneaux communs avec [`limbFit`](formats.md#ajuster-un-membre-continu) si la correction est validée. | Comparer les deux bras au visuel validé. Vérifier la zone fixe sous les manches, les poignets et les doigts dans chaque état affecté. |
| Deux bordures de sous-vêtements ou une ancienne tenue qui dépasse | Masquer les pièces concurrentes, y compris les bandes fusionnées dans le dessin. Pour la parure de Jade, conserver la petite coupe sauge à liseré et fleurs, avec les pieds nus. | `pieces ID`, `plan`, aperçu sur fond contrasté et sélection directe entre états. |
| Reflets mouillés, plis mécaniques ou volumes effacés | Suivre les points de tension du tissu et le sens de la lumière. Garder les ombres progressives, les détails et l’opacité validés. Un dessin de face ne valide pas un dos. | Lire à taille normale et agrandir la seule zone douteuse. |
| Col trop géométrique ou bijou mal placé | Pour Jade, adoucir les angles du col carré. Ancrer les boucles sur la partie blanche, en bas près de la pointe des oreilles et légèrement en retrait. Préserver la broche, la ceinture et le liseré. | Vérifier les attaches avec les deux coiffures et une inclinaison de tête. |
| Bras tronqué, trait vertical ou trou à l’aisselle | Réutiliser un bras continu jusqu’aux doigts. Prolonger la réserve sous la manche et recouper le bord du buste à l’aisselle. Isoler les deux calques pour trouver le trait en double ou la pointe noire. | Déclarer les coutures dans `seams`. Contrôler chaque côté au repos et en appui. |
| Manche qui flotte malgré une couture fermée | Mesurer le bord extérieur sur le bras au niveau de la bande ajustée. Resserrer progressivement le bas vers la couture intérieure en préservant le bouffant de l’épaule. Mesurer chaque côté séparément. | [`taper` et `edgeFit`](formats.md#ajuster-un-bord-à-un-membre), puis `edgePx` dans le MOC3 exporté. |
| Trace verte ou tache fixe sous une mèche | Changer de coiffure et masquer les cheveux. Reprendre la réserve de peau sur le panneau commun avec `underpaint`. Écarter les échantillons de bord trop sombres avec `edge.minAnchor`. Garder les clavicules, les bretelles et l’ombre sous le menton. | Fond clair puis foncé sur le raccord seulement. Une ombre voulue doit suivre son objet. |
| Tête plus claire que le corps | Comparer des zones éclairées équivalentes. Utiliser les courbes sélectives `tone` et leur force selon la hauteur. Préserver le teint de référence, les tissus et les cheveux. | Vérifier que la variante recalée hérite du même traitement une seule fois. [Procédure couleur](formats.md#corriger-une-couleur-sur-un-rig-livré). |
| Bout de chaussure, bride ou nœud manquant | Repartir du dessin complet. Séparer pied nu, jambe et chaussure au niveau d’un recouvrement réel. Conserver les paires et leurs donneurs. | Vérifier les bords intérieurs, le bas des deux chaussures et l’absence de pied nu en double. |
| Une correction casse une autre tenue | Identifier les membres communs, y compris la tenue initiale. Conserver les donneurs retirés pour leurs déformations via [`rig.replaced`](formats.md#partager-la-base-avec-la-tenue-initiale). | `impact` sur les deux fichiers `layers.json`, puis vues limitées aux états concernés. |

## Boucle de travail économique

- Conserve le reçu `layers.json` de la version acceptée. Identifie les calques avec `pieces`. Garde les sorties détaillées hors du contexte avec `--report` et lis seulement les anomalies.
- Pour une retouche de pigment à couverture et UV constants, utilise `retouch`. Pour une autre matière compatible, utilise `material`. Une nouvelle coupe ou déformation passe par `layers`, puis par `build` et un export Cubism. Réutilise la session existante. Chaque nouvelle source a un nom distinct.
- Contrôle la sélection de la tenue initiale, d’une base et du nouvel état. Sur Jade, la robe verte est initiale. Une seule tenue complète doit être visible. Une image de transition en parure est acceptable. Les collants et bottines sont propres à la tenue gothique.
- Vérifie les zones modifiées sur le modèle exporté. Distingue la validation du dessin, les contrôles de pose et une vraie recette d’animation. Quand une pièce commune change, inclure ses variantes locales autorisées dans la vérification, sans en publier de copie.
- Après une retouche validée, documente la cause, le geste retenu et son contrôle dans le Lab. Réserve les chiffres et les seuils dépendants de l’avatar à son patron. Mets à jour le journal du projet et le skill si le cas se généralise.
