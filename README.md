# VTube Physics Lab

**Coiffures** · [Essayer l’atelier des mèches, poser les attaches et comparer les lecteurs](tools/wardrobe/hair/README.md) · [Skill de reprise](skills/live2d-hair/SKILL.md).

**Gestes du corps** · [Essayer Pose Studio hors ligne, lier les vêtements et comparer les lecteurs Web et Android](tools/wardrobe/gesture/README.md) · [Skill de reprise](skills/live2d-gesture/SKILL.md).

Le laboratoire étudie comment adapter un dessin à un personnage 2D et vérifier son comportement en mouvement. Il réunit le démonstrateur Live2D Remote Lab et l’atelier de tenues. Depuis le 23 décembre 2026, [GOLD-R&D](research/README.md) organise les travaux sur `develop`.

| Objectif | Point de départ | Ce qu’on peut vérifier |
|---|---|---|
| Rejouer une animation sans caméra | [Démo web](web/) et [moteur](src/) | Trajectoires, ressorts et maillage d’un mannequin synthétique |
| Ajouter ou corriger une tenue | [Skill live2d-outfit](skills/live2d-outfit/SKILL.md) et [atelier](tools/wardrobe/README.md) | Calques, retouches, sélecteurs, export et contrôles natifs avec les outils autorisés |
| Examiner les résultats existants | [Registre](research/README.md) et [mesures de fabrication](docs/auto-clothing/06-MESURES-FABRICATION.md) | Sources, résultats négatifs, coût de fabrication observable et limites |
| Préparer un essai | [Méthode](research/README.md#ouvrir-une-étude) et [programme](docs/EXPERIMENTS.md) | Protocole, empreintes, critères, rapport et revue |
| Poursuivre le développement | [État courant](docs/CODEX_ACTIVE_WORK.md), [tâches](docs/TASKS.md), [passation](docs/HANDOFF.md) | Décisions, versions et validations restantes |

## Ce qui a été démontré

L’atelier a étendu la garde-robe d’un avatar déjà animé. Le [pilote du gilet](experiments/hiver-v57/README.md) illustre la séparation des mouvements du ruban et du tricot. Les [travaux sur NeDO](docs/recherche/nedo/README.md) distinguent simulation numérique et mesure sur le modèle. Les contrôles natifs et les essais sur émulateur ne garantissent pas la qualité en session VTube Studio ou sur téléphone physique.

L’[objectif de recherche](docs/AUTO_CLOTHING.md) reste l’habillage de silhouettes variées à partir de dessins inédits. Une image aplatie peut masquer des pièces et des attaches. Le montage actuel utilise les déformations et les ressources du personnage. Sa généralisation reste à vérifier.

## Essayer la démo

Depuis la racine d’une copie de `develop`, lancer `python -m http.server 8000 --bind 127.0.0.1`, puis ouvrir [la démo locale](http://127.0.0.1:8000/web/). Essayer AI Replay, Auto Demo, Physics Lab ou VTS Simulator, régler le ressort et dessiner ou importer un PNG autorisé. Le simulateur ne se connecte pas à VTube Studio.

Exporter les dessins et les séquences avant fermeture. Le cache du shell nécessite un premier chargement en contexte sécurisé, sur localhost ou HTTPS. Le lancement direct en `file://` ne convient pas. Le fonctionnement hors réseau sur téléphone reste à vérifier.

## Contrôles

Depuis la racine, avec Node 22+ et Python 3.11+ dans un environnement isolé, sans SDK, modèle privé, caméra ni connexion VTS.

```sh
npm run check
npm test
python tools/research.py verify
python -m unittest discover -s tests -p "test_*.py"
npm ci --prefix tools/wardrobe --ignore-scripts --no-fund --no-audit
python -m pip install -r tools/wardrobe/requirements.txt
python tools/wardrobe/preflight.py
npm test --prefix tools/wardrobe
python -m unittest discover -s tools/wardrobe/test -p "test_*.py"
python -m unittest discover -s experiments/hiver-v57 -p "test_*.py"
node tools/run-garment-quality.mjs
```

La dernière commande émet le [rapport synthétique](docs/GARMENT_QUALITY_BENCHMARK.md) en JSON. Le [contrôle de migration](research/studies/mesh-report-audit-01/report.md) donne la référence de comparaison. La CI n’exécute aucune commande extraite d’un manifeste.

## Ressources et limites de diffusion

Le Lab est autonome depuis sa sortie de l’incubateur. Le [cadrage initial](docs/PROJECT_INTENT_FROM_INCUBATOR.md) expose les hypothèses du 26 octobre 2026. Les trois audits du 30 octobre décrivent la situation à cette date uniquement ([inventaire](docs/GITHUB_BRANCH_AUDIT_20261030.md), [passation](docs/AUDIT_BRANCHES_PASSATION_2026-10-30.md), [contre-audit](docs/AUDIT_PASSATION_2026-10-30.md)). Pour les consignes actuelles, lire [AGENTS.md](AGENTS.md).

[Contrat produit](docs/PRODUCT.md) · [Architecture](docs/ARCHITECTURE.md) · [Backlog des tenues](docs/auto-clothing/05-ATELIER-TENUES.md) · [Journal](docs/CHATGPT_PROJECT_HISTORY.md) · [Instructions](AGENTS.md) · [Licence](LICENSE)

Les sources éditables, composants propriétaires Cubism, paramètres personnels et jetons VTS restent chez leur propriétaire. La démo publique n’embarque aucun modèle réel.
