# GOLD-R&D au VTube Physics Lab

Depuis le **23 décembre 2026**, chaque nouvelle étude possède un identifiant, un protocole daté, une version de code, des références de données, un rapport et un état de revue. Les campagnes sur avatar, la consultation de données réservées et les dépenses demandent leur propre autorisation. Les tests de maintenance emploient des échantillons synthétiques.

## Registre

Le [catalogue historique](history.json) référence les observations disponibles avant la migration. Les niveaux indiqués sont conservateurs et limités aux sources accessibles. Un protocole historique garde sa date et ses amendements. Aucun préenregistrement n’a été reconstitué après coup.

| Dossier | Périmètre et conclusion permise | Limite principale |
|---|---|---|
| [Rejeu et maillage](../docs/GARMENT_QUALITY_BENCHMARK.md) | L0 · N1 · R1, mesures reproductibles sur une grille | Les points d’attache sont fournis |
| [NeDO numérique](../docs/recherche/nedo/03-experiences.md) | L0 · N1 · R1, comportement de bandes synthétiques | Perte de précision lors du changement de raideur |
| [Sonde native](../docs/recherche/nedo/02-jade.md) | L1 · N1 · R1, réponse d’un canal sur un modèle | Rendu complet et perception à évaluer séparément |
| [Hiver v57](../experiments/hiver-v57/resultats.md) | L1 · N1 · R1, déplacement et retour du tissu | A0 et A1 diffèrent aussi par la découpe. Pas de préférence humaine établie |
| [Atelier v51–v60](../docs/auto-clothing/05-ATELIER-TENUES.md) | L1 · N1, réalisations sur une source | R non attribué pour la série complète. Morphologies inédites à tester |
| [Fabrication v57 et v59](../docs/auto-clothing/06-MESURES-FABRICATION.md) | N1, deux observations de temps et de jetons | L sans objet, R non attribué. Aucun gain causal ou prix complet démontré |

Les [études enregistrées](studies/) se découvrent automatiquement par dossier. [mesh-report-audit-01](studies/mesh-report-audit-01/manifest.json) est un audit de données connues. Consulter le [protocole](studies/mesh-report-audit-01/protocol.md) et le [rapport](studies/mesh-report-audit-01/report.md). Les [pistes E1 à E4](../docs/EXPERIMENTS.md) et les [hypothèses vestimentaires](../docs/auto-clothing/03-EXPERIMENT-DESIGN.md) restent des propositions jusqu’à leur enregistrement.

## Lire les preuves

- **L** décrit le support de validation. L0 correspond au mannequin ou au calcul synthétique, L1 au modèle natif autorisé, L2 à une véritable session VTS et L3 à une généralisation vérifiée sur des cas inédits. Distinguer aussi le contrôle des fichiers, le rendu, l’émulateur et l’appareil physique.
- **N** décrit la force d’une conclusion. N0 pour une hypothèse, N1 pour une observation, N2 pour une reproduction documentée, N3 pour une confirmation sur réserve, N4 pour une reproduction et une contre-expertise indépendantes, N5 pour une validation externe compétente.
- **R** décrit les conditions de reproduction. R1 documente les entrées, les paramètres et le mode opératoire. R2 exige une reproduction équivalente dans la tolérance fixée. R3 ajoute l’indépendance dans un environnement propre. R4 demande une confirmation par une autre implémentation ou un autre environnement. En l’absence de preuve, laisser R non attribué.

L décrit ici le support étudié. Pour déclarer un niveau produit atteint, appliquer les critères du [contrat produit](../docs/auto-clothing/00-PRODUCT-CONTRACT.md), notamment la synchronisation en L2 et les essais sur famille et morphologie inédites en L3. Ces axes évoluent séparément. Toujours citer la portée, la version et la pièce justificative. Dans les anciens plans, les notations N0 à N3 employées pour la *couverture des morphologies* sont des lots de test locaux, sans équivalence avec l’échelle de preuve.

## Ouvrir une étude

