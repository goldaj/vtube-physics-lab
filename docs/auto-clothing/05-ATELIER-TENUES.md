# Atelier de tenues Live2D · backlog de réalisation

## Extension du 22 décembre 2026

Le [profil d’extension](../../skills/live2d-outfit/references/formats.md#étendre-une-garde-robe-existante) ajoute un état à un sélecteur animé sans rejouer les anciennes découpes. Sur Jade v59, la séparation de la décoration et le réglage de la largeur par hauteur ont été éprouvés avec un PSD de 14 calques, 9 contacts et 8 813 nouveaux sommets. Le même patron redonne le même CMO3. Le contrôle Core couvre 90 états et poses, dont 72 comparaisons avec l’ancienne géométrie à déplacement maximal nul. Le [relevé](06-MESURES-FABRICATION.md#jade-v59) exclut la publication. La validation visuelle sur le téléphone et le transfert à un autre avatar restent ouverts.

**20 décembre 2026 · Premier lot réalisé sur Jade r21 v51.** [Outillage](../../tools/wardrobe/README.md) · [Skill](../../skills/live2d-outfit/SKILL.md) · [Passation](../HANDOFF.md) · [Journal](../CHATGPT_PROJECT_HISTORY.md) · [Modèle et intégration](https://github.com/goldaj/jade-vtuber/blob/develop/docs/operations/handoffs/2026-12-20-codex-tenues-live2d.md)

## Bilan du pilote

**21 décembre · Gilet d’hiver en mouvement, T12.** Le [pilote L1](../../experiments/hiver-v57/README.md) et ses [résultats](../../experiments/hiver-v57/resultats.md) comparent la v57 à trois propositions avec 16 pièces hivernales. Le profil de coupe et l’export résident dans la branche d’étude de Jade. Pour une prochaine tenue, inspecter le contenu de chaque calque avant de lui attribuer une inertie. Prolonger la matière cachée, séparer les extrémités, garder le nœud et les motifs fixes relativement à leur parent et vérifier les réserves aux deux extrêmes. Contrôler la cadence dans le lecteur cible. Les seuils de cette expérience ne sont pas des constantes universelles.

**21 décembre · Dynamique en mouvement.** La [sonde NeDO sur le gilet v57](../recherche/nedo/02-jade.md) distingue l’amplitude forcée du rig et l’étendue réellement observée sur six secondes. Les [essais proposés pour T12](../recherche/nedo/04-protocole.md) séparent l’influence de l’entrée, du nombre de commandes et du solveur. La validation visuelle reste ouverte.

Le [suivi des temps et des jetons](06-MESURES-FABRICATION.md) commence avec la tenue d’hiver de Jade v57. La première mesure couvre la fabrication jusqu’au contrôle natif. Elle exclut l’intégration dans Jade.

**20 décembre · Jade v57, gilet et flanelle.** Le patron réutilise les bras et le raccord du cou et ajoute douze pièces. Le premier essayage a révélé des jours aux épaules et aux hanches. Le deuxième prolonge la matière sous les pièces mobiles. Les deux revers, les manches et les jambes suivent leurs donneurs. Les [zones de mouvement](../../skills/live2d-outfit/references/formats.md#animer-un-pan-de-tissu) des pans et du ruban réutilisent une sortie de la physique. Deux courses forcées dans le modèle exporté donnent des déplacements maximaux de 13,124 et 11,029 pixels de canevas. Une modification de l’atlas a exigé de recaler la matière privée. La portée visuelle des changements se limite au nouvel état. La recette en direct et le transfert à une autre silhouette restent à faire.

**20 décembre · v56 validée sur proposition visuelle.** Le [réglage d’un membre continu](../../skills/live2d-outfit/references/formats.md#ajuster-un-membre-continu) conserve le haut de manche, ajuste la longueur des bras et redimensionne chaque main au poignet. Les deux pièces communes de Jade ont été modifiées une seule fois. La comparaison de la pose neutre exportée avec l’avant/après donne un écart inférieur à 0,001 pixel du canevas pour les deux maillages. Les textures et le reste de la silhouette sont identiques. Réutiliser les mesures du modèle livré pour les prochaines manches et les gants.

**20 décembre · v52 à v55.** Les [retours de coupe et de matière](../../skills/live2d-outfit/references/raccords.md) font partie du skill et le [format de contrôle des bords](../../skills/live2d-outfit/references/formats.md#ajuster-un-bord-à-un-membre) fait partie du patron. Appliquer les contrôles utiles à la prochaine tenue de Jade avant de reprendre l’essai sur un autre humanoïde.

| Retour observé | Correction retenue | Réemploi au prochain vêtement |
|---|---|---|
| Parure en double, proportions et reflets | Petite coupe à fleurs validée, volume de la robe verte et tissu mat. Préserver les détails du dessin fourni. | Vérifier les silhouettes et les pièces masquées au début du dessin. |
| Col trop carré, bijoux décalés et bras disproportionnés | Adoucir le col et placer les attaches sur le blanc des oreilles. Garder les membres validés. | Vérifier l’implantation au cadrage d’usage. |
| Teint plus sombre, résidus de cheveux et taches sous les mèches | Refaire les réserves du buste et sélectionner les donneurs de couleur. | `underpaint`, `edge.minAnchor`, `tone`, contrôle des deux coiffures et des matières supplémentaires. |
| Traits d’aisselle, bras incomplets, souliers coupés | Bras communs, jambes découvertes partagées, pieds et souliers séparés du dessin v3. | `rig.replaced`, `pieces`, `seams`, contrôle de la tenue initiale dans le Core. |
| Manches trop larges après remplacement des bras | Resserrement progressif autour de la couture intérieure. Retirer le fragment de dentelle du corsage. | Contrôler chaque bord ajusté sur la pièce qui le porte et vérifier la portée par `impact`. |

Le recouvrement seul laissait passer une manche décentrée. Sur la robe gothique, les médianes initiales étaient d’environ 59 et 41 pixels de canevas au bord extérieur. Dans l’export v55, les extrêmes de la bande contrôlée sont de 5 à 7 et de 5 à 6 pixels. Ces valeurs concernent cette coupe uniquement. Le contrôle des UV a aussi détecté une première déformation du motif lors de l’export. La forme ajustée et la grille de lecture de l’image sont désormais séparées.

**Suite du 20 décembre · couleurs et réserves communes.** Deux traces sur un panneau partagé ont été identifiées à partir de trois tenues. Le pilote dispose d’une [retouche à géométrie constante](../../skills/live2d-outfit/references/formats.md#corriger-une-couleur-sur-un-rig-livré). Le patron déclare une correction sélective de couleur pour la base de peau. Elle se propage à la matière locale. Pour les prochains vêtements de Jade, comparer le teint de la peau exposée au rendu de la robe verte sous le même éclairage, puis vérifier les deux coiffures et l’absence de teinte sur le vêtement. Les essais sur un autre humanoïde et la recette complète des animations restent différés.

Le périmètre actuel porte sur Jade. L’utilisateur a validé la dernière étude de la parure, les pieds nus, la robe verte initiale et le placement des bijoux dans la fourrure blanche. Il reporte la vérification des animations et l’essai sur une autre morphologie. Les essais fixes, les empreintes des fichiers liés et la sélection manuelle restent vérifiables.

| Cartes | État du périmètre actuel | Preuve et suite utile |
|---|---|---|
| T01 à T03 | Réalisé sur fichiers et lecteurs locaux | 121 ArtMeshes, 53 paramètres. Six combinaisons coiffure × tenue et 36 lectures de changement. La broche et les boucles font partie du MOC. L’ouverture et les fondus de VTS en session restent à observer. |
| T04 et T05 | Livré pour Jade | Deux PSD de 10 et 12 panneaux. Six maillages initiaux composites réservés à l’état zéro. La parure et la robe noire partagent le cou et les deux bras. La robe d’origine garde ses pixels. Aucune vue dorsale inédite n’est déduite des références. |
| T06 et T07 | Livré | Skill, contrôle des questions, contours, panneaux et raccords. Tests sur demande complète, demande imprécise et source éditable manquante. Les dessins restent dans le dépôt de leur modèle. |
| T08 et T09 | Réalisé pour les donneurs existants | 4 408 sommets ajoutés. Réexécution sans doublon. Le même CMO3 a été reconstruit en 27,3 s et réutilisé après contrôle en 0,43 s, sur le poste du propriétaire. La dynamique propre à un nouveau bord sans donneur reste à développer. |
| T10 et T11 | Livré | Parure, tenue gothique et choix manuel. 24 sélections rapides sur le Web, rechargement et indépendance de la coiffure. Le test PC charge les trois états. [Jade pour Android 2.2.0](https://github.com/goldaj/jade-vtuber/blob/develop/docs/operations/handoffs/2026-12-20-codex-jade-unifiee.md) réunit les tenues et l’éclairage AR. Le paquet signé remplace la 2.1.0 sur Android 13 émulé. |
| T12 | Partiel | L1 sur le modèle natif avec deux appuis statiques, le Web et le lecteur PC. Le paquet VTS séparé conserve 20 gestes, le repos, 3 expressions du visage et 15 groupes de physique. L2 en session et le téléphone physique restent à confirmer. |
| T13 | Skill installé et contrôlé | Validation de structure et relecture indépendante. À partir du patron à deux états, le montage des douze panneaux gothiques avec le cou et les bras existants rend les deux PSD et le CMO3 identiques à la livraison. La fiche de boléro est un test de dialogue. Reprendre le flux sur les prochains vêtements de Jade avant d’engager L3. |

**Prochaine création.** Repartir du patron intégré et de son modèle de référence, choisir les panneaux à réutiliser avec `pieces`, ajouter le nouvel état avec `compose`, vérifier les raccords et reconstruire. Le test sur d’autres humanoïdes, la validation animée, le dressing conversationnel et le choix spontané de tenue restent différés.

**Résultat attendu.** À partir d’une description et d’un humanoïde 2D déjà animé, Codex produit une tenue dessinée en pièces éditables, lui transmet les mouvements du modèle, l’exporte et montre son comportement. Le premier modèle est Jade. L’utilisateur choisit sa tenue dans **Config → Tenue**. La première création complète est la robe rétro gothique chic.

**Plan initial de T01.** Prouver sur une copie de travail que l’on sait ajouter, animer, masquer et réexporter un petit élément de la future tenue. Une broche testera la chaîne native à moindre coût. Elle ne validera ni les manches ni la jupe. Conserver le modèle d’origine et comparer le rendu broche cachée avant d’entreprendre le dessin complet.

## Ce qui existe et ce qu’il faut construire

| Périmètre | Point de départ vérifié | Travail attendu sur `develop` |
|---|---|---|
| [VTube Physics Lab](https://github.com/goldaj/vtube-physics-lab/tree/develop) | `7fc2184` intègre le prototype, les mesures et la recherche via [#7](https://github.com/goldaj/vtube-physics-lab/pull/7). Les branches #1 et #6 sont déjà dans son historique. | `tools/wardrobe/` pour les outils, `skills/live2d-outfit/` pour le skill Codex, tests et exemples synthétiques. |
| [Jade VTuber](https://github.com/goldaj/jade-vtuber/tree/develop) | [`3c8195e`](https://github.com/goldaj/jade-vtuber/commit/3c8195e1efef6d87902606156c200c39fb4be746), Jade adulte, deux coiffures, un export applicatif et un export VTube Studio distincts. | Profil et sources artistiques de Jade, CMO3 et exports compatibles, intégration de Config, tests et documents de reprise du modèle. |
| Poste de fabrication | Cubism 5.3.05 avec lanceur Turboism, PSD2Live 3.8.4, Krita et VTube Studio installés. Aucun essai en session pendant la préparation. | Réutiliser la session Cubism PRO configurée, vérifier le document actif, lancer les contrôles sur une copie. Conserver les réglages et le profil VTS installé. |

Cette tranche concrétise le [contrat](00-PRODUCT-CONTRACT.md) et les recherches [E0 à E6](01-BACKLOG-E0-E6.md) et [E7 à E13](02-BACKLOG-E7-E13.md). Les essais ciblés sur Jade ne soldent pas la campagne de [généralisation](03-EXPERIMENT-DESIGN.md). L’ordre de travail ci-dessous actualise la [passation d’octobre](04-CODEX-HANDOFF.md). Le dressing complet, le choix spontané de tenue par Jade et les modifications 3D restent pour plus tard.

## État initial de Jade

La référence est le [CMO3 r21 v50.1](https://github.com/goldaj/jade-vtuber/blob/3c8195e1efef6d87902606156c200c39fb4be746/jade-modeling/assets/live2d/r21_professional_art/working_v005/Jade_r21_v50_1_carre_long_fleuri.cmo3) matérialisé, empreinte SHA-256 commençant par `4ff88ce4b3b7`. Le dossier de livraison porte encore le nom v45.1. Lire les manifestes, les fichiers réellement chargés et leurs empreintes à chaque reprise.

| Sortie inspectée | Paramètres | Maillages | Gestes en plus du repos | Expressions | Atlas |
|---|---:|---:|---:|---:|---:|
| Application, `Jade_r21_mobile.model3.json`, v50.1 | 52 | 99 | 20 | 3 | 4 |
| VTS du dépôt, `Jade_r21_v45.model3.json` | 47 | 93 | 18 | 3 | 3 |
| VTS installé, profil historique | 47 | 93 | 14 | 2 | 3 |

- Le PSD du corps v45.1 fait 3 840 × 5 000 et celui du carré fleuri 3 840 × 4 160. Recaler les pièces avec `Sources.json` et leurs transformations dans le CMO3. Préserver le traitement de couleur de la [quatrième texture](https://github.com/goldaj/jade-vtuber/blob/3c8195e1efef6d87902606156c200c39fb4be746/docs/operations/handoffs/2026-12-05-codex-raccords-carre-r21.md).
- Au repos, le groupe `20_DRESS` est déjà invisible. Le torse, la jupe, les bras et les jambes chaussées visibles appartiennent à `10_HAIR_BACK`, qui contient aussi des éléments du visage. Relever les maillages actifs, leurs parents et leurs textures. Masquer tout le groupe endommagerait la tête.
- Sur la toile de 5 000 px, le torse visible se termine vers y=1 985 et les jambes démarrent vers y=2 793. La jupe couvre donc environ 808 px sans surface corporelle indépendante entre ces éléments. Ces bornes de géométrie servent à repérer les zones à redessiner. La forme exacte reste à déterminer sur le dessin en pied.
- Reprendre le souffle, les angles du corps, les appuis, les bras, les genoux et l’ourlet existants. Respecter les 15 groupes de physique de départ. Le sélecteur reste indépendant de `ParamJadeHairStyle`. Les fichiers de mouvement et les expressions ne doivent pas réécrire la tenue.

## Ordre et critères de sortie

**Préparation vérifiée** · Dépôts et cibles identifiés, environnement isolé, lecture des deux PSD, syntaxe et 21 tests du Lab réussis. L’outil de [préparation](../../tools/wardrobe/preflight.py) ne modifie aucun modèle. Les critères initiaux ci-dessous gardent la trace de l’ambition complète. ✓ signale un résultat obtenu sur le lot Jade, ◐ une partie différée ou dépendante d’une session réelle.

### 1 · Réduire les deux risques techniques avant le dessin complet

| Carte | Dépend de | Action et preuve attendue |
|---|---|---|
| ◐ T01 · Jade + Lab · E3, E10, E11 | Préparation | Relever versions, capacités disponibles et calibration. Vérifier la réouverture et l’export témoin sans retouche, puis ajouter une broche provisoire, la rattacher au buste et tester sa visibilité. Rouvrir le CMO3, tester dans le lecteur de Jade et dans un profil VTS candidat. Comparer couleurs, atlas, masques, mouvement et paramètres à l’original. Distinguer les données observables via Core, éditeur et VTS. |
| ✓ T02 · Lab · E0, E1, E3 | Préparation, en parallèle de T01 | Définir les contrats versionnés et les repères indépendants. Utiliser les repères de Jade pour une pièce ajustée et un bord libre. Reporter le second humanoïde. Ajouter un témoin épinglé, un défaut d’attache connu et un témoin de mauvaise occultation. Le banc doit les distinguer. |
| ◐ T03 · Lab + Jade · E7, E8 | T01, T02 | Prouver un changement exclusif entre trois états temporaires, y compris au milieu d’un geste. Appliquer le changement avant le rendu et réinitialiser seulement l’inertie du vêtement sortant. Capturer les six passages dirigés image par image. Conserver la pose et le suivi. |

**Décision à T01/T03.** Privilégier la voie C de S11.2, un modèle natif exporté avec les pièces, et un identifiant de tenue discret. Tester notamment le fondu d’expression dans VTS. Si un lecteur mélange les deux tenues, évaluer un autre mécanisme natif, puis des exports séparés issus de la même source en mesurant la rupture de pose. Documenter l’écart avant de retenir une solution. Un simple élément épinglé ou une superposition vidéo ne valide pas le résultat demandé.

**Transition acceptée par le propriétaire.** [Le rejeu v1](../../src/replay.mjs) interpole ses canaux. Une courbe de 0 à 2 passe par 1, même après arrondi. Garder les choix de tenue sous forme d’événements discrets horodatés. En cas de retour dans le temps, restaurer le dernier choix applicable. Entre deux robes, **une image en sous-vêtements pendant la bascule est acceptée**. Le passage direct convient aussi. L’échec est la coexistence des deux robes, une base incomplète, une ancienne pièce qui persiste ou une rupture d’animation.

### 2 · Séparer la base une fois et outiller la fabrication répétée

| Carte | Dépend de | Action et preuve attendue |
|---|---|---|
| ✓ T04 · Jade · E3, E7 | T01 | Établir le profil du corps en pose neutre et en mouvement. Cartographier `JAD_R21_RESTORED_TORSO`, la jupe, les bras entiers et les deux ensembles jambe-pied. Isoler les pièces de robe, les chaussures et la peau à reconstruire. Vérifier la silhouette et les repères des deux côtés avant peinture. |
| ✓ T05 · Jade · E7, E10 | T03, T04 | Dessiner la base en couches, reconstruire les raccords du torse, épaules, bassin, cuisses et pieds. Ajouter la parure assortie et replacer la robe verte sur cette même base. Conserver les volumes et l’identité. Comparer les rendus plein pied de face, en appui et en trois-quarts à la référence verte, cheveux classiques et carré. Montrer les deux états et les raccords au propriétaire. |
| ✓ T06 · Lab · E2, E4, E13 | T02 | Créer le skill `live2d-outfit` pour Codex GPT 6.3 Astra, avec `SKILL.md`, métadonnées et références chargées à la demande. Traduire la description en fiche de coupe, couleurs, matériaux, éléments mobiles, contraintes et livrables. Interroger seulement les ambiguïtés qui changent le dessin, les attaches ou la sortie. Essayer une demande complète, une demande vague et un modèle sans source éditable. |
| ✓ T07 · Lab · E2, E4, E5 | T02, T06 | Produire et contrôler un dessin multicouche depuis la fiche. Enregistrer les calques éditables, leurs origines, contours, marges de recouvrement, pièces cachées et noms stables. Détecter un panneau manquant, un bord transparent parasite et une couture ouverte. Conserver l’art retenu pour les reprises. |
| ◐ T08 · Lab · E5 à E8 | T03, T07 | Générer les maillages, attaches, parents, masques et ordres de dessin à partir des régions du corps. Transférer les mouvements existants, puis ajouter l’inertie aux zones libres. Comparer physique active et coupée aux mêmes instants. Écarter les rattachements doubles. Rejouer le même plan deux fois sans dupliquer de pièce. |
| ✓ T09 · Lab + Jade · E9 à E11 | T05, T08 | Exécuter le plan sur une copie de la source Jade. Réouvrir, exporter et contrôler les fichiers natifs avec leurs textures, physiques, expressions et mouvements. Mesurer le coût d’une reprise locale et démontrer la restauration de la référence. Vérifier les silhouettes avant et après export. |

T04 et T05 préparent le corps une fois. T06 à T08 se développent en parallèle sur les mannequins et les éléments tests. Mesurer séparément le temps de préparation initial, les décisions artistiques, les corrections du corps et les interventions manuelles de rig par nouvelle tenue. L’objectif sur le chemin nominal est **zéro pose de poids, d’attaches ou de formes clés à la main par tenue**. Toute intervention reste comptée.

### 3 · Fabriquer la tenue pilote puis la rendre sélectionnable

| Carte | Dépend de | Action et preuve attendue |
|---|---|---|
| ✓ T10 · Lab → Jade · E4 à E10 | T09 | Lancer le skill sur le brief gothique ci-dessous depuis la base en sous-vêtements. Produire dessin, couches, rig, physique et exports via les mêmes outils que pour le prochain vêtement. Montrer en pied les trois états à pose identique et en mouvement, puis des détails de coupe. Corriger les défauts depuis la source. |
| ✓ T11 · Jade · E7, E13 | T03 pour le sélecteur, T05 et T10 pour les trois choix | Ajouter **Config → Tenue** aux interfaces Web et Android natives. Utiliser un identifiant stable par tenue et mémoriser le choix indépendamment de la coiffure. Défaut validé et repli pour une ancienne installation, **Robe verte**. Conserver le dernier état valide en cas d’échec en cours de changement. Ne proposer que les sorties disponibles. |
| ◐ T12 · Jade · E9 à E11 | T10, T11 | Contrôler le lecteur PC, le Web, l’APK reconstruite et le profil VTS isolé. Vérifier le chargement à froid, la restauration, les changements rapides, les gestes et le budget de rendu. Distinguer appareil réel, émulateur et essai de bureau. |
| ◐ T13 · Lab · E9, E12, E13 | T10, T12 | Valider le skill avec `quick_validate.py`, puis par un agent indépendant dans un dossier isolé. Tester plusieurs vêtements sur Jade. L’essai sur une autre morphologie et une structure réservée est reporté par le propriétaire. Documenter les limites observées, les changements de code nécessaires, la répartition des coûts et la procédure de reprise. Installer la version validée depuis le dépôt dans les skills locaux de Codex. |

## Direction artistique de la première série

| Choix dans Config | Dessin et comportement attendus |
|---|---|
| **Robe verte** | Garder la robe et les chaussures d’origine, les festons et le balancement. Comparer le contour et les couleurs au modèle de référence. Isoler toute différence hors des régions retouchées. |
| **Sous-vêtements** | Reprendre la [coupe basse de la version 3D](https://github.com/goldaj/jade-vtuber/blob/3c8195e1efef6d87902606156c200c39fb4be746/docs/operations/handoffs/2026-12-16-codex-jade-doublure.md), vert d’eau, liseré ivoire, couture continue et petite marguerite. Dessiner un soutien-gorge assorti, avec bretelles et finitions lisibles. Respecter les choix antérieurs qui écartaient le shorty et la taille haute. Pieds nus validés par le propriétaire. Adapter le trait et l’ombre au dessin 2D. |
| **Robe rétro gothique chic** | Corsage noir ajusté, encolure carrée, manches courtes bouffantes, jupe évasée au-dessus du genou, fin liseré rouge sang et ceinture fine du même rouge. Collants noirs, bottines à lacets, broche et petites boucles d’oreilles argentées. Distinguer les noirs du corsage, des plis, des collants et des bottines à la taille d’affichage du téléphone. |

**Critère artistique T05 · deux références de matière.** Conserver la coupe basse, le dessin et la palette vert d’eau de Jade. Les deux images fournies servent à rendre le volume et les plis. Leurs couleurs et motifs, en particulier les rayures, restent hors du dessin. Les images restent privées.

- **Devant.** Placer la couture transversale selon le galbe, varier les tensions en biais vers les bordures, dessiner les dégradés, ombres de contact et reflets du tissu en cohérence avec le bassin. Viser une précision supérieure à la version 3D.
- **Dos.** Garder la coupe 3D retenue. S’appuyer sur la seconde référence pour la fluidité du tissu. Suivre la courbure du bassin avec les bordures et la lumière. Donner aux plis des longueurs et des profondeurs variables qui s’atténuent vers les zones tendues. Vérifier la continuité des volumes jusqu’au haut des cuisses.
- **Mouvement et finitions.** Éviter l’effet de bloc et les reflets figés lors du changement d’appui. Reprendre cette qualité de matière, de surpiqûres et de bordures sur le soutien-gorge.

Présenter un dessin de contrôle avant, arrière et trois-quarts à échelle identique avec la comparaison 3D. Vérifier le relief en gros plan puis à taille mobile. Contrôler en mouvement les angles réellement couverts par le rig, au repos, en rotation et en déhanchement. Identifier clairement la vue arrière dessinée si le modèle animé ne sait pas se retourner.

La quatrième étude en pied a été approuvée. Préserver la petite coupe à bord unique, les anneaux des bretelles, la matière mate et les transitions douces du dessin retenu. La base doit fonctionner seule. Les robes occultent ses éléments couverts. Chaque robe emporte ses propres chaussures et accessoires. Vérifier les bretelles au col, les dessous de bras, l’ourlet et les chevilles. La broche suit le corsage, les boucles suivent les oreilles, la jupe suit le bassin et les bottines restent solidaires des pieds. La préparation du dessin suit les guides Live2D de [découpe et peinture des zones cachées](https://docs.live2d.com/en/cubism-editor-tutorials/psd/), de [réimport des nouveaux calques](https://docs.live2d.com/en/cubism-editor-manual/psd-re-import/) et de [hiérarchie des déformeurs](https://docs.live2d.com/en/cubism-editor-tutorials/deformer/).

## Répartition entre le skill et les outils

**Variante sur une silhouette déjà montée, 20 décembre 2026.** Le skill détermine si les contours restent dans la zone des maillages et choisit les repères. La [commande material](../../skills/live2d-outfit/references/formats.md#variante-de-texture-sur-le-même-rig) vérifie les quatre entrées et réemploie le rig existant. Critères vérifiés sur Jade en poses fixes et dans le lecteur WebGL avec un même modèle en mémoire. L’application hôte gère l’accès à une matière privée, la disparition du choix et la restauration de la dernière tenue publique.

Le skill comprend la demande, choisit les opérations et juge le dessin. Les outils exécutent les opérations reproductibles. Les noms ci-dessous désignent les futures commandes de `tools/wardrobe/`. Seul `preflight.py` est exécutable aujourd’hui.

| Étape | Entrée et résultat vérifiable |
|---|---|
| `inspect` | Décrire modèle, canevas, repères, articulations et groupes, paramètres, poses, maillages actifs, textures et données manquantes dans `BodyRigDescriptor`. Séparer observé, inféré et indisponible. Maintenir les ID de Jade dans son profil. |
| `brief`, `layers` | Transformer la fiche et les dessins en `GarmentDescriptor`. Décrire les panneaux avant/arrière, ouvertures, coutures, matières, aisance, attaches et bords libres. Accepter une illustration multicouche ou signaler les ambiguïtés d’une image aplatie. |
| `fit`, `rig` | Calculer un `FitPlan` versionné avec maillage, transformations, rattachements, poids, formes clés, physique et masques. Afficher les changements avant application. Le solveur combine des propriétés géométriques sans branche spéciale par robe ou par avatar. |
| `apply`, `export` | Contrôler source et cible, appliquer sur copie via l’éditeur, relire et vérifier les paquets. Une opération ambiguë exige une relecture avant reprise. Un MOC compilé seul autorise l’inspection disponible. Pour une modification native, identifier la source éditable nécessaire. |
| `replay`, `review` | Rejouer les `PoseFrame` et les événements de tenue, produire un `RenderReport` avec mesures, erreurs localisées et liens vers les images représentatives. Un lot réel demeure local. |

**Réduire le coût de chaque itération.** Mettre en cache par empreintes du modèle, des calques, de la recette, des outils et des paramètres. Conserver les dessins choisis, puisque la génération artistique n’est pas reproductible à l’octet près. Modifier le liseré doit relancer uniquement les étapes touchées. Retourner par défaut un JSON court avec état, écarts, mesures et chemins de preuve. Garder les détails sur disque. Comparer à froid, à l’identique et après une retouche de couleur. Relever temps, octets envoyés au modèle, images consultées, corrections, appels et tokens lorsqu’ils sont mesurables. Indiquer les comptages indisponibles.

**Réemploi.** Garder [le rejeu](../../src/replay.mjs), [la physique](../../src/physics.mjs) et [les mesures de géométrie](../../src/garment-quality.mjs) comme témoins. Le [banc actuel](../../src/garment-benchmark.mjs) couvre des grilles rectangulaires et limite le rejeu à 15 s. Le pas par défaut de 200 ms manquerait certaines transitions. Prévoir des triangles indexés, une horloge continue pour le repos de 36 s et des mesures sur des repères indépendants des attaches imposées. Dans Jade, examiner les outils existants d’inspection et de bascule VTS. L’ancien script `run_cubism_runtime_export.ps1` cible Cubism 5.2. Utiliser l’installation 5.3.05 configurée pour ce lot.

## Recette et reprise

- **Intégration.** Suivre le précédent de la coiffure dans `src/jade_runtime/mobile_web/{salon.html,app.js,avatar.js}` et `android/jade/src/fr/goldaj/jade/{SettingsPage,JadeSession,NativeScene,Avatar}.java`. Contrôler `avatar_renderer.py` sur PC, les chemins, tailles et empreintes de `mobile_gateway.py` et l’empaquetage des textures par `android/jade/native_build.py`. Vérifier le rendu Android après réduction des textures.
- **Animation.** Viser 3 tenues × 2 coiffures × (20 variantes animées + repos) = **126 scénarios** par lecteur cible à parité. Ajouter les expressions, la parole, la fermeture réelle des yeux, Surprise, les deux appuis et les six transitions. Tester à 15, 30 et 60 images/s sur les mêmes instants. Vérifier les mains devant le corps, les genoux, les pieds et la conservation des masques. Relever tout état indisponible au lieu de le compter comme testé.
- **Mesures.** Comparer glissement, trous, chevauchements, triangles inversés ou écrasés, stabilité physique, coût mémoire et latence médiane et p95. Calibrer les seuils sur témoins avant la campagne. Joindre les pires images et la comparaison artistique au rapport. Les tests de géométrie ne prouvent pas la qualité du dessin.
- **Preuves.** Distinguer L0 mannequin, L1 Live2D réel, L2 VTube Studio fonctionnel et L3 essai inédit. Noter pour chaque carte le commit, les versions, les tests, les interventions, les hypothèses réfutées et la prochaine action. Conserver la dernière source saine et vérifier le retour arrière avant nettoyage. Éviter toute donnée personnelle ou ressource propriétaire dans le Lab public.
