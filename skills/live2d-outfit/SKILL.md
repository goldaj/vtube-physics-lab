---
name: live2d-outfit
description: Créer, ajuster ou réparer une tenue sur un avatar humanoïde Live2D existant. Utiliser pour les vêtements de Jade, les raccords du corps, les manches, les ombres, les barrettes interchangeables, les patrons PSD, le rig Cubism et les changements exclusifs dans VTube Studio.
---

# Atelier de tenues Live2D

Pars du modèle et du brief du propriétaire. Livre les sources éditables, le modèle exporté et des vues du résultat qu’il pourra juger. Adapte les étapes à la demande. Pour un simple avis de style, reste au stade du conseil. Un nouveau vêtement, une correction de coupe et un accessoire réutilisable n’exigent pas de reconstruire les mêmes éléments.

Pour une trace de cheveu sur la peau ou une différence de teint, comparer les états à éclairage et cadrage identiques. Isoler la pièce commune avant de modifier les dessins. Suivre la [procédure de retouche sur rig livré](references/formats.md#corriger-une-couleur-sur-un-rig-livré) si seuls les pigments changent. Préserver la référence validée et contrôler chaque variante, y compris les matières chargées séparément.

## Ajouter une tenue à un sélecteur déjà animé

Si le modèle possède déjà un sélecteur de tenue, utilise le [profil d’extension](references/formats.md#étendre-une-garde-robe-existante). Identifie le dernier couple CMO3 et manifeste livré. Une recette qui refabrique le lot précédent part forcément de sa propre base, donc choisis le nouveau point de départ explicitement. Garde le modèle, ses mesures, les dessins et les tables d’application dans le dépôt du personnage.

Pour une barrette, sépare le choix de l’accessoire du choix de coupe. Contrôle les deux mouvements sur le rendu, barrette présente et absente. Pour plusieurs vêtements, vérifie aussi le haut seul, le bas seul, la superposition avec les anciens habits et le retrait des accessoires. Si un chronométrage est demandé, relève les compteurs avant le premier dessin et après le premier contrôle natif, selon le [protocole du Lab](../../docs/auto-clothing/06-MESURES-FABRICATION.md).

## Réutiliser les corrections acquises

Pour une tenue longue, relève les attaches sur la silhouette de référence. Sur Jade, utilise Local sur le poste quand il est disponible. Ne transmets au dessin que les références publiques autorisées. Prévois le tissu caché sous les épaules, les revers et la taille. Pour un pan libre ou un cordon, [réutilise une sortie de physique](references/formats.md#animer-un-pan-de-tissu) et contrôle `swayPx` dans le modèle exporté. Distingue les pièces qui ont bougé dans l’atlas de celles qui changent d’apparence. Recale les variantes de matière après une réorganisation de la texture.

Pour les proportions, pars du modèle livré et de son patron à jour. Jade v56 a déjà les [bras et mains ajustés](references/formats.md#ajuster-un-membre-continu) dans les panneaux communs. Garde ces réglages tels quels pour chaque nouvelle tenue, y compris si le dessin de référence ou le PSD vient d’une version antérieure. Relève les extrémités de manches, les poignets et les doigts sur le rendu du rig. Si une nouvelle correction corporelle est demandée, propose un avant/après à pose et échelle constantes puis attends le feu vert demandé avant la fabrication.

Consulte la [fiche de coupe et de raccords](references/raccords.md) avant de définir le patron ou pour diagnostiquer un défaut. Applique les choix de Jade uniquement à son profil. Pour un autre avatar, pars de ses propres références. Garde la dernière version validée de chaque zone et identifie les tenues qui la partagent avec `pieces`.

Vérifie les deux côtés de chaque bord ajusté sur le membre complet. Pour les poignets ou brides ajustés, déclare une marge `edgeFit` adaptée à la coupe. Examine `edgePx` dans `layers` puis `verify`. Vérifie la portée réelle avec `impact AVANT.json APRES.json --only ID` pour une correction limitée à une tenue. Pour une base commune, omets `--only` et contrôle chaque état touché, y compris les variantes privées concernées.

## Cadrer sans répéter les questions

- Lis les consignes et le journal du projet, vérifie la branche, les changements en cours et les ressources réellement disponibles. Respecte les validations successives et le périmètre différé. Pour Jade, étudie avant chaque type de retouche le tutoriel approprié, celui du propriétaire en premier. Indique-lui le lien et le geste envisagé.
- Identifie l’avatar dans la demande, le projet actif ou une validation de la conversation. Renseigne `model` à partir de ce contexte. Le profil par défaut du lanceur ne suffit pas à lui seul. Si la demande est « un truc différent » sans autre contexte, demande pour quel avatar et propose une direction précise, par exemple une veste asymétrique courte. Reformule la silhouette, l’encolure, les longueurs, les matières, les couleurs, les chaussures, les bijoux et les éléments mobiles lorsque le brief les précise. Identifie ce qui disparaît, ce qui reste et ce qui suit un mouvement existant. Une référence de matière peut servir uniquement aux plis. Respecte sa fonction.
- Pose ensemble les seules questions qui changent réellement le résultat. Exemples utiles selon le cas « Quelle pièce souhaites-tu garder avec cette veste ? », « Jusqu’où doit tomber l’ourlet ? ». Pour une demande vague, propose une coupe avec une hypothèse simple. Si le propriétaire te laisse choisir, annonce les choix importants et avance. Résous toi-même les chemins, les paramètres et les dépendances. Une validation des dessins ne prouve aucune recette en animation.
- Préserve visage, proportions, oreilles, coiffures, expressions, gestes et réglages. Travaille sur une copie de la source autorisée. Avec seulement un MOC3, établis l’inventaire accessible et demande le CMO3 si le montage en dépend. Garde les références privées en local.

## Choisir une variante à rig constant

Si le dessin fourni reprend la silhouette et les déformations d’un état existant, examine la [commande material](references/formats.md#variante-de-texture-sur-le-même-rig). Elle recale les panneaux sur une seule page exportée et conserve le MOC3. Vérifie que le dessin ne sort pas de la couverture disponible. Garde les variantes locales hors des paquets publics et teste leur retrait quand la source disparaît.

## Exécuter avec peu de contexte

Pour une nouvelle tenue de Jade ou une mesure demandée, démarre le relevé dès la validation de la référence. Après le contrôle natif et avant l’intégration, arrête-le et complète le [suivi des temps et des jetons](../../docs/auto-clothing/06-MESURES-FABRICATION.md#ajouter-une-mesure) du Lab.

Depuis le dossier de ce skill, lance `python -B scripts/outfit.py`. Chaque commande renvoie une seule ligne JSON. Utilise `--report CHEMIN_NEUF` avant la sous-commande pour garder les détails sur disque. Ne verse ni XML, ni atlas, ni inventaire intégral dans le chat. Si le lanceur manque de dépendances, lis [le guide opératoire](references/atelier.md).

1. `inspect`, puis `catalogue`. Vérifie que le profil local vise le bon avatar avant toute écriture. Distingue les faits mesurés des repères déclarés. Lis [les formats](references/formats.md) pour rédiger une petite fiche JSON. `brief FICHE` sépare les questions artistiques des problèmes techniques. Utilise un identifiant stable et conserve les états antérieurs.
2. Choisis pour référence un rendu neutre de la source actuelle, à la bonne échelle. Utilise l’outil d’illustration autorisé pour le dessin original ou la correction demandée. Demande des éléments séparables sur transparence, cadrage exact, plis et lumière compatibles, réserves derrière les coutures. Conserve les vrais bras et le vrai visage dès que disponibles. Inspecte le résultat et les bords. Un concept en pied reste une référence jusqu’au découpage.
3. `scan IMAGE` avec une zone ou une plage de couleur au besoin. Contrôle les contours proposés, les ouvertures, les recouvrements et les bijoux détachés. Renseigne le panneau de chaque pièce, ses repères, son donneur et l’ordre de dessin. `pieces ID` liste les panneaux déjà découpés. Réemploie les couches du corps nécessaires et conserve les coutures communes. `compose FICHE AJOUT NOUVEAU_PATRON` ajoute un état. Pour une retouche, garde son identifiant et modifie uniquement le patron de travail. Passe le nouveau patron et son adaptateur de confiance aux commandes suivantes.
4. `plan` puis `layers DOSSIER_NEUF`. Vérifie les pièces que l’ancienne tenue masquait, les raccords et le contact avec la peau. `render ESSAI.png --layers DOSSIER --state ID` donne un essayage approximatif. Corrige les sources si nécessaire. Montre tôt le premier résultat, de face et à la taille de lecture prévue. Recueille les validations nécessaires avant les étapes qui en dépendent.
5. `build AUTRE_DOSSIER_NEUF` crée le CMO3 et les PSD. Vérifie les donneurs, les attaches rigides et les bords libres. Réutilise déformateurs et physique existants. Une nouvelle dynamique sans donneur doit être montée et vérifiée séparément. N’annonce aucun transfert qui n’a pas été réalisé.
6. Réutilise la session Cubism et le profil d’export déjà autorisés. Suis [le guide](references/atelier.md) pour contrôler les ressources, produire le MOC3 et assembler VTS. Ne lance jamais un deuxième éditeur. Une action d’éditeur ambiguë exige une relecture de son résultat avant toute nouvelle tentative.
7. Contrôle le produit de l’éditeur via `verify --raw`, assemble la livraison avec `runtime`, puis utilise `verify` et `render` sur le manifeste livré. Compare le modèle initial, la base et la nouvelle tenue à cadrage identique avec les coiffures utiles. Examine aussi les attaches, coutures et l’ourlet en pose décalée. Applique une sélection entière par image, conserve la pose et le suivi. En scope applicatif, vérifie l’option Config, les choix rapides et la restauration. Sépare les preuves de mesure sur fichier, de rendu Core, de lecteur Web et d’application réelle.

Indique les chemins livrés, le choix par défaut, les tests réellement effectués, les défauts restants et la procédure de reprise. Respecte les autorisations de publication. Range le lot et ferme uniquement tes onglets de test terminés.