1. Lire les travaux associés et définir une question réfutable. Identifier le témoin, la variable modifiée, les contraintes métier et les facteurs de confusion. Distinguer exploration (`exploratory`), confirmation (`confirmatory`), vérification formelle (`formal`) et audit de données (`data-audit`).
2. Copier [plan.json](templates/plan.json) et [protocol.md](templates/protocol.md) dans `research/local/` (ignoré) et compléter tous les champs. Pour une confirmation, geler avant observation les seuils, l’effet utile, les exclusions, la taille et sa justification, l’ordre, les graines, le budget et l’arrêt. À puissance insuffisante, déclarer la limite. Pour un test déterministe, expliquer pourquoi une analyse statistique serait sans objet.
3. Décrire les partitions par ID opaque, rôle et SHA-256 autorisé. Utiliser `fixture`, `exploration`, `validation`, `reserved` ou `formal`. Les fichiers privés, captures, historiques et chemins de postes restent hors Git. Une personne habilitée fournit les empreintes des réserves sans en dévoiler le contenu. Ne jamais réutiliser pour confirmer un cas déjà consulté en exploration.
4. Relire les deux fichiers pour publication. Dans une copie Git propre du code à étudier, relever le SHA complet avec `git rev-parse HEAD`. Exécuter depuis la racine en remplaçant `SHA_COMPLET` par sa valeur.

```sh
python tools/research.py register research/local/plan.json research/local/protocol.md --commit SHA_COMPLET
python tools/research.py verify
```

Le registre écrit `research/studies/ID/{manifest.json,protocol.md}` une seule fois. L’heure UTC est celle de création de la fiche. Le protocole est converti en UTF-8 avec fins de ligne LF avant calcul de son empreinte. Versionner le gel avant la première observation et citer le commit d’enregistrement distinct du code étudié. Un horodatage local seul n’établit pas l’antériorité.

## Conduire et examiner

- Comparer à budgets, versions, poses, maillages et horloges appariés. Fixer matériel, préchauffage et ordre. Pour les performances, conserver la dispersion, les mesures défavorables, les échecs et les abandons. Pour une étude de fabrication, distinguer création et reconstruction, relever les bornes, le cache et le travail manuel.
- Définir l’unité indépendante selon la question, par exemple un avatar et une tenue. Les images successives d’un même mouvement sont corrélées. Rapporter l’effet et son intervalle avec une méthode adaptée, contrôler la multiplicité des tests confirmatoires, par exemple avec Holm. Consigner les analyses exploratoires à part.
- Après exécution autorisée, ajouter [report.md](templates/report.md) au dossier. Documenter les résultats négatifs et toutes les déviations. Tout changement après observation rend l’analyse concernée exploratoire. Ajouter un amendement daté et ouvrir un nouvel ID lié pour une nouvelle confirmation. Garder les fichiers gelés intacts.
- Séparer conception, exécution, reproduction et contradiction quand c’est possible. Transmettre le protocole et les artefacts nécessaires au reproducteur en limitant son accès à la conclusion initiale. Compléter [review.md](templates/review.md) avec accès, conflits, désaccords et tolérances. L’accord de plusieurs agents apparentés ne suffit pas pour N4.
- Conclure au succès si tous les critères annoncés sont satisfaits, à l’échec si la règle de réfutation s’applique, sinon à un résultat non concluant. Distinguer conformité logicielle, preuve scientifique et intérêt pour l’utilisateur. Actualiser [le suivi](../docs/TASKS.md) et [la passation](../docs/HANDOFF.md).

## Portée des contrôles

`python tools/research.py verify` vérifie hors ligne les références historiques, les champs du manifeste, l’empreinte du protocole et les doublons de données et la réutilisation comme réserve d’une empreinte déjà enregistrée. Avec `--base SHA_COMPLET`, il compare aussi les gels précédents au commit Git disponible localement. Un rôle réservé ne déclenche aucune lecture des données. Le contrôle ne valide ni le contenu des données externes, ni la réalité de l’autorisation, ni le verdict. Vérifier manuellement la provenance, la disponibilité du commit, les recouvrements entre données transformées ou historiques, les rapports et la revue. Les commandes déclarées restent du texte.
