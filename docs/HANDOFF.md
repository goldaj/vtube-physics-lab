# Passation du 27 décembre 2026 · coiffures et gestuelle

## Volume arrière · 27 décembre 2026

À partir de `f7e55ea`, le [compilateur](../tools/wardrobe/hair/builder.py) permet de densifier les triangles d’origine et d’y accrocher des brins. Sur les panneaux sans grille, `subdivide` conserve chaque diagonale et soude les arêtes. Les raccords détachés gardent leurs propres attaches. Le sixième champ facultatif de chaque bande décale seulement la lecture des guides. Le format `hair-v1` et les lecteurs Web et Java restent identiques. [Réglage et limites](../tools/wardrobe/hair/README.md#assouplir-le-volume-arrière).

Contrôles locaux sous Python 3.11 et Node 24, syntaxe et 125 tests réussis, dont neuf tests Python sur les cheveux. Démonstrateur hors ligne vérifié. Régression couverte sur surface en mouvement, arête commune, projection des mèches des deux côtés et bande décalée. L’intégration réelle et les mesures de rendu restent dans le projet consommateur. Pas de nouvelle campagne de recherche ni de validation sur téléphone dans le Lab.

## Atelier des mèches · 26 décembre 2026

À partir de `cfa0b4c` sur `develop`. Reprendre [le guide](../tools/wardrobe/hair/README.md) et [le skill](../skills/live2d-hair/SKILL.md). Compilation, contrôle et revue privés dans `tools/wardrobe/hair_lab.py`. Aucun SDK ajouté. Le démonstrateur reste autonome. Le premier essai par simple déplacement des sections repliait des triangles. La version retenue fait tourner chaque section le long du brin et tient les racines sur les triangles du parent. Les compensations de rotation sont évaluées en amont.

Contrôles de maintenance sous Windows, Python 3.11, Node et JDK 21. `npm run check`, 21 tests du Lab, 32 tests Node de l’atelier, 50 tests Python de l’atelier, 11 du registre, 7 d’hiver. `tools/research.py verify` contrôle la structure. Parité locale Java et JavaScript sur 180 étapes de la démonstration et du profil consommateur, sans écart aux coordonnées échantillonnées. L’atelier HTML a été contrôlé sous Chromium hors ligne, avec les curseurs, le changement de page et l’export. Vérifier la lisibilité des yeux par des rendus séparés chez le consommateur, en plus de la trace d’attaches. Rien n’est conclu sur les autres morphologies, le téléphone réel ou VTube Studio.

## Mouvement continu et pli des manches

Point de départ `b5c7046`. Le montage, l’éditeur et les lecteurs restent ici. Le [guide](../tools/wardrobe/gesture/README.md#articuler-le-bras-et-comparer-deux-passages) détaille les options, la technique, les limites et la nouvelle sortie `motion-2d/v1`. Référence synthétique sans dépendance au dépôt d’un personnage. Le producteur des mouvements n’a besoin ni d’un nouveau canal ni d’un accès réseau.

- **Résultat vérifié** — 46 tests Node et 63 tests Python, vérification de l’atelier et du registre. Sur `demo --articulated` avec le JAR JSON local, 116 événements de parité JavaScript/Java et un écart maximal inférieur à 0,00003 px. Essai hors ligne de l’éditeur sur Chromium, valeurs de `R.fore` vérifiées à sept instants dans chaque mode, annulation, miroir, export et lecture comparée.
- **Choix écarté** — Ajouter une rotation de paume pendant le changement de vue pouvait inverser des triangles au retour en plan serré. Garder la projection par bandes, régler la courbe au poignet et tester les entre-deux. Les seuils de la recette restent identiques.
- **Reprise** — Recompiler chaque consommateur depuis son profil, vérifier la parité et l’habillage animé dans son propre lecteur. Conserver les données de production et les preuves privées chez le consommateur. Pour retrouver le comportement antérieur, reprendre les courbes précédentes, enlever `articulate` et `drape` ensemble, puis reconstruire le paquet avec ses lecteurs. Les autres gestes du catalogue restent à produire.

## Correctif du 26 décembre après le premier essai

La première version du pilote validait les contacts et les appuis mais laissait passer une paume mal orientée, une ouverture de manche pleine, des écarts de teint et des superpositions. Le lecteur souple et les [champs du profil](../tools/wardrobe/gesture/README.md#monter-une-main-dans-une-manche) s’appliquent aux deux plateformes. Conserver les sources du personnage et les contrôles de sens dans le projet consommateur. Recompiler le paquet et les deux lecteurs ensemble. Relancer `compare` sur la même exportation que celle embarquée.

- Sous Windows, 21 tests Node de base, 24 de l’atelier, 11 tests Python de base, 41 de l’atelier et 7 d’hiver passent. Syntaxe, registre, prévol et banc de qualité vêtements passent aussi.
- Parité des lecteurs sur le consommateur r21 pour 332 événements et 24 129 543 valeurs. L’écart maximal sur les sommets est de 0,00081 px ou moins. Le contrôle géométrique de 81 432 images vérifie notamment 9 752 832 triangles de mains et 4 584 projections de paumes à l’accent. Les poses et l’assemblage restent à apprécier visuellement sur le téléphone. Aucun changement de programme de recherche.

## Première livraison du 26 décembre

Après [l’inscription du programme](https://github.com/goldaj/vtube-physics-lab/commit/9ead058), les huit fonctions P0 et le skill sont prêts. Lire [les commandes et les limites](../tools/wardrobe/gesture/README.md). `demo` suffit pour vérifier le circuit générique sans modèle externe. Pour le consommateur, compiler les deux lecteurs depuis la même révision et le même profil. Utiliser les rapports de géométrie pour diriger les contrôles visuels, en particulier aux changements de main, d’ordre et d’épaisseur de manche.

**Contrôles du 26 décembre** · Python 3.11.1, Node 24.22.3, JDK 21 et org.json 20180813. Contrôles de syntaxe, registre et banc vêtements réussis. 21 tests Node de base, 22 de l’atelier, 11 tests Python de base, 38 de l’atelier et 7 d’hiver. Démo de parité sur 116 étapes. Édition, export et relecture de Pose Studio ainsi que la planche autonome contrôlés sous Chromium. Lecteurs du consommateur comparés sur 332 étapes, écart maximal inférieur à 0,001 px du canevas. Ce constat porte sur les calculs des lecteurs. Les essais de rendu, le Core, la configuration du téléphone et les fichiers privés du personnage sont distincts et relèvent du consommateur.

**Suite** · [P1](TASKS.md) pour les familles 07 à 24. Assise et marche restent en P2. Ne généraliser les valeurs de calibration à aucun autre personnage sans reprise des points d’attache. Aucun protocole de recherche ajouté pour ce lot de production et de régression.

## Passation du 23 décembre 2026 • GOLD-R&D

Le dépôt de départ est [develop à 9e200c0](https://github.com/goldaj/vtube-physics-lab/commit/9e200c04ff2b81ef618a0d1ee91c34309dde8b97). Lire le [registre](../research/README.md), les [contrôles](../README.md#contrôles) et le [rapport technique](../research/studies/mesh-report-audit-01/report.md). Les six dossiers antérieurs restent accessibles à leurs chemins historiques. Le validateur local fonctionne sans accès à un autre dépôt.

Pour un nouvel essai, préparer la fiche et le plan, figer les références et obtenir les accès correspondant à son périmètre. Reporter les incidents, le verdict et la revue dans le dossier du même identifiant. Pour vérifier une évolution de l’atelier, comparer aussi les calques, le mouvement et les raccords sur la plateforme visée. Le contrôle synthétique ne clôt aucune carte d’intégration.

## Archives des lots précédents

# Passation du 21 décembre 2026 · gilet v57 en mouvement

Mise à jour v58 — le gilet rejoint Cozy hiver. Pour les autres pièces, voir [secondary](../tools/wardrobe/README.md) et la recette `working_v005/tenues/inertie.json` dans Jade. Le comparatif qui suit reste reproductible sur les révisions citées.

Le [pilote](../experiments/hiver-v57/README.md) est dans `experiments/hiver-v57/` sur `develop` du Lab. [La branche Jade](https://github.com/goldaj/jade-vtuber/tree/7d7be59c5eae244d27a9d202cb8e3df220d507b5/jade-modeling/recherche/hiver-v57) porte le CMO, le PSD, la page 04, le MOC3 et les variantes temporelles. Le témoin v57 livré reste inchangé. Le [lanceur](../experiments/hiver-v57/reproduction.md) reconstruit les paquets sans toucher au bureau. Les vidéos et les mesures brutes sont dans le rapport local `Jade-Hiver-Dynamique-2026-12-21`.

La [revue L1](../experiments/hiver-v57/resultats.md) quantifie l’effet du gain, de la séparation des matières et de la cadence. Attendre la préférence du propriétaire avant de retenir un cas. Une mise en production demanderait de réévaluer les changements de tenue, l’atlas, les arrêts au retour de pause et le pas physique de lecture. Aucun essai VTS en session, aucun autre humanoïde et aucune mise à jour de Jade dans ce lot.

# Passation du 21 décembre 2026 · étude NeDO

Le [dossier de recherche](recherche/nedo/README.md) distingue les résultats du manuscrit, les mesures du MOC3 v57 et la simulation synthétique. La [proposition d’essai](recherche/nedo/04-protocole.md) concerne le signal puis le déphasage du ruban. Le modèle et l’application sont inchangés. Conserver les traces privées hors dépôt.

# Passation du 21 décembre 2026 · temps et jetons

Le [suivi des mesures](auto-clothing/06-MESURES-FABRICATION.md) regroupe les résultats vérifiés du gilet de Jade et le protocole à reprendre avec le [skill](../skills/live2d-outfit/SKILL.md). Il sépare le travail de création des tâches d’intégration. Les rapports privés restent dans le projet du modèle. La comparaison entre plusieurs fabrications reste ouverte.

# Passation du 20 décembre 2026 · première série sur Jade

**Variante à rig constant.** [Commande material](../skills/live2d-outfit/references/formats.md#variante-de-texture-sur-le-même-rig). Une carte de repères et quatre empreintes lient le dessin, la page exportée, le plan de coupe et le MOC3. La sortie reprend tous les fichiers référencés. Sur la base v52, le montage local remappe six pièces et en retire deux, sans nouvelle géométrie. Quatorze panneaux restent identiques. Contrôles sur trois poses fixes du moteur natif et essayage WebGL avec remise en place de la page d’origine. La configuration et le sélecteur relèvent du dépôt client. Aucune ressource personnelle dans le Lab. L’exemple ne valide ni une animation complète ni une autre anatomie.

**Retouche après la v51.** La commande [`revise`](../skills/live2d-outfit/references/formats.md#retouche-de-panneaux-existants) calcule l’empreinte du dessin et signale tous les états touchés. Elle écrit un nouveau patron après contrôle des pièces, du format et des dimensions. Une variation d’alpha a changé deux maillages sur les quatre pièces visées chez Jade. Toujours comparer les bords avant de livrer. Le lot complet inclut désormais 15 tests Python de l’atelier, 5 tests de découpe et 21 tests du socle.

**Contrôle après installation.** Les cinq expressions d’équipement et les 38 fichiers hors réglages du paquet v51 correspondent au ZIP. Le fichier du profil porte de nouvelles métadonnées et 10 ms sur les commandes de tenue et de coiffure. Le contrôle `check-vts` avec patron distingue les deux fondus d’expression, la valeur du paramètre et la durée de commande. Il conserve le profil de l’utilisateur. Le nouveau test de reconstruction depuis deux tenues a aussi validé le partage du cou et des bras, les douze panneaux gothiques et l’identité binaire des deux PSD et du CMO3. Le [dépôt de Jade](https://github.com/goldaj/jade-vtuber/blob/develop/docs/operations/handoffs/2026-12-20-codex-jade-unifiee.md) contient la vérification du paquet Android signé.

La [fiche de fabrication](auto-clothing/05-ATELIER-TENUES.md#bilan-du-pilote) donne les résultats par carte et les limites. Le [skill](../skills/live2d-outfit/SKILL.md) et les [outils locaux](../tools/wardrobe/README.md) sont disponibles. Les sources et le sélecteur manuel sont dans [Jade](https://github.com/goldaj/jade-vtuber/blob/develop/docs/operations/handoffs/2026-12-20-codex-tenues-live2d.md).

La version 51 se reconstruit en repartant du patron, des deux dessins et du CMO3 version 50.1. Ne pas appliquer une seconde fois les ajouts au CMO3 version 51. La commande `build` produit le document éditable. Le passage par l’éditeur pour le MOC3 SDK 5.0 reste nécessaire. La commande `runtime` prépare la livraison et `vts` construit un modèle séparé. Pour reprendre après interruption, conserver les sources modifiées, comparer les empreintes et choisir un nouveau dossier si le contenu a changé.

Les tests locaux du Lab couvrent 21 cas du socle, 5 de découpe et 12 de géométrie, de recette et de conditionnement. La validation indépendante a fait ajouter la question d’identité quand le contexte est insuffisant et la reprise automatique des coutures communes. La relecture de l’export a détecté un décalage d’environ 6 pixels sur les bretelles. La transformation oblique est désormais transmise jusqu’à la texture. L’erreur maximale mesurée en coordonnées de texture après correction est de 0,00012 pixel.

Le pilote atteint L1. Les 18 rendus fixes du propriétaire sont locaux. Les vérifications sur animations et sur une autre morphologie sont reportées. Pour le prochain lot, demander au propriétaire sa prochaine tenue quand elle n’est pas encore donnée. L’exemple de boléro a servi à la validation de la fiche.

## Préparation initiale du chantier vêtements

**État vérifié.** Départ sur `develop` à `7fc2184`, [PR #7 intégrée](https://github.com/goldaj/vtube-physics-lab/pull/7). Les statuts d’octobre plus bas sont historiques. Voir le [backlog T01–T13](auto-clothing/05-ATELIER-TENUES.md) et le [journal](CHATGPT_PROJECT_HISTORY.md).

- En suivant la [préparation Windows](../tools/wardrobe/README.md), Python 3.11.1, dépendances vérifiées par `pip check`. Lecture des deux PSD de référence, 105 et 4 éléments en comptant les groupes. Les essais de fichier absent et de mauvais en-tête signalent chacun un échec. La validation de l’environnement de création de skills porte sur le skill existant `skill-creator`.
- Node 24.22.3, `npm run check` réussi, `npm test` 21/21. Deux exécutions de `node tools/run-garment-quality.mjs` ont produit les mêmes 16 719 octets sur ce poste. Démo de 8 s, 41 instants, 72 triangles par instant, aucune inversion ni dégénérescence mesurée. Le glissement nul des épaules est attendu par construction. Ce contrôle reste synthétique.
- Dans Jade, partir du CMO3 v50.1 et inspecter les maillages réellement visibles. Le rendu mobile et les deux profils VTS divergent. Conserver la calibration installée. Les dessins de référence du propriétaire restent privés. Une image en sous-vêtements entre deux tenues est admise. Contrôler les volumes sur le tissu devant et derrière.
- **À la reprise**, vérifier la session de Cubism PRO 5.3.05 et Turboism puis la source active avant T01. Aucun éditeur ouvert pour cet inventaire, aucune opération VTS en direct, aucune validation artistique ou mobile des nouvelles tenues. Aucune suppression de source.

> **État consolidé 29/10/2026 :** les travaux de la PR #6 (mesures de qualité) sont désormais dans la branche de la PR #7 avec le prototype #1. Les mentions « séparé » ci-dessous sont historiques ; la PR #7 est l'unique entrée de reprise pour Codex.

## Nouveau handoff R&D indépendant — PR #7 (27/10/2026)

Le propriétaire confirme que la finalité n'est **pas six types de vêtements** mais un **solveur 2D générique et extensible** qui habille de multiples corpulences de mannequins humanoïdes puis de vrais modèles animés VTube Studio, sans rig manuel pour chaque tenue. Aucun corpus ou solveur de cette ambition n'a été réalisé dans la présente contribution : elle est **documentaire uniquement**.

PR https://github.com/goldaj/vtube-physics-lab/pull/7, branche research/gpt6-universal-auto-clothing-plan-20261027, base feat/replay-clothing-spike. Lire docs/auto-clothing/00-PRODUCT-CONTRACT.md et 04-CODEX-HANDOFF.md, puis les backlogs et la matrice d'expérience (14 étapes, 56 sous-étapes, 224 actions). La PR #6 quantifie la géométrie synthétique, **elle ne prouve pas la compatibilité VTS**, et ne doit pas être dupliquée. Réévaluer tôt la disponibilité réelle des vertices/landmarks dans Cubism/VTS avant de promettre une injection vestimentaire native.

---


---

## Addendum GPT6 du 27/10/2026 : mesure des défauts de vêtements, en branche distincte

[PR #6](https://github.com/goldaj/vtube-physics-lab/pull/6) `research/gpt6-garment-quality-20261027` → `feat/replay-clothing-spike`. Pure instrumentation de géométrie/replay, **aucun changement de rendu/physique PR #1, aucun véritable modèle Live2D testé**. Le document de reprise technique et protocole est `docs/GARMENT_QUALITY_BENCHMARK.md` sur la PR #6. Les commandes prévues sont `npm run check && npm test && npm run bench:garment` ; ne revendiquer que les validations effectivement réussies. Avant une fusion, vérifier CI et tests visuels, et intégrer d'abord ou conjointement les modules de la PR #1. Ne pas mesurer le « succès auto-rig » avec les seules métriques synthétiques. Le contexte initial ci-dessous est conservé.

# Passation Codex (2026-10-26)

## Situation
Dépôt public `goldaj/vtube-physics-lab` créé par propriétaire, initialement README/LICENSE. `develop` initialisée, cadrage, architecture, plan et journal. L'incubateur possède deux idées proches : `jeux/vtube-physics-lab.md` et `ia-et-multimedia/live2d-remote-lab.md`. Elles sont unifiées **dans ce dépôt**, pour ne pas multiplier les projets couvrant AI Replay et Physics Lab.

## Fonctions retenues
AI Replay, Auto Demo, VTS Simulator, Physics Lab; téléphone sans caméra ni PC connecté après publication/download (mode offline); physics ajustable. 2026-10-26 : le propriétaire ajoute explicitement des **vêtements 2D interchangeables avec adaptation de la déformation et de la physique sans rig manuel**. Dans les vieux échanges retrouvés, cette exigence n'était pas attestée mot à mot. C'est un objectif de R&D, pas une capacité existante.

## Source de vérité technique
- docs/AUTO_CLOTHING.md : état de l'art + H0-H4, transfert de déformations et repères.
- docs/EXPERIMENTS.md : tests falsifiables, métriques de stabilité et coût manuel.
- docs/TASKS.md : phases sans dispersion.
- docs/CHATGPT_PROJECT_HISTORY.md : verbatim authentique et résumés anciens non verbatim.

## Sécurité
Ne pas ajouter Cubism Core propriétaire, `.moc3` tiers ou assets personnels dans Git. Pas de connexion automatique à VTube Studio (autorisation). Le harnais ne prouve ni rendu réel Cubism, ni bonne déformation d'un vrai vêtement.

## Convention
Branches `feat/*`, PR brouillon vers develop, tests continus; Codex peut reprendre avec références commits, succès CI et commandes exactes à compléter à mesure du développement. Ne pas fusionner sans revue.

## Premier code écrit / revue CI
- [PR #1](https://github.com/goldaj/vtube-physics-lab/pull/1) : `feat/replay-clothing-spike`, corps synthétique, vêtements interchangeables par PNG/canvas, paramètres et replay JSON versionné.
- [Actions CI](https://github.com/goldaj/vtube-physics-lab/actions/runs/40372532646) : **8 tests Node + syntaxe verts** après ajout du fichier `web/app.mjs`. L'exécution de base 40372132724 a échoué **uniquement car web/app.mjs n'avait pas encore été ajouté**, pas à cause des algorithmes; vérifié dans les logs.
- Aucun test navigateur manuel, smartphone, ni vrai modèle Live2D ou VTS exécuté à cette date. La géométrie d'un vêtement PNG reste un benchmark sur corps synthétique.
- L'idée Live2D Remote Lab décrivait aussi **audio distant** et **connexion hors réseau local**; contexte complet transféré dans `docs/LEGACY_LIVE2D_REMOTE_LAB.md`, sans affirmer que ces fonctions sont déjà codées.
- Ne pas oublier `docs/AUTO_CLOTHING.md` : le transfert de déformation vers vraie peau / ArtMeshes reste un problème non résolu. Voir aussi PSD2Live et ses capacités déjà proches de l'auto-rig.

## Shell mobile PWA (essai code)
- `sw.js` intercepte uniquement des ressources statiques **allowlistées**, aucun asset personnel, et met en cache les modules du laboratoire. `manifest.webmanifest` décrit l'app autonome.
- Enregistrer le service worker sous HTTPS ou localhost. **Aucun test sur vrai téléphone ou lancement offline exécuté** pendant cette session; la présence du code PWA ne suffit pas à démontrer cette fonction. Ne pas promettre sauvegarde automatique des modèles ni sync cloud.

## Exécution rapide
- Windows : depuis la racine du ZIP de la PR, `python -m http.server 8000`, puis `http://localhost:8000/web/`.
- Tests Node 22 : `npm run check && npm test`.
- PR en brouillon avec README et démonstrateur; issues QA #2, vêtements #3, intégration Cubism/VTS #4, mobile/audio #5.
- `sw.js` contrôlé syntaxiquement dans le script check; fonctionnement réel du cache offline **à tester**.
