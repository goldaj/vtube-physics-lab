# Chronologie du projet VTube Physics Lab et Live2D Remote Lab

## 27 décembre 2026 · Mouvement du fond de la coiffure

- **Propriétaire** — Le résultat lui paraît satisfaisant dans l’ensemble. Le fond des cheveux lui semble encore plus fixe et compact que l’avant.
- **Assistant** — Isole le volume arrière, densifie la surface dans ses triangles, fait suivre les raccords et accroche des mèches libres à une surface existante. Écarte un premier réglage qui retournait des triangles lors d’une secousse forte. Compare le corps du panneau à mouvement de tête identique.
- **Portée** — Synthèse par rôle des échanges accessibles. Heures non garanties, sorties brutes, réglages du personnage et fichiers privés exclus. [Passation](HANDOFF.md) et [guide](../tools/wardrobe/hair/README.md#assouplir-le-volume-arrière).

## 26 décembre 2026 · Attaches des cheveux

- **Propriétaire** — Demande d’assouplir une coupe et de donner des trajectoires distinctes aux mèches. Souhaite réutiliser un outil ou en créer un, dans la continuité des vêtements. Souligne ensuite la nécessité de suivre correctement la tête pendant les rotations.
- **Assistant** — Reprend les lectures du maillage animé, les principes d’inertie et les formats de mesure existants. Ajoute l’atelier des cheveux, les deux lecteurs et un contrôle de leurs résultats. Le profil de production, ses raccords et le contrôle de l’œil restent dans le dépôt du personnage.
- **Portée** — Synthèse datée du fil accessible. Pas de transcription des heures non garanties, de médias ou de sorties brutes. [Passation](HANDOFF.md) et [guide](../tools/wardrobe/hair/README.md).

## 26 décembre 2026 · Trajectoires et tissus

- **Propriétaire** — Après l’essai des mains, demande des bras plus naturels, la vérification à nu et habillée et des outils documentés dans le référentiel commun. Autorise les captures privées uniquement hors GitHub.
- **Assistant** — Maintient le montage Live2D dans ce fournisseur, ajoute un mode articulé à l’exemple, un choix d’interpolation dans le studio et une trace de six points réutilisable. Le comparateur générique relève du référentiel commun.
- **Couverture** — Synthèse du tour disponible, sans horodatage individuel fiable. Captures, données du modèle, identifiants et sorties d’outils exclus. [Résultats et reprise](HANDOFF.md).

## 26 décembre 2026 · Reprise des bras après les premiers essais

Journal synthétique du fil disponible. Les heures individuelles des échanges ne sont pas toutes disponibles. Aucune donnée privée, sortie brute, ni illustration du personnage.

- **Propriétaire** — Le choix du geste fonctionne. Les mains sortent mal de la manche rose, les articulations et le rendu de peau du salut et du poing sont peu convaincants. Demande une référence dessinée, un haussement plus crédible et la vérification des superpositions. Les jambes posent moins de problèmes.
- **Propriétaire** — Précise que les pouces doivent être vers l’extérieur au haussement et sur la paume seule, puis insiste sur les détails de toutes les scènes.
- **Assistant** — Étudie les articulations et la pose de la main. Ajoute au Lab le poignet déformable, le tracé du revers, l’ajustement des manches, le retrait des fragments d’une poche, la projection des repères peints et les contrôles de parité. Les dessins et courbes propres au modèle restent dans le dépôt consommateur. Les essais de lecture technique ne valent pas validation artistique par le propriétaire.

## 26 décembre 2026 · Gestuelle générique

Résumé du fil disponible par rôle. Horaires individuels incomplets. Illustrations, données privées et sorties brutes exclues.

- Propriétaire — valide le dressing et demande des gestes de corps entier choisis par le modèle, compatibles avec toutes les pièces. Demande de commencer par les propositions.
- Assistant — propose un corps articulé commun, 24 gestes dont six pilotes et des outils séparés du personnage.
- Propriétaire — approuve ces choix et la gestuelle indépendante du visage. Demande les deux backlogs sur develop puis tout l’outillage et les P0 avec tests.
- Assistant — part de 3b809a0 et inscrit [l’ordre de réalisation](GESTUELLE.md) dans le [suivi](TASKS.md).
- Assistant — publie le programme `9ead058` sur develop. Réalise [les outils partagés](../tools/wardrobe/gesture/README.md) et le [skill](../skills/live2d-gesture/SKILL.md). Vérifie les deux lecteurs sur une géométrie synthétique et sur le modèle du consommateur. La recette hors ligne utilise un navigateur et un émulateur. Aucune session VTube Studio ou acceptation humaine de ces gestes n’est attestée.

## 23 décembre 2026 · Méthode de recherche et réemploi

Résumé par rôle du fil disponible, sans reconstitution des horaires.

- **Propriétaire.** Demande cinq skills génériques réutilisables, leur documentation et leurs tests, la préservation des outils et l’application de GOLD-R&D au Lab. Confirme l’orthographe de la norme.
- **Assistant.** À partir de [9e200c0](https://github.com/goldaj/vtube-physics-lab/commit/9e200c04ff2b81ef618a0d1ee91c34309dde8b97), organise les protocoles et les preuves, référence les études antérieures et ajoute des contrôles de non-régression. [Registre](../research/README.md) · [audit technique](../research/studies/mesh-report-audit-01/report.md) · [réemploi](ARCHITECTURE.md#réemploi-des-outils). Aucune nouvelle fabrication ou campagne sur un avatar.

## 22 décembre 2026 · Ouvertures et empilement

Résumé des messages accessibles du fil Jade. Horaires individuels incomplets. Images, données privées et résultats bruts exclus.

- Utilisateur — le bord des socquettes passe devant les jambes à l’ouverture. En Cozy sans socquettes, les pieds passent devant les chaussures roses. Revérifier les assemblages.
- Assistant — [coupe du revers et façade ajourée](../skills/live2d-outfit/references/formats.md#envelopper-un-membre) ajoutées à l’atelier. L’application hôte garde le choix des panneaux et l’ordre de rendu. 18 tests Node et 28 tests Python réussis dans le Lab. Intégration du profil Jade v60 et contrôle du catalogue mobile sur le poste, validation sur le téléphone du propriétaire ouverte.

## 22 décembre 2026 · Extension par calques et barrettes

Extrait résumé du fil Jade. La date de travail et les mesures sont disponibles. Les heures individuelles des échanges, les médias, les configurations et le détail des sorties techniques restent hors du journal.

- Utilisateur — fabriquer la première proposition rose, conserver les deux autres, rendre chaque couche sélectionnable, dissocier la décoration de la coupe et réutiliser les outils du Lab. Chronométrer la fabrication avec rig et animations et relever l’évolution du quota.
- Utilisateur — détailler la passation finale pour le prochain agent.
- Assistant — [processus d’extension](../skills/live2d-outfit/references/formats.md#étendre-une-garde-robe-existante), barrette à sélecteur indépendant, contrôles et [mesure v59](auto-clothing/06-MESURES-FABRICATION.md#jade-v59). Les dessins, animations et lecteurs restent dans le projet du personnage.

## 21 décembre 2026 · Intégration de la dynamique aux tenues habituelles

Extrait du fil Jade résumé, sans horodatage individuel, médias ni données privées.

- Utilisateur — adopter le gilet dynamique pour Cozy, retirer le choix séparé, adapter toutes les autres tenues et distinguer l’outillage générique des données de Jade sur les deux branches develop.
- Utilisateur — conserver directement la version présente dans l’application.
- Assistant — ajout de la [déformation secondaire](../tools/wardrobe/README.md) et de tests synthétiques dans le Lab. L’export du modèle, les paramètres de chaque vêtement et la migration du sélecteur relèvent de Jade.

## 21 décembre 2026 · Intégration dans une tenue séparée

Extrait du fil Jade et réponse résumée. Heure des messages non relevée. Les traces, les images de l’application et ses réglages restent locaux.

- **Utilisateur** · « Tu peux me créer une nouvelle tenue dans l'application Test dynamique, puis mettre ce que tu viens de faire dans develop dans ce nouvel encart, sans toucher aux tenues existanes. Comme ça on est sûr de ne pas casser l'actuel. »
- **Assistant** · Les trois variantes de l’[étude](../experiments/hiver-v57/README.md#essai-dans-jade-pour-android) ont rejoint Jade sur `develop` avec une sélection indépendante et un rejeu du geste. B est le réglage de départ choisi par Codex. L’avis du propriétaire reste ouvert.

## 21 décembre 2026 · Comparer le gilet d’hiver en mouvement

Extraits du fil de Jade et synthèse de la réalisation. Les horaires individuels ne sont pas établis. Les journaux de calcul bruts, les images de l’avatar, les sorties des logiciels et la configuration du poste restent locaux.

- **Utilisateur** · « Ok je valide ton plan. On va partir sur le gilet d'hiver de Jade pour commencer. » Demande une découpe des vêtements selon le besoin, un film de trois variantes comparées à l’actuel et une démarche scientifique reproductible. Il choisit une branche dédiée de Jade et un répertoire dédié sur `develop` du Lab. Cette décision ouvre une branche expérimentale temporaire dans Jade, distincte des deux branches permanentes.
- **Utilisateur** · Autorise les outils locaux, les MCP et les lignes de commande, signale les logiciels déjà ouverts et demande de réutiliser leurs instances.
- **Assistant** · Fige le [protocole](../experiments/hiver-v57/protocole.md), initialement à `d665382`, puis l’amende à `a8bf570` avant le réglage dynamique. Sépare les parties du gilet, corrige les réserves et les poignets, exporte les formes et calibre les trajectoires. Conserve les dessins et les paquets sur [la branche de Jade à 7d7be59](https://github.com/goldaj/jade-vtuber/tree/7d7be59c5eae244d27a9d202cb8e3df220d507b5/jade-modeling/recherche/hiver-v57). Fournit le montage de 53 secondes, le lecteur local par paires et [les résultats L1](../experiments/hiver-v57/resultats.md). Le jugement visuel et le choix d’intégration restent au propriétaire. Aucun changement de version.

## 21 décembre 2026 · Recherche sur le réalisme des vêtements

Échange disponible dans le fil de Jade, première question citée, demande complémentaire et réponse résumées. Les heures individuelles ne sont pas établies. Les données privées, les échanges intermédiaires et les sorties brutes des outils sont exclus.

- **Utilisateur** · « est-ce qu'on peut utiliser le Neuro Deformable Optimizer de l'université de Dalian (ou recoder une version simplifiée) afin de donner un meilleur réalisme aux vêtements de Jade ? » Demande une étude complète et scientifique dans un répertoire dédié du dépôt et une synthèse dans le fil.
- **Assistant** · Identifie Neural Deformable Optimizer de Dalian et NVIDIA, étudie les sources et les droits, mesure le canal partagé du gilet v57 et compare plusieurs calculs sur des bandes synthétiques. Le [dossier](recherche/nedo/README.md) propose de tester d’abord le signal puis une réponse indépendante du ruban. Cette piste n’a pas été appliquée au modèle.

## 21 décembre 2026 · Mesures de fabrication dans le Lab

Échange disponible dans le fil de Jade. Question reproduite et réponse résumée. Les heures individuelles des messages ne sont pas établies. Les relevés du compte, les journaux bruts et les ressources privées sont exclus.

- **Utilisateur** · « tu as bien tout documenter, notamment les mesures en temps et en tokens, dans l'outil VTuber Studio Lab ? »
- **Assistant** · Vérifie que le bilan v57 décrivait la méthode et les retouches, tandis que le rapport local de Jade contenait les chiffres. Recalcule les écarts et ajoute au Lab le [tableau des mesures](auto-clothing/06-MESURES-FABRICATION.md). Le skill dirige les prochains relevés vers cette même page, avant l’intégration applicative.

## 20 décembre 2026 · Tenue d’hiver de Jade

Journal partiel des décisions du fil accessible. Les réponses sont résumées par rôle. Les images, données privées et compteurs de compte restent hors de ce dépôt.

- **Utilisateur** · Après validation des bras et mains, choisit la tenue d’hiver avec gilet sauge. Demande de supprimer les ornements encerclés, de reprendre les proportions sur la silhouette locale et de mesurer uniquement la fabrication, le rig et les mouvements.
- **Assistant** · Retire le motif entre les boutons et les feuilles sur les chaussons. Conserve la fleur de la poche. Mesure les attaches localement et trace douze pièces. Ferme les jours aux épaules et aux hanches au deuxième essayage. Réutilise les mains et le raccord du cou.
- **Assistant** · Ajoute des zones de déplacement pilotées par une sortie physique existante. Vérifie les poses et le modèle exporté, clôt la mesure avant intégration et communique le temps et la variation du quota en précisant l’arrondi. Le contrôle automatisé des deux courses est ensuite ajouté à l’atelier. L’essai sur un autre avatar reste différé.

## 20 décembre 2026 · Longueur des bras et taille des mains

Synthèse partielle du fil accessible. Pas d’heures individuelles reconstituées. Les images et données personnelles restent hors du dépôt.

- **Utilisateur** · Valide le raccord de dentelle et demande une proposition avant/après avec les bras légèrement plus courts et les mains plus petites pour les quatre tenues, après clôture du lot manches.
- **Assistant** · Compare la silhouette du modèle v55 au réglage proposé, à pose et cadrage constants. Garde les épaules et les manches fixes. Raccourcit de 6 % de l’épaule au poignet et réduit les mains de 10 % sur les deux axes.
- **Utilisateur** · « Ok nickel, fait ça, c'est validé de mon côté. »
- **Assistant** · Applique le réglage aux deux panneaux communs et vérifie les positions exportées par rapport à la proposition. Ajoute `limbFit` à l’atelier et précise dans le skill que cette réduction est déjà intégrée aux proportions de Jade v56.

## 20 décembre 2026 · Ajustement des manches et transmission au skill

Suite partielle du fil accessible. Pas d’horaires individuels disponibles. Captures et données de production privées exclues.

- **Utilisateur** · Valide presque tout sur la v54 et signale que les manches gothiques semblent désalignées avec les bras.
- **Assistant** · Mesure chaque côté et conserve les bras communs. Resserrer le bord de dentelle suffit à rétablir la coupe.
- **Utilisateur** · Demande de documenter tous les retours des retouches précédentes, de les prendre en compte dans le skill et d’adapter les outils pour les futures tenues.
- **Assistant** · Relie le [bilan du pilote](auto-clothing/05-ATELIER-TENUES.md#bilan-du-pilote) au diagnostic de coupe. Ajoute la mesure des marges, le resserrement progressif et le contrôle de portée. Corrige la lecture des UV après un essai d’export rejeté.

## 20 décembre 2026 · Membres partagés avec la tenue de départ

Synthèse partielle des échanges disponibles, sans horaires individuels. Captures, données locales, identifiants et sorties d’outils exclus.

- **Utilisateur** · Met les propositions d’hiver en attente, signale les bras mal raccordés, des lacunes sous les manches et des ombres sous les cheveux. Demande une passe sur les quatre tenues en limitant les essais.
- **Assistant** · Corrige les zones de recouvrement et les couleurs sous les mèches. Envisage d’abord un lissage séparé pour la robe verte.
- **Utilisateur** · Propose de reprendre les bases communes aussi sur la robe verte.
- **Assistant** · Partage les bras, dissocie les pieds et souliers, ajoute la substitution explicite de pièces de la tenue initiale au patron et contrôle leur ordre dans l’export natif.

## 20 décembre 2026 · Raccord du décolleté et harmonisation

Synthèse partielle de la suite du chat, sans horaires individuels reconstitués. Exclusion des captures, des identifiants privés et des essais techniques bruts.

- **Utilisateur** · Valide le lot précédent puis signale deux traces vertes en parure sur deux coiffures. Soupçonne le même défaut sur Local et le constate sur la robe gothique.
- **Assistant** · Isole la cause sur une pièce commune du buste et vérifie que les zones concernées sont identiques sur les variantes. Reprend les réserves de peau et compare les deux coiffures.
- **Utilisateur** · Demande d’adoucir la différence de teint entre le visage et le corps. Précise que toutes les tenues sauf la robe verte doivent être corrigées.
- **Assistant** · Prend la robe verte comme référence. Transmet la correction aux pièces communes et aux matières recalées, ajoute une vérification des panneaux affectés et garde la géométrie exportée.

## 20 décembre 2026 · Variante sur un rig existant

Résumé partiel des décisions de la suite du chat. Pas d’heures individuelles disponibles pour tout le lot. Les images, le paramétrage du poste et les essais figuratifs restent privés.

- **Utilisateur** · Fournit un dessin et demande de le raccorder au rig actuel. Souhaite pouvoir changer la ressource à l’avenir. Réserve cette variante au poste concerné.
- **Assistant** · Mesure les repères et vérifie que les maillages couvrent la nouvelle matière. Crée la commande `material` et compare les raccords dans le moteur natif. Conserve les dessins et les paquets personnels hors du Lab.
- **Utilisateur** · Précise après clarification qu’une déconnexion ou un fichier absent doit masquer ce choix. Le menu appartient à l’application cliente.
- **Assistant** · Isole la fabrication dans le Lab et les contrôles de disponibilité dans l’application. Les essais sur un autre avatar et la vérification des animations restent différés.

## 20 décembre 2026 · Retoucher une partie du dessin

Relevé partiel de la suite de la conversation, sans horaires individuels ni ressources personnelles. Le journal de Jade conserve les décisions propres au personnage.

- **Utilisateur** · Valide le premier lot et souhaite une silhouette cohérente entre la parure et la robe verte. Demande à examiner deux rendus de la parure avant la suite.
- **Assistant** · Compare les deux études sur le même avatar. Écarte les changements involontaires du visage et des membres en utilisant une autre feuille uniquement pour les pièces désignées.
- **Utilisateur** · « pour la version sous-vêtement, prends la version de gauche. » Demande de réserver l’autre étude pour un échange ultérieur.
- **Assistant** · Retient quatre pièces sur vingt-deux, corrige le raccord sous les bras et réexporte le modèle depuis la session de l’éditeur déjà ouverte. Ajoute `revise` pour rendre l’opération reproductible. Les tests synthétiques du Lab restent séparés de la recette du modèle par son propriétaire.

## 20 décembre 2026 · fabrication sur Jade

**Utilisateur.** Demande de supprimer les branches de travail locales et distantes juste après leur fusion dans `develop`, une fois le travail en cours terminé.

**Assistant, synthèse.** Les trois anciennes branches de travail du Lab sont déjà intégrées. Demande si la consigne s’étend aussi à ce dépôt.

**Utilisateur.** « Oui, ne garder que main et develop dans les deux dépôts ».

**Assistant, synthèse.** Inscrit cette consigne dans les deux projets et vérifie les historiques avant suppression. Les références du prototype et des deux études restent accessibles dans l’historique de `develop`.

**Complément de fin de lot.** Le propriétaire demande une seule application Jade, toutes les branches du dépôt Jade dans `develop` et une mise à jour dans l’application après l’intégration de chaque version. L’assistant a testé la continuité de la signature et l’installation de la 2.2.0 par-dessus la 2.1.0. Les contrôles du Lab distinguent le fondu d’une expression et le réglage de sa commande. Les échanges d’origine sont résumés dans [le journal de Jade](https://github.com/goldaj/jade-vtuber/blob/develop/docs/operations/handoffs/2026-12-20-codex-jade-unifiee.md#échanges-accessibles), sans les réglages du poste.

**Utilisateur.** « Ok, tu as mon feu vert. Je valide la robe verte par défaut et les pieds nus en sous-vêtements. » Souhaite voir les premiers rendus, avancer en autonomie et garder l’essai sur un second humanoïde pour plus tard. Il privilégie plusieurs vêtements concrets sur Jade.

**Assistant, synthèse.** Présente les premières études du dessin de travail. Distingue la préparation artistique du rig et de la recette native.

**Utilisateur, synthèse des retours successifs.** Retenir la plus petite coupe et supprimer l’effet de double épaisseur. Restaurer les volumes de la référence et faire varier la transparence du tissu du haut. Éviter les brillances humides et les plis artificiels. Affiner les détails du soutien-gorge.

**Assistant, synthèse.** Reprend la matière mate, les bordures, les ombres et les attaches, en gardant les sources d’inspiration privées. Ces échanges ordonnés couvrent le début de la fabrication. Les heures individuelles absentes, les fichiers personnels et les transcriptions techniques sont exclus.

**Utilisateur.** Après les premières études, « on peut partir sur ce dernier dessin. Il est parfait. » Autorise la prise de contrôle, demande de privilégier outils locaux, MCP et ligne de commande. Précise « j'avais déjà ouvert cubism, il ne faut pas l'ouvrir 2 fois ».

**Assistant, synthèse.** Réutilise ensuite la session de l’éditeur pour le lot de vêtements. Présente un premier dessin gothique puis reprend la coupe et la lumière.

**Utilisateur, synthèse.** Les bras donnent une impression de disproportion. « en fait le carré fait trop carré parfait ». Demande les boucles près des pointes des oreilles, légèrement rapprochées, puis plus bas sur la fourrure blanche.

**Assistant, synthèse.** Réduit les manches et arrondit les coins du col. Réutilise les bras et le cou du modèle et déplace les attaches. Présente les vues avec les deux coiffures.

**Utilisateur.** « top » après le déplacement des bijoux.

**Assistant, synthèse.** Monte le lot, réexporte et contrôle les pièces, corrige les bretelles et l’ourlet, prépare Config et un paquet VTS séparé. Livre les outils et le skill. Les validations de dessins et les essais de pose sont distingués d’une recette animée. Cette suite couvre les échanges disponibles, sans les images privées ni les messages techniques. Les horodatages individuels manquants ne sont pas reconstitués.

## 20 décembre 2026 · atelier de vêtements 2D

**Utilisateur, synthèse du message initial.** Préparer le terrain, annoncer le moment où tout est prêt, puis réaliser un skill Codex pour GPT 6.3 Astra et des outils locaux déterministes qui économisent les tokens. Conserver le Lab générique pour d’autres humanoïdes. Prendre Jade comme pilote, avec une base en sous-vêtements assortis, la robe verte existante et le choix de tenue dans Config. Développer sur `develop` dans le Lab et dans Jade. Reporter le dressing. La première création reprend la description par Jade d’une robe noire rétro gothique chic, détails rouge sang et argent, collants et bottines.

**Assistant, synthèse.** Identifie les dépôts, les différences de générations Live2D et les zones à reconstruire. Étudie les tutoriels de découpe et réimport. Prépare le poste et les vérifications. Propose d’abord d’éviter toute image de la tenue de base entre deux robes.

**Utilisateur, précision verbatim.** « pas grave si on fait apparaître les sous vêtements pendant une image, le temps du changement. C'est même pour ça qu'on lui mets des sous vêtements »

**Assistant, synthèse.** Corrige le critère de transition. Une image de base est acceptable. Les anciennes et nouvelles robes ne doivent jamais se superposer.

**Utilisateur, précisions successives résumées.** S’inspirer de la coupe 3D avec une matière plus réaliste et des détails plus fins. Conserver les volumes de Jade visibles dans le tissu et en améliorer la lecture à l’avant comme à l’arrière. Rappelle puis fournit de nouveau la référence textile initiale.

**Assistant, synthèse.** Retrouve la comparaison 3D et confirme que l’image fournie correspond à la référence du 16 décembre. Retient le relief et les plis de la référence pour l’avant, la coupe 3D pour le dos, la palette de Jade pour les deux. Consigne les critères, les contrôles effectués et la prochaine action dans le [backlog](auto-clothing/05-ATELIER-TENUES.md) et la [passation](HANDOFF.md).

**Utilisateur, seconde référence résumée.** Fournit une image pour les plis, la fluidité du tissu et le relief du dos. Maintenir le design et la couleur de la culotte de Jade.

**Assistant, synthèse.** Distingue la coupe et la palette 3D des indications de matière des deux références. Ajoute un contrôle spécifique du dos à T05. Les deux images restent dans l’atelier privé.

**Couverture.** Échanges accessibles de la préparation, dans l’ordre, résumés par rôle sauf citation signalée. La date est celle du travail. Les horaires individuels non attestés, images, chemins privés, identifiants, secrets et sorties brutes sont exclus. Les conversations absentes et la discussion 3D complète ne sont pas reconstituées.

**Attention : archive partielle.** Les anciennes conversations complètes ne sont pas disponibles ici; seuls quelques extraits résumés ont pu être retrouvés. Ne pas inventer de transcript intégral ni d'horodatages.

## 2026-09-13 (récupération mémoire, résumés non verbatim)
**Utilisateur (résumé non verbatim) :** modèle VTuber piloté par IA sur PC; téléphone sans caméra, affichage via fichiers publiés/cloud, fonctionnement autonome après téléchargement; correspondance des paramètres VTube Studio.
**Assistant (résumé non verbatim) :** propose Live2D Remote Lab modes AI Replay, Auto Demo, VTS Simulator et Physics Lab, publication/versions, rejoue de paramètres IA et physique modifiable.
**Assistant (résumé non verbatim) :** constate que viewers/riggers/renderers existent déjà; différenciation sur versioning PC→cloud, replay IA et interface adaptée; ne pas recoder le renderer.
**Limite :** aucune demande de vêtements sans rig manuel explicitement retrouvée dans ces extraits.

## 2026-10-26 — Origine et sortie de l'incubateur

**Assistant (résumé reconstruit, non verbatim) :** Le propriétaire a créé le dépôt autonome goldaj/vtube-physics-lab puis demandé d'y reprendre un projet auparavant décrit dans l'incubateur. Cadrage historique : essais de paramètres physiques du modèle Live2D, animations synthétiques sans caméra, comparaison de presets et mesures. Le présent transfert conserve une hypothèse produit, pas une validation scientifique ni un résultat.

**Passation :** la fiche conceptuelle complète est [le cadrage initial](PROJECT_INTENT_FROM_INCUBATOR.md). L'ancien fichier de `goldaj/projects-incubator` a été retiré de l'index, mais demeure dans l'historique Git. Ne pas relancer un second projet concurrent dans l'incubateur.

**État du transfert :** documentation contextuelle uniquement. Aucun benchmark, preuve de faisabilité, conformité des SDK, fonctionnalité opérationnelle ou test ne découle automatiquement de cette passation. Consulter l'état du code actuel avant de déclarer un avancement.

## 2026-10-26 — nouvelle exigence utilisateur (verbatim visible)
> On n'avait pas aussi une notion d'avoir des vêtements interchangeables qui s'adaptent à la physique ? On le dessine en 2D et le lab le fait s'adapter pour qu'il n'y ait pas besoin de le rig ou autre.
> On garde ça dans un coin de la tête si c'était pas explicite jusqu'à aujourd'hui
> Bref je t'ai coupé, tu peux reprendre avec ces nouvelles informations à prendre en compte.

**Assistant (résumé non verbatim) :** confirme l'ajout à l'étude auto-vêtement, refuse d'affirmer que l'idée était déjà attestée. Envisage transfert de déformation du corps, contraintes/physique secondaires, test T-shirt simple et comparaison à l'état de l'art Live2D/PSD2Live. Poursuit la création du dépôt.
**Pas de secrets, modèles privés, screenshots personnels ou exports de l'utilisateur recopiés sur GitHub.**

## 2026-10-26 — Première session d'implémentation
**Assistant (résumé non verbatim)** : initialisation `develop` puis branche `feat/replay-clothing-spike` et [PR #1](https://github.com/goldaj/vtube-physics-lab/pull/1). Écriture d'un schéma de rejeu déterministe sans caméra, simulation de ressort, repères corporels fictifs, maillage pour texture de vêtement, dessin/import/export PNG et UI.
**Preuve :** Node checks et huit tests réussis au workflow [40372532646](https://github.com/goldaj/vtube-physics-lab/actions/runs/40372532646). **Échec précédent 40372132724** dû à la référence prématurée au fichier `web/app.mjs` avant son ajout, corrigé par la tranche suivante.
**Limites :** pas d'essai sur vrai Live2D/SDK, pas de synchronisation distante/mobile autonome encore démontrée.
**Préservation historique :** copie intégrale de la fiche enrichie `live2d-remote-lab.md` dans `docs/LEGACY_LIVE2D_REMOTE_LAB.md`, notamment audio distant et connexion hors Wi-Fi.

**Assistant (résumé de la même session, non verbatim)** : ajoute un cache PWA limité au shell et manifeste pour préparer le laboratoire sans réseau après chargement; ne revendique pas de test offline smartphone ni de persistance de données utilisateur.

## 2026-10-26 — Fin de session et coordination Codex
**Assistant (résumé non verbatim)** : consolide le dépôt sous une PR en brouillon, conserve le contexte de l'idée Remote Lab enrichie, ajoute service worker et manifeste, crée des issues de QA / recherche vêtements / Cubism-VTS / mobilité-audio. L'incubateur [PR #4](https://github.com/goldaj/projects-incubator/pull/4) a été fusionnée ; la fiche VTube Physics côté Jeux était déjà absente sur main. Un point d'entrée `docs/CODEX_ACTIVE_WORK.md` a été ajouté sur develop. Aucun test visuel navigateur ni compatibilité réelle Live2D n'ont été revendiqués.


## 2026-10-27 — Programme auto-clothing humanoïde extensible : demande explicite du propriétaire

**Utilisateur (verbatim exact, message de la présente conversation ; heure du message non attestée)** :

> Sur un modèle humanoïde tout simple, sur des tests avec plusieurs corpulences du moment que ça colle avec un modèle humanoïde simple, on colle une vêtement simple du type humain normal ; robe, t-shirt, pull, pantalon, short, jupe, ce genre de choses, on veut que ça s'adapte automatiquement pour toutes ces combinaisons.
> Détails les étapes pour arriver à ça. Pour chaque étape, détails les sous étapes.
> Pour chaque sous étapes, tu détailleras les sous-sous-étapes trop proches d'actions simples. S'il faut émettre des hypothèses parce que tu n'as pas tous les détails, tu expliciteras t'es hypothèses. Et ensuite tu documenteras tout ça dans le github à l'attention de celui qui prendra le relai pour les développements.
> En exemple de modèle tu peux prendre ce que tu veux, par exemple un model vtubestudio par défaut ou même Jade puisqu'elle est humanoïde. Ou encore un truc créé de zéro. Comme tu veux.
> Mais l'idée à la fin c'est que ça doit coller avec un modèle vtubestudio qui sera animé en 2D, hypothétiquement sans vêtements (en sous vêtements) par-dessus lesquels on plaquera proprement les vêtements qu'on propose avec ce studio (et n'importe quel vêtements à terme) et qui s'adaptera tout seul au modèle.

**Utilisateur (verbatim exact, précision apportée avant fin du travail)** :

> Ne te limite pas à 6 familles de vêtements, à terme il n'y a pas de limite. Ça c'est juste une étape parmis d'autres

**Assistant (résumé non verbatim du travail effectué le 27/10/2026)** : création d'une branche **documentaire autonome** « research/gpt6-universal-auto-clothing-plan-20261027 » et de la [PR #7](https://github.com/goldaj/vtube-physics-lab/pull/7) ciblant « feat/replay-clothing-spike » (PR #1), indépendante de la PR #6 consacrée aux mesures. Le plan comporte 14 grandes étapes E0–E13, 56 sous-étapes et 224 actions directement réalisables, les hypothèses, risques, interfaces et protocole d'évaluation. La capacité à traiter de nouveaux vêtements **non vus** sans code de famille ni rig vestimentaire manuel est l'objectif central ; les six catégories proposées sont seulement les fixtures initiales. Des contraintes d'accès aux ArtMeshes VTS, de licence et de donnée sous-déterminée sont explicitées. **Aucun code, prototype d'auto-adaptation généralisée, benchmark nouveau ni essai sur véritable avatar Cubism/VTS réalisé pour cette PR documentaire**. Aucune fusion dans « develop », Jade ou les projets Hyperliquid.

**Documentation Codex à relire en priorité** : docs/auto-clothing/00-PRODUCT-CONTRACT.md, 01-BACKLOG-E0-E6.md, 02-BACKLOG-E7-E13.md, 03-EXPERIMENT-DESIGN.md, 04-CODEX-HANDOFF.md, puis les pointeurs ajoutés à AGENTS.md, AUTO_CLOTHING.md, TASKS.md, HANDOFF.md et CODEX_ACTIVE_WORK.md. Les anciens échanges complets ne sont toujours pas prétendus exhaustivement archivés.



## 2026-10-27 — Demande de nouvelle contribution pré-Codex, sans filtrer les dépôts avec PR

**Utilisateur (extrait verbatim de la conversation courante, heure du message non attestée)** :
> Je vois pas pourquoi tu cherches des repos sans PR. Tu peux tout à fait avoir des PR dessus.
> [...] Tu vas faire tes propres PR comme on l'a fait sur toutes les autres discussions du projet [...]
> [...] tu vas prendre le sujet sur lequel tu as le plus de pertinence du moment que tu n'interviens pas sur les branches sur lesquelles Codex intervient pour le bot Hyperliquid. Tout le reste est ok en fait, si t'es pertinent vas-y, qu'il y ait une PR dessus ou pas.

**Assistant (résumé non verbatim)** : a choisi ce dépôt pour une contribution complémentaire scientifiquement mesurable et autonome. Branche dédiée `research/gpt6-garment-quality-20261027`, [PR #6](https://github.com/goldaj/vtube-physics-lab/pull/6) **brouillon stacké sur PR #1**, sans merge. Deux modules de métriques et benchmark synthétiques, CLI JSON, 13 tests nouveaux prévus, protocole `docs/GARMENT_QUALITY_BENCHMARK.md`. Les preuves finales doivent provenir des statuts CI de la branche ; les seuls **10 tests indépendants de géométrie** ont été exécutés localement et réussis pendant cette session avant publication. Aucun moteur Live2D/Cubism, modèle utilisateur, compte VTS, tenue réelle ou mesure de qualité perceptuelle n'a été exécuté. Des essais manuels et une évaluation humaine distincte restent nécessaires. Ce texte est une trace de la présente contribution, pas une reconstruction de l'historique privé du projet.


**Assistant (suite du 27/10/2026, résumé non verbatim)** : CI spéciale dédiée aux contributions `research/*` ajoutée uniquement sur la branche GPT6, car le workflow initial ne se déclenchait que sur `develop/main/feat/*`. La CI a d'abord validé 21 tests mais échoué à parser le rapport à cause de l'en-tête `npm run`. Après correction par `node tools/run-garment-quality.mjs`, les deux workflows de vérification ont réussi : [push](https://github.com/goldaj/vtube-physics-lab/actions/runs/40569803592) et [PR](https://github.com/goldaj/vtube-physics-lab/actions/runs/40569815948). Le seul usage est **synthetic-only**, et l'absence de mesure qualitative sur avatar réel reste explicite. La PR #6 est toujours indépendante, en brouillon et non fusionnée.
