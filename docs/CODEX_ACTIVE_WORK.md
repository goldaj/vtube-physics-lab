# Reprise du 27 décembre 2026

**Volume arrière** · Voir la [passation](HANDOFF.md) et le [réglage sur le maillage d’origine](../tools/wardrobe/hair/README.md#assouplir-le-volume-arrière). Le compilateur affine les zones manquant de sommets. Les deux lecteurs restent compatibles. Conserver les réglages et contrôles sur modèle dans le projet consommateur.

**Coiffures** · [Atelier des mèches](../tools/wardrobe/hair/README.md) et [skill](../skills/live2d-hair/SKILL.md). Lancer `hair_lab.py demo` sans SDK, puis compiler le profil du consommateur. Conserver les pages de revue texturées hors dépôt. Les poses réelles sont testées dans le projet du personnage.

**Dernier lot, bras et manches** · [Procédure et exemple hors ligne](../tools/wardrobe/gesture/README.md#articuler-le-bras-et-comparer-deux-passages). Comparer les mêmes instants avec `trace`. Livrer ensemble le paquet, le lecteur JavaScript et les deux classes Java. Les anciens profils gardent le mode historique.

**Gestuelle du corps** · P0 livré sur `develop`. Repartir du [skill](../skills/live2d-gesture/SKILL.md) et du [guide](../tools/wardrobe/gesture/README.md). Pour une extension, commencer par `demo` et les tests. Conserver les ajustements propres à un modèle chez le consommateur. Les gestes 07 à 24 restent en P1 dans [le programme](GESTUELLE.md). Éviter les variations de l’outil qui codent en dur un geste, un nom de pièce ou une intention de Jade.

**Retour de recette du 26 décembre** · Pour les mains, utiliser le [montage souple du poignet](../tools/wardrobe/gesture/README.md#monter-une-main-dans-une-manche). Le modèle de démonstration conserve le format antérieur. Les deux lecteurs et les profils du consommateur doivent être recompilés ensemble. Les dessins, attaches, mesures de peau et points du pouce restent chez le consommateur.

## Reprise du 23 décembre 2026

**GOLD-R&D** s’applique sur `develop`. Pour reprendre une étude, consulter [le registre](../research/README.md) et lancer `python tools/research.py verify`. Pour un développement graphique, conserver l’atelier local, les profils du personnage et les contrôles de rendu. Les modules génériques s’utilisent indépendamment selon [la carte des outils](ARCHITECTURE.md#réemploi-des-outils).

Le dernier état de l’atelier reste v60. Conserver les ouvertures et les accessoires superposés. Les tests de migration n’ajoutent aucun résultat de production. Les tâches VTS en session, téléphone physique, préférence visuelle et nouvelle morphologie restent distinctes.

## État au 22 décembre 2026

**Jade v60 · Ouvertures du dressing.** Lire les [raccords](../skills/live2d-outfit/references/raccords.md#ouverture-et-accessoires-superposés) et le [format des découpes](../skills/live2d-outfit/references/formats.md#envelopper-un-membre). Les configurations d’ajourage restent propres à la page d’origine et à l’espace réservé sur la nouvelle page.

**Rose poudré, initialement v59**. Commencer par le [skill](../skills/live2d-outfit/SKILL.md), le [format d’extension](../skills/live2d-outfit/references/formats.md#étendre-une-garde-robe-existante), le [bilan](auto-clothing/05-ATELIER-TENUES.md#extension-du-22-décembre-2026) et la [mesure](auto-clothing/06-MESURES-FABRICATION.md#jade-v59). Pour reproduire cette tenue, utiliser le profil `rose.json` de Jade avec sa base v58. Pour la tenue suivante, créer son propre profil sur la base v60 livrée et réutiliser le sélecteur de barrette existant. Les choix artistiques et la recette Android restent dans Jade. Essai sur un deuxième avatar à venir.

**Jade v58 / Android 2.4.5.** Cozy hiver reprend le gilet intégré à l’application. Le [module de l’atelier](../tools/wardrobe/README.md) ajoute des axes secondaires indépendants aux autres tenues. Le pilote et les instructions de comparaison ci-dessous décrivent le lot précédent.

**Suite dans Jade pour Android 2.4.3.** La [tenue Test dynamique](../experiments/hiver-v57/README.md#essai-dans-jade-pour-android) est intégrée à `develop`. La branche d’expérience a été retirée après vérification de son inclusion. Pour une répétition stricte, utiliser le commit Jade `7d7be59`. Pour essayer les trois mouvements dans la même application, partir de `26939fc`. La v57 habituelle reste le témoin.

**Dynamique du gilet v57.** Consulter le [pilote du 21 décembre](../experiments/hiver-v57/README.md), puis le [guide de reproduction](../experiments/hiver-v57/reproduction.md). Le témoin livré garde une commande. Les trois propositions isolées sur la branche Jade `codex/jade-hiver-dynamique` ont été rendues et mesurées. Le propriétaire juge le comparatif. B du film désigne les brins séparés. La [faisabilité NeDO](recherche/nedo/README.md) reste une étude distincte. Préserver la livraison et les médias locaux.

**Mesures de fabrication.** Le [tableau par tenue](auto-clothing/06-MESURES-FABRICATION.md) contient le premier relevé de Jade v57. Pour le prochain vêtement, mesurer du choix validé jusqu’au contrôle natif, puis ajouter une ligne avant de passer à l’intégration. Garder les compteurs bruts sur le poste.

**Jade v57.** La tenue choisie est le gilet sauge sur haut écru avec pantalon en flanelle et chaussons unis. L’état `winter` réutilise les proportions de la v56. Le [bilan du pilote](auto-clothing/05-ATELIER-TENUES.md#bilan-du-pilote) précise les réserves de matière et le contrôle de mouvement. Les deux extrêmes ont été relevés dans le MOC3. Le rapport `verify` inclut désormais `swayPx`.

**Jade v56.** La [base des bras et des mains](../skills/live2d-outfit/references/formats.md#ajuster-un-membre-continu) intègre le réglage de proportions approuvé. Utiliser le rendu v56 ou son successeur pour repérer les poignets et le bout des doigts. Les seules pièces modifiées sont les deux bras communs. Les mesures de la dentelle après export sont inchangées par rapport à la v55. Le test de géométrie vérifie la zone fixe, le poignet, l’échelle de la main et la grille source.

**Prochain vêtement** · Partir de la [fiche de raccords](../skills/live2d-outfit/references/raccords.md). Préserver les parties approuvées, identifier les pièces partagées et contrôler les bandes de tissu ajustées avant puis après export. `impact --only winter` distingue les éléments visuels ajoutés des 26 pièces replacées sur l’atlas. Refaire le calage des variantes en cas de réorganisation. Continuer les essais sur Jade avant de passer à un autre humanoïde.

**Membres partagés.** Le [patron](../skills/live2d-outfit/references/formats.md#partager-la-base-avec-la-tenue-initiale) peut remplacer des pièces explicitement désignées dans l’état initial. Jade v54 partage ses bras et sépare les souliers des jambes. Les contrôles ciblés du patron et de la réserve de couleur passent. L’export livré par l’atelier conserve l’ordre par donneur et les 53 paramètres de Jade. Le dessin et les données de l’avatar restent hors de ce dépôt.

**Raccords de peau.** La [procédure de retouche](../skills/live2d-outfit/references/formats.md#corriger-une-couleur-sur-un-rig-livré) utilise `retouch` et les courbes `tone` du patron. Comparer les pièces communes avant de reprendre une tenue entière. Les matières de remplacement héritent du réglage avant fusion des pixels. Le lot Jade garde la robe verte comme référence de teint, l’ombre sous le menton et le MOC3. Vérifications locales réussies sur les 21 tests du socle, les 14 tests Node de l’atelier, les 17 tests Python et le skill.

**Variante à rig constant.** La [commande material](../skills/live2d-outfit/references/formats.md#variante-de-texture-sur-le-même-rig) réutilise la géométrie d’un état existant. Essai sur Jade avec une page enregistrée séparément. 21 tests du socle, 8 tests Node de l’atelier et 16 tests Python passent sur le poste. Le skill est valide. Le client et la matière privée vivent hors du Lab.

**Branches.** Garder `main` et `develop`. Supprimer chaque branche de travail locale et distante dès que son intégration est vérifiée dans `develop`. Les travaux de la PR 7 incluent les trois historiques de travail d’octobre. Voir [la décision du propriétaire](CHATGPT_PROJECT_HISTORY.md#20-décembre-2026--fabrication-sur-jade).

**Atelier installé et première série livrée sur `develop`.** [Backlog actif](auto-clothing/05-ATELIER-TENUES.md) · [Reproduction et limites](HANDOFF.md) · [Journal](CHATGPT_PROJECT_HISTORY.md)

La [PR #7](https://github.com/goldaj/vtube-physics-lab/pull/7) a été fusionnée le 29 octobre dans `develop` à `7fc2184`. Les historiques des PR [#1](https://github.com/goldaj/vtube-physics-lab/pull/1) et [#6](https://github.com/goldaj/vtube-physics-lab/pull/6), fermées séparément, sont inclus. Ne pas réintégrer ces branches. Les mentions antérieures sont conservées ci-dessous pour la chronologie.

**Prochaine action de fabrication** · Invoquer [live2d-outfit](../skills/live2d-outfit/SKILL.md) sur la prochaine description destinée à Jade. Le patron v51 ajoute les états de parure et de robe gothique à la référence v50.1. Conserver cette référence, les deux PSD, les trois indices et les choix du propriétaire. La recette animée et le second humanoïde sont reportés. Voir la [commande d’atelier](../tools/wardrobe/README.md) et le [bilan T01 à T13](auto-clothing/05-ATELIER-TENUES.md#bilan-du-pilote).

> **État consolidé 29/10/2026 :** les travaux de la PR #6 (mesures de qualité) sont désormais dans la branche de la PR #7 avec le prototype #1. Les mentions « séparé » ci-dessous sont historiques ; la PR #7 est l'unique entrée de reprise pour Codex.

## Nouvelle contribution scientifique GPT6 (27/10/2026) — PR #7, lecture prioritaire

https://github.com/goldaj/vtube-physics-lab/pull/7 — research/gpt6-universal-auto-clothing-plan-20261027 → feat/replay-clothing-spike, brouillon documentaire, indépendant de la PR #6 métriques (https://github.com/goldaj/vtube-physics-lab/pull/6).

**Intention actualisée du propriétaire :** adapter automatiquement des dessins de vêtements 2D à des avatars humanoïdes de plusieurs morphologies, avec compatibilité VTube Studio animée à démontrer. T-shirt/pull/pantalon/short/jupe/robe = premier sous-ensemble de validation, **pas de limite de catégorie à terme**. Programme R&D 14 étapes, 56 sous-étapes, 224 micro-actions en docs/auto-clothing/00 à 04, dont protocole tests et passation. Rien du plan n'est encore implémenté/validé comme habillage universel. L'ordre de traitement des PR #1/#6/#7 reste à définir par Codex, sans merge automatique. L'historique ci-dessous reste utile.


---

## Contribution stackée, postérieure au travail principal (27/10/2026)

Une **PR complémentaire #6**, `research/gpt6-garment-quality-20261027` → `feat/replay-clothing-spike`, apporte un banc de mesure falsifiable des vêtements du mannequin de la PR #1. **Ce n'est pas la branche active de Codex**, et elle n'est pas fusionnée. Lire `docs/GARMENT_QUALITY_BENCHMARK.md` (sur la PR #6), puis `tests/garment-quality.test.mjs` et `tests/garment-benchmark.test.mjs`. Ne pas intégrer seule à `develop` sans les trois modules fondateurs de la PR #1. Les règles ci-dessous sur la PR #1 restent applicables ; le texte de 2026-10-26 demeure historique.

# Codex : reprise de l'expérience VTube Physics Lab

Dernière mise à jour : 2026-10-26. Ce fichier sur `develop` permet de retrouver la branche active sans supposer que le code est fusionné.

## Source de vérité
- [PR #1 active en brouillon](https://github.com/goldaj/vtube-physics-lab/pull/1) : `feat/replay-clothing-spike` → `develop`, contient code, tests et documentation détaillée.
- `develop` : spécifications produit unifiées, AGENTS et contexte historique. Pas de code de l'expérience fusionné.
- [Actions PR](https://github.com/goldaj/vtube-physics-lab/actions/runs/40373672025) : succès après livraison complète de `web/app.mjs`. Huit tests Node + syntaxe; **aucun test navigateur/Live2D réel**.
- Ancienne action rouge 40372132724 expliquée : contrôle de syntaxe cherchait le fichier UI qui n'existait pas encore à ce commit intermédiaire. Ce n'était pas un test physique échoué.
- [Incubateur PR #4](https://github.com/goldaj/projects-incubator/pull/4) **fusionnée** pour retirer l'idée Live2D Remote Lab, déjà recopiée en entier dans `docs/LEGACY_LIVE2D_REMOTE_LAB.md` sur PR #1. La fiche VTube Physics de Jeux était déjà absente lors de ce travail.

## Besoin produit stabilisé
Quatre modes sans caméra : **AI Replay, Auto Demo, VTS Simulator, Physics Lab**. Visualisation mobile autonome et versioning, audio distant en futur. Depuis le 26/10/2026, nouveau chantier prioritaire de recherche : **vêtements 2D interchangeables et déformés automatiquement sans rig manuel de chaque vêtement**.
**Important** : ce besoin n'a pas été explicitement retrouvé dans le résumé du 13/09/2026; il est confirmé aujourd'hui. Ne pas le présenter comme ancien verbatim.

## Prochaines issues
- [#2](https://github.com/goldaj/vtube-physics-lab/issues/2) : QA web visuelle, dessin/import PNG/replay, hors ligne, test tactile.
- [#3](https://github.com/goldaj/vtube-physics-lab/issues/3) : véritable recherche auto-clothing sur un modèle riggé, comparaison PSD2Live/Cubism/VTS.
- [#4](https://github.com/goldaj/vtube-physics-lab/issues/4) : SDK Web Live2D, paramètres VTube Studio authentifiés et licences.
- [#5](https://github.com/goldaj/vtube-physics-lab/issues/5) : mobile offline complet, versioning, audio distant.

## Règles importantes
- Ne pas fusionner la PR #1 sans revue et essai navigateur.
- Le petit mannequin Canvas est une **instrumentation synthétique**. Il ne représente pas une compatibilité réelle Cubism et ne nécessite pas de caméra.
- Ne pas committer Cubism Core ni modèles privés; vérifier licences et données d'essai autorisées.
- Ne pas prétendre que le PWA / hors ligne téléphone a été testé: seul le cache du shell est codé.
- Lire `docs/HANDOFF.md`, `docs/AUTO_CLOTHING.md`, `docs/EXPERIMENTS.md`, `docs/TASKS.md` **sur la PR #1**, puis reprendre par les tests.
- Chaque session doit mettre à jour contexte ChatGPT en distinguant verbatim certain et résumé reconstruit.
