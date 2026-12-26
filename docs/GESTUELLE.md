# Outils de gestuelle 2D · programme approuvé

[Suivi canonique](TASKS.md) · [Intégration de Jade](https://github.com/goldaj/jade-vtuber/blob/develop/docs/backlog/GESTUELLE.md)

## Ordre validé le 26 décembre 2026

1. **P0 acquis** · Direction artistique et répertoire de 24 gestes indépendants des expressions. L’accord porte sur les propositions.
2. **P0** · Vérifier le choix par le LLM et la voie directe avec une commande disponible. Départ immédiat de la voix.
3. **P0** · Inventorier automatiquement les chaînes, les maillages cachés, les attaches et les paramètres. Construire les articulations communes.
4. **P0** · Épaules, bras, coudes, poignets et mains. Contrôler les deux côtés, les volumes, les emmanchures et les changements de profondeur.
5. **P0** · Premier salut en pied et en plan serré sur toutes les tenues. Transfert de poids, manche longue, visage libre.
6. **P0** · Buste, bassin, genoux, chevilles et pieds. Contact poitrine et appuis stables dans le repère du personnage.
7. **P0** · Transférer les mouvements aux pièces portées. Automatiser les contrôles de raccord, d’ordre, de déformation, de glissement et de fin de lecture.
8. **P0** · Composer et contrôler ensemble les six pilotes en mouvement, y compris interruption, enchaînement, changement de tenue, angles et interactions physiques.
9. **P1** · Fabriquer ensuite les gestes 07 à 24 par famille. Proposer au modèle uniquement les capacités jouables.
10. **P1** · Affiner l’initiative spontanée, les transitions, la variété, la coordination des gestes composés et le choix de rester posé.
11. **P2** · Nouvelles positions du corps et déplacements complexes. Définir les appuis, l’assise, la marche, la profondeur et les vues manquantes.

| N° | Geste | Signature et contrôle |
|---|---|---|
| 01 | Petit coucou | Appui décalé, épaule ouverte, coude fléchi, une vague du poignet, bras libre et retour. |
| 02 | Paume offerte | Avancer une épaule, déplier et tourner une main, attendre. Raccourci et cadrage serré. |
| 03 | Main sur le cœur | Inclination, doigts en contact avec le vêtement sur la poitrine pendant le souffle. |
| 04 | Haussement d’épaules | Deux paumes et deux épaules, asymétrie et retours décalés. |
| 05 | Petit recul | Deux paumes, genoux souples, un pied recule, l’autre reste ancré. |
| 06 | Petite victoire | Flexion, impulsion sur l’avant du pied, poing en l’air, autre près du torse, rebond et amorti. |
| 07–12 | Conversation | Se pencher pour écouter · Comparer deux idées avec les paumes · Lever l’index pour un détail · Montrer une taille entre les mains · Désigner un objet du décor · Te rendre la parole. |
| 13–18 | Complicité | Remettre une mèche · Retenir un rire · Main au menton · Apaiser, paumes vers le bas · Tenir son avant-bras · Faire un cœur avec les mains. |
| 19–24 | Corps et appuis | Mains sur les hanches · Petite révérence · Pas de côté · Tapoter du pied · S’étirer · Deux pas de joie. |

Le catalogue sert à définir les sollicitations demandées aux outils. Les dessins, les profils dimensionnés, les données des gestes du personnage, le choix conversationnel, le déploiement et la recette produit appartiennent à l’application. Le Lab doit pouvoir compiler et rejouer des exemples synthétiques sans personnage, caméra, compte ni installation de VTube Studio.

| Outil attendu | Résultat contrôlable |
|---|---|
| Rig Inspector | Hiérarchie, maillages visibles et cachés, capacités, côtés et écarts source/export. |
| Body Rig Builder | Chaînes et ancrages normalisés et validés, utilisables sans éditeur dans les lecteurs. |
| Pose Studio | Éditer des poses clés, importer, visualiser et réexporter les données. |
| Gesture Composer | Préparation, accent, tenue, relâchement, miroir, vitesse et transitions. |
| Contact Solver | Atteindre une cible en conservant la longueur des segments, signaler une cible hors portée, poser le pied. |
| Garment Retargeter | Décrire une pièce par ses attaches, sa couverture et sa profondeur. Réutiliser la pose sur les pièces compatibles. |
| Motion Validator | Détecter discontinuités, dérives, inversions et raccords ouverts, isoler les cas difficiles et vérifier les transitions. |
| Motion Contact Sheet | Associer les images réellement rendues à leurs poses rejouables et aux anomalies. |

Le [skill `live2d-gesture`](../skills/live2d-gesture/SKILL.md) reprend le circuit avec des données locales. L’[atelier](../tools/wardrobe/gesture/README.md) réunit les huit fonctions et les deux lecteurs. Programme 1 à 8 réalisé le 26 décembre 2026. Le consommateur garde les six chorégraphies, son atlas, ses profils et la recette complète de ses assemblages. Ces tâches de développement et de recette ne valent pas étude de généralisation sur une autre morphologie.
