# VTube Physics Lab • Consignes au 23 décembre 2026

Le Lab applique [GOLD-R&D](research/README.md) à tout travail de recherche. Le code portable, les études sur mannequin, les mesures sur modèle réel et les essais en application gardent leurs propres critères de validation.

## Reprendre un chantier

1. Vérifier le dépôt, la branche, le SHA, les modifications locales et les travaux concurrents. Lire le [README](README.md), [l’état actif](docs/CODEX_ACTIVE_WORK.md), [les tâches](docs/TASKS.md), [la passation](docs/HANDOFF.md) et [l’historique](docs/CHATGPT_PROJECT_HISTORY.md).
2. Pour une évolution, lire le [produit](docs/PRODUCT.md), [l’architecture](docs/ARCHITECTURE.md), [les hypothèses](docs/AUTO_CLOTHING.md) et [les expériences proposées](docs/EXPERIMENTS.md). Pour une tenue, lire [l’atelier](docs/auto-clothing/05-ATELIER-TENUES.md) et [live2d-outfit](skills/live2d-outfit/SKILL.md).
3. Lire [l’intention initiale](docs/PROJECT_INTENT_FROM_INCUBATOR.md) comme un cadrage historique. Le Lab autonome porte la suite du projet. Si le référentiel commun est disponible, charger ses règles et les skills utiles à la révision retenue, notamment `research-protocol` et `benchmarking` pour les essais. Signaler les accès manquants et respecter les consignes locales et les autorisations du propriétaire. Le Lab public doit rester utilisable seul.
4. Travailler vers `develop`. Seules `main` et `develop` sont permanentes. Relire les changements et vérifier les tests avant intégration. Pour une branche de travail, ouvrir une PR en brouillon vers `develop`, sans fusion automatique sans revue. Après fusion, vérifier que le dernier commit ou le contenu regroupé a bien rejoint `origin/develop`. Préserver les changements concurrents, les modifications locales et les worktrees. Si la branche a avancé, intégrer ses changements restants avant toute suppression. Retirer la branche de travail intégrée en local et à distance après une dernière vérification, puis contrôler les deux listes. Ne jamais supprimer `main` ou `develop`.

## Conduire la recherche

- Avant de retenir un composant, examiner l’état de l’art, les capacités et les licences des API Cubism et VTube Studio. Distinguer pilotage des paramètres, simulation et mesures sur un modèle autorisé.
- Séparer la maintenance et les tests de régression des nouvelles expériences. Consulter le [registre](research/README.md) et les protocoles locaux. Aucun accès à une réserve, campagne, connexion ou achat implicite.
- Décrire la question réfutable, le témoin, les données autorisées, les budgets et les critères avant l’essai. Enregistrer et versionner le protocole et le manifeste avant observation. La confirmation a sa propre réserve intacte et sa propre décision préfixée.
- Conserver échecs, écarts, refus et amendements. Une analyse modifiée après observation redevient exploratoire. Demander une reproduction indépendante quand elle est requise et documenter les désaccords. Lier chaque conclusion à son périmètre L, aux preuves N et à la reproductibilité R.
- Comparer à poses et horloges constantes. Vérifier glissement, collisions, occultations, coutures, contours en mouvement, stabilité et interventions manuelles. Les mesures sur les attaches du mannequin ne valident pas leur détection sur un avatar inconnu.

## Préserver l’atelier

Garder les outils partagés dans `tools/wardrobe/`. Isoler les réglages, dessins, recettes et intégrations dans le projet du personnage. Respecter les décisions de tenue et les critères de changement de l’atelier, dont la robe verte par défaut sur Jade et les pieds nus en sous-vêtements. L’essai sur une autre morphologie reste différé. Pour une nouvelle tenue, mesurer le lot selon le [protocole de fabrication](docs/auto-clothing/06-MESURES-FABRICATION.md). Préserver les sources, les sélecteurs, les gestes et l’ordre des couches.

Garder le laboratoire autonome sans caméra. Pour un rendu réel, utiliser une installation autorisée de Cubism. Obtenir les permissions avant toute connexion VTube Studio. Aucun SDK propriétaire, modèle, compte, clef, rapport privé, PSD, PNG ou trace personnelle dans ce dépôt public. Ne pas envoyer de données locales implicitement.

## Terminer

Exécuter les [contrôles pertinents](README.md#contrôles), noter versions et limites. Actualiser le registre si nécessaire, les tâches, la passation et le journal par rôle, date, SHA ou PR et preuves. Citer textuellement uniquement les messages vérifiés. Distinguer tests automatisés, navigateur, Core, mobile, session VTS et jugement humain. Les [consignes historiques](docs/archive/agents-2026-12-22.md) conservent les décisions antérieures.
