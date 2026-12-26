---
name: live2d-gesture
description: Concevoir, compiler, monter et contrôler des gestes articulés du corps d’un modèle Live2D, en conservant ses expressions, ses appuis et les attaches de ses vêtements. À utiliser pour de nouvelles poses ou chaînes du corps, une main mobile, une manche qui décroche, un geste déclenché par dialogue ou la comparaison des lecteurs Web et Android.
---

# Gestuelle Live2D

Utilise le CLI [gesture_lab.py](../../tools/wardrobe/gesture_lab.py) dans le dépôt du Lab. Pour trouver le dépôt depuis un skill installé par jonction, résoudre le chemin réel de ce fichier puis remonter de trois dossiers. Les exemples ci-dessous partent de cette racine.

1. Lire les consignes et le journal du modèle. Pour Jade, rappeler la règle du tutoriel et étudier une démonstration de la technique avant toute retouche. Reprendre le profil, le MOC et le CMO de la même version. Conserver les originaux et la session existante. Aucune ouverture de Cubism pour compiler une nouvelle trajectoire déjà couverte.
2. Choisir le geste par son action, le côté anatomique et le temps de son accent. Décrire le rôle de la main libre, les appuis et la sortie. Laisser le lecteur tirer la variante du visage. Garder la voix indépendante de la préparation du geste.
3. Vérifier les attaches avec `inspect` puis `build --check`. Utiliser un cache privé hors du dépôt. Pour changer le dessin ou sa découpe, utiliser aussi [live2d-outfit](../live2d-outfit/SKILL.md). Vérifier que les réserves sont masquées sur toutes les clés et ne servent pas à un masque. Invalider le profil si les pivots, la topologie ou les calques ont changé.
4. Partir du geste le plus proche. Lancer `studio` pour voir et modifier les courbes et les contacts. Travailler en millisecondes avec retour au repos. Exporter le fichier du geste dans le projet consommateur. Passer par `compose` pour la vitesse et le miroir, puis `build`. Ne modifier ni les lecteurs copiés, ni le paquet calculé à la main.
5. Contrôler chaque famille de manches, les pièces superposées, les pieds et le plan serré, des deux côtés. Vérifier le retour au repos et l’interruption réelle. Conserver une clé de rejeu pour chaque anomalie. Utiliser `compare` pour la parité, `check` pour les mesures et `sheet` pour les images.
6. Remettre un rendu du lecteur. Distinguer vérifications numériques, vue dans le navigateur, appareil virtuel et téléphone réel. Garder les seuls fichiers de travail et les preuves utiles, sans publier un modèle ou une matière privée dans le Lab.

Pour une main ou une manche, suivre [la procédure illustrée par les paramètres du profil](../../tools/wardrobe/gesture/README.md#monter-une-main-dans-une-manche). Échantillonner la peau au poignet. Vérifier le sens du pouce à l’écran avec `landmark`, puis examiner le geste image par image. Isoler les manches levées pour détecter les fragments de poche ou de doublure. Tester les deux bords au repos comme en mouvement et la manche courte sous une pièce épaisse.

Pour un mouvement qui évoque une rotation de pantin, lire [articulation et comparaison](../../tools/wardrobe/gesture/README.md#articuler-le-bras-et-comparer-deux-passages). Comparer d’abord le bras sans manche à l’assemblage habillé aux mêmes instants. Décaler l’épaule, le coude, le poignet et les doigts. Dans l’éditeur, vérifier `flow` avec `curl` avant de modifier le dessin. Régler `articulate` par bras et `drape` par pièce souple, puis contrôler la jonction au revers dans les deux sens et au retour au repos. Exporter le même geste avant et après avec `trace` pour comparer les chaînes. Sur une matière locale, conserver les preuves dans un dossier privé hors dépôt.

## Démarrage hors ligne

```sh
python tools/wardrobe/gesture_lab.py demo --articulated -o "$WORK/demo"
python tools/wardrobe/gesture_lab.py trace --bundle "$WORK/demo/bundle.json" --clip lift -o "$WORK/bras.json"
python -m unittest discover -s tools/wardrobe/test -p "test_gesture.py"
node --test tools/wardrobe/test/gesture.test.mjs
```

Ouvrir `$WORK/demo/studio.html` dans le navigateur. Les deux exemples utilisent des bandes géométriques et fonctionnent sans SDK. Pour le détail du profil, des commandes et des seuils, lire uniquement la rubrique utile du [mode d’emploi](../../tools/wardrobe/gesture/README.md).

Pour Jade, partir de `jade-modeling/gestures/README.md` dans le dépôt officiel, puis utiliser son adaptateur `tools/build_r21_gestures.py` et sa recette `tools/jade_r21_gesture_qa.py`. Les fichiers par personnage appartiennent au dépôt du personnage. Toute nouvelle primitive partagée et ses tests vont dans le Lab.
