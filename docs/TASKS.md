# Suivi du 27 décembre 2026

- [x] Coiffure · [Assouplir le volume arrière](../tools/wardrobe/hair/README.md#assouplir-le-volume-arrière). Guides sur une géométrie densifiée, raccords indépendants de la position de la peinture et mèches sur une surface déjà découpée. Comparer les mouvements du fond séparément des pointes.

- [x] Coiffures souples · [Atelier, grilles, bandes libres, double ressort et parité des lecteurs](../tools/wardrobe/hair/README.md). Prise en compte de l’orientation avant le calcul des pointes, repères réutilisables et démonstrateur sans modèle. La recette sur téléphone et les choix artistiques restent chez le consommateur.

- [x] Reprise du mouvement des bras · [Éditeur, projection de l’avant-bras, pli par matière et comparaison des trajectoires](../tools/wardrobe/gesture/README.md#articuler-le-bras-et-comparer-deux-passages). Exemple sans SDK. Le contrôle sur appareil appartient au consommateur.

## Gestuelle du corps · [ordre validé et cahier des charges](GESTUELLE.md)

- [x] 1 · P0 · Valider la direction, six pilotes et 18 extensions indépendantes des expressions.
- [x] 2–3 · P0 · Définir les commandes compatibles avec une décision directe. Inventaire et construction des chaînes.
- [x] 4–5 · P0 · Bras, poignets et contacts. Préparer un salut transférable à toute manche.
- [x] 6–7 · P0 · Buste, appuis, transfert des pièces et contrôles géométriques automatisés.
- [x] 8 · P0 · Éditeur, composition, planches, rejeu, cas critiques des six gestes et skill réutilisable.
- [x] Reprise P0 après essai du propriétaire · [Poignets et avant-bras](../tools/wardrobe/gesture/README.md#monter-une-main-dans-une-manche), paumes en perspective, embus d’épaule, découpe des bords et contrôle du sens des pouces. Le jugement visuel sur appareil appartient au projet consommateur.
- [ ] 9–10 · P1 · Étendre les contrôles et les possibilités de composition selon les 18 gestes restants et les enchaînements.
- [ ] 11 · P2 · Assise, déplacements et nouvelles vues.

## Travaux du 23 décembre 2026

- [x] Adopter [GOLD-R&D](../research/README.md) sur la branche de travail. Référencer les six dossiers historiques séparément des études enregistrées.
- [x] Conserver les commandes de l’atelier et du banc synthétique, tester le registre et documenter la [comparaison technique](../research/studies/mesh-report-audit-01/report.md).
- [ ] Pour la prochaine étude autorisée, préenregistrer une question, le témoin et le plan d’analyse avant accès aux données. Consigner reproduction et contre-expertise séparément.
- [ ] Poursuivre la recette en conditions réelles selon T12 et T13. Le second avatar reste différé. Pour l’état du modèle, suivre [la reprise v60](CODEX_ACTIVE_WORK.md).

## Priorité du 20 décembre 2026 · tenues Live2D

21 décembre — inertie des tenues portées intégrée via [l’atelier](../tools/wardrobe/README.md). Le choix séparé du pilote v57 relève de l’historique.

[Backlog de réalisation et critères de recette](auto-clothing/05-ATELIER-TENUES.md) · [Préparer l’environnement](../tools/wardrobe/README.md)

- [x] **Étude du 21 décembre** · [NeDO et dynamique vestimentaire](recherche/nedo/README.md), sonde v57 et expérience numérique.
- [x] **T12, pilote L1** · [Comparer A0, A1, A2 et l’essai B sur les brins](../experiments/hiver-v57/README.md). Trois paquets relus indépendamment et film produit. La v57 livrée est préservée.
- [ ] **T12, appréciation** · Recueillir le choix du propriétaire en mouvement, égalité possible. Si un changement est retenu, mesurer la cadence du lecteur cible et contrôler les raccords et les sélections à chaud avant intégration.

- [x] Vérifier le point de départ des deux dépôts, les outils locaux, les PSD et le banc synthétique.
- [x] **T01–T03** · Export SDK 5.0, contrôles géométriques et événements de tenue exclusifs sur le modèle de Jade.
- [x] **T04–T05** · Reconstruire la base de Jade, dessiner la parure assortie et préserver la robe verte.
- [x] **T06–T09** · Installer le skill et les outils de dessin, d’adaptation, de rig et de contrôle de l’export.
- [x] **T10–T11** · Produire la robe gothique et l’ajouter à Config sur Web et Android.
- [x] **Variante à rig constant** · Recaler le dessin par repères, conserver les UV et le MOC3 et assembler un dossier autonome. [Contrat de material](../skills/live2d-outfit/references/formats.md#variante-de-texture-sur-le-même-rig).
- [x] **Retouche de la parure** · Utiliser un nouveau dessin sur une sélection explicite de panneaux, conserver les autres pièces et signaler les états partagés. Voir [`revise`](../skills/live2d-outfit/references/formats.md#retouche-de-panneaux-existants).
- [ ] **T12** · Terminer la vérification sur téléphone et dans VTS en session. Les vérifications des animations sont reportées.
- [x] **T13 · Premier relevé** · Documenter le [temps et les jetons du gilet de Jade](auto-clothing/06-MESURES-FABRICATION.md) avant l’intégration.
- [ ] **T13 · Suite** · Reprendre le skill sur les prochains vêtements de Jade et comparer les mesures à périmètre égal. La généralisation à une autre morphologie attendra ce retour d’expérience.

Les plans d’octobre restent les références de recherche. Les mentions d’état et de branches ci-dessous sont datées.

> **État consolidé 29/10/2026 :** les travaux de la PR #6 (mesures de qualité) sont désormais dans la branche de la PR #7 avec le prototype #1. Les mentions « séparé » ci-dessous sont historiques ; la PR #7 est l'unique entrée de reprise pour Codex.

## Nouveau programme cible auto-clothing générique (PR #7, 27/10/2026)

**Objectif non borné par les six premières catégories** : modèle humanoïde 2D animé, morphologies variées, vêtement importé sans rig individuel, niveaux L0 mannequin → L1 vrai Live2D → L2 VTS fonctionnel → L3 généralisations sur types de vêtements inconnus. Les catégories exemple T-shirt, pull, pantalon, short, jupe, robe servent seulement à qualifier les premiers jalons.

**Source détaillée actuelle :** docs/auto-clothing/00-PRODUCT-CONTRACT.md ; 01-BACKLOG-E0-E6.md ; 02-BACKLOG-E7-E13.md ; 03-EXPERIMENT-DESIGN.md ; 04-CODEX-HANDOFF.md. **E0–E13** = 14 étapes de recherche, 56 sous-étapes, 224 actions atomiques. Toutes au stade « À faire/proposé » dans cette contribution de documentation. Les anciennes entrées P0–P8 ci-dessous restent historiquement pertinentes mais ne suffisent plus comme décomposition exhaustive de la nouvelle cible. Ne pas effacer les décisions ou code de PR #1/PR #6.


---

## Extension expérimentale, 27/10/2026, PR #6 non fusionnée

**P3-Q, instrumentation de recherche pour Codex** : ajout sur branche séparée du diagnostic de maillage (triangles inversés/écrasés, ratios d'aire et d'arêtes, glissement d'ancrage), séquences horodatées et rapport synthétique AI Replay. Voir `docs/GARMENT_QUALITY_BENCHMARK.md`. **Code et tests proposés, validation navigateur/Cubism et calibrage des seuils à faire.** La priorité reste un vrai test P3/P4 avec asset autorisé, et non le nombre de tests unitaires. Les tâches historiques ci-dessous décrivent le plan de la PR #1 lors de sa création, pas un état de livraison fusionné sur develop.

# Roadmap — 2026-10-26

| ID | Livrable | État |
|---|---|---|
| P0 | Vision unifiée Physics Lab + Live2D Remote Lab, modes, vêtements auto | Cadrage |
| P1 | Schéma de replay versionné, interpolation, tests Node | À coder |
| P2 | Harnais navigateur : replay, auto demo, sliders physique, corps fictif | À coder |
| P3 | Garment benchmark: image 2D et déformation sans rig vestimentaire manuel | À coder comme expérience, **sans promettre Cubism** |
| P4 | Rendu réellement connecté à Cubism SDK Web avec assets autorisés | Étude d'intégration |
| P5 | Mode VTS Simulator (protocole, consentement, noms paramètres) | Étude d'intégration |
| P6 | Cache PWA du shell de laboratoire | Code ajouté, **non validé sur téléphone ni hors réseau** ; données utilisateur non persistées |
| P6b | Cloud/versioning et audio distant entre PC et téléphone | Étude; besoin conservé dans LEGACY_LIVE2D_REMOTE_LAB.md |
| P7 | AI Replay en provenance d'un agent IA concret | Étude |
| P8 | Auto Clothing sur vrai modèle/PSD + métriques | R&D majeure, conditionnée par P3/P4 |

## Suite utile
1. Écrire replay déterministe + tests.
2. Démo contrôlable avec corps générique, paramètres et synthèse sans caméra.
3. Étudier transfert d'une PNG vers mesh et physique à attaches, tester quels mouvements fonctionnent réellement.
4. Vérifier licences, choix d'un asset de test public et contraintes SDK avant chargement de modèle réel.
5. Ne pas multiplier les modes/dépendances avant de pouvoir rejouer exactement la même entrée, noter conditions de la comparaison.
