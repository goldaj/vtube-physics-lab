# Vérification de la migration • 23 décembre 2026

**Résultat technique conforme pour le cas observé.** La comparaison locale au témoin produit zéro différence sur les 16 719 octets de chaque sortie. Les tests existants passent avant et après. Les fichiers de la démo, les moteurs, l’atelier, le skill Live2D et le pilote Hiver sont inchangés.

[Manifeste](manifest.json) · [Périmètre et décision](protocol.md) · [Reproduction des suites](../../../README.md#contrôles) · [Référence](https://github.com/goldaj/vtube-physics-lab/commit/9e200c04ff2b81ef618a0d1ee91c34309dde8b97)

## Exécution

L’agent d’intégration a utilisé la même machine Linux x86_64, Node 24.24.0, Python 3.12.16 et les dépendances épinglées de l’atelier. L’arbre Git de départ est `c3de986f8dae201daf11400ac1361a1f3a17892a`. La version de comparaison est celle qui introduit ce rapport. Le témoin avait déjà été observé lorsque la fiche d’audit a été écrite.

| Suite | Avant | Après |
|---|---:|---:|
| Rejeu, simulation et géométrie | 21/21 | 21/21 |
| Découpe et matières Node | 18/18 | 18/18 |
| Atelier Python | 28/28 | 28/28 |
| Hiver v57, échantillons synthétiques | 7/7 | 7/7 |
| Registre et erreurs attendues | Sans objet | 11/11 |

La vérification de syntaxe et le contrôle de l’environnement passent. Le manifeste est accepté par le validateur commun et celui du Lab. Une relecture distincte du registre a conduit à contrôler le double comptage d’un échantillon et la réutilisation d’une empreinte en réserve. Les tests de ces deux cas s’ajoutent aux neuf contrôles initiaux.

## Reproduire la comparaison

Utiliser deux copies, l’une au SHA du manifeste et l’autre à la révision de migration. Exécuter les suites depuis chaque racine avec les mêmes versions. Utiliser uniquement les suites présentes sur la révision considérée. Dans un terminal POSIX, rediriger la sortie brute de `node tools/run-garment-quality.mjs` vers un fichier neuf hors du dépôt, une fois pour la référence et deux fois pour la migration. Comparer les fichiers avec `cmp` et leurs empreintes avec `sha256sum`.

Les trois sorties ont pour SHA-256 `4dea9d2c0534992e8aa6c6cfb5d32866f0075c55a14eeb40454ca2bd8e0e338d`. Vérifier les fins de ligne et la pile numérique avant d’interpréter une différence sur une autre plateforme. En CI, les deux sorties d’un même environnement sont comparées directement.

## Portée

L0 pour le support synthétique. N1 pour cette observation de maintenance, R1 pour la procédure documentée. Il s’agit d’un seul rejeu de 41 instants avec 72 triangles par instant. Aucune exclusion, inférence statistique ou préférence humaine. La relecture technique du registre ne vaut pas réplication scientifique indépendante. Aucun essai Cubism, VTS, téléphone physique ou avatar supplémentaire dans cette intervention.
