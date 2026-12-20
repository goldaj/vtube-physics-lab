# Formats version 1

Le profil de l’avatar est la référence commune. La commande `inspect` sépare les paramètres, donneurs, déformateurs et ressources observés des repères anatomiques déclarés. Appelle `catalogue` pour retrouver les choix existants. Garde chaque fiche, feuille et patron près de leurs sources. Les fichiers de sortie doivent avoir leur propre nom.

## Fiche

Exemple de structure à adapter à la demande et aux noms publiés par le profil local.

```json
{
  "version": 1,
  "id": "bolero",
  "model": "AvatarIdentifie",
  "label": "Boléro de scène",
  "description": "Boléro court sur la tenue de scène, fermoir argenté.",
  "palette": ["marine", "argent"],
  "materials": ["velours", "métal"],
  "pieces": [
    {"name": "Boléro", "region": "bust", "fit": "fitted"},
    {"name": "Fermoir", "region": "bust", "fit": "attached"}
  ],
  "visibility": "exclusive"
}
```

`fit` vaut `fitted` pour le tissu solidaire, `free` pour le bord mobile, `attached` pour le bijou ou la pièce fixée. Les régions sont des clés du profil. Indique le `model` déjà identifié dans le contexte, en utilisant le nom du profil confirmé. Les champs `base`, `default`, `artDirection`, `preserve` et `targets` précisent le contexte. `brief` indique les omissions locales et les questions. Complète la fiche avec le contexte fourni avant de les poser.

## Ajout d’état

Structure indicative avec des coordonnées fictives. Pour chaque pièce, choisis les coordonnées de la feuille réelle. Inclure dans `reuse` toutes les pièces **déjà découpées** qu’il faut conserver, y compris les portions de peau visibles. Une robe complète ne doit pas recouvrir une autre robe. Si un vêtement de référence et le corps ne forment qu’une image, séparer les éléments utiles. La référence originale reste accessible à l’état zéro.

```json
{
  "version": 1,
  "id": "bolero",
  "output": "Avatar_vNext",
  "reuse": ["BodyNeck", "BodyArms", "StageDress", "StageBoots"],
  "sheets": [{
    "id": "StageCoat",
    "file": "coat.png",
    "transform": [2, 2, 100, 40],
    "pieces": [
      {"id": "Coat", "rows": [[16, 20, 214], [66, 16, 218], [118, 30, 204]],
       "rig": {"part": "PartCoat", "region": "bust", "order": 508, "cell": 16}},
      {"id": "Clasp", "rows": [[48, 108, 126], [68, 108, 126]],
       "rig": {"part": "PartCoat", "region": "bust", "order": 509, "cell": 7, "pin": [334, 156]}}
    ]
  }],
  "seams": [["Coat", "Clasp"]]
}
```

- `pieces ID` donne les panneaux réutilisables de cet état et son rapport `GarmentDescriptor` détaille les attaches. `brief` peut lire une fiche isolée. Pour `compose`, le brief, les PNG et le nouveau patron sont voisins du patron d’origine. Les coutures entre deux panneaux réutilisés sont reprises automatiquement. Déclare les nouvelles coutures dans `seams`. `compose` attribue le prochain indice, les empreintes des PNG, les dimensions, le donneur et les visibilités. Les indices précédents ne changent pas. Une retouche sur place d’un patron existant exige de reporter l’empreinte de `scan` et de garder les `show` explicites. Une fiche seule ne définit pas la géométrie.
- `scan --box x y droite bas` limite l’analyse. Les bords droit et bas sont exclus. `--rgb rMin gMin bMin rMax gMax bMax` isole une gamme de couleurs. Le rapport enregistre les composantes, leurs pixels et les lignes simplifiées. Si `review` est vrai, plusieurs intervalles peuvent occuper la même ligne. Séparer les panneaux ou définir les trous au lieu de remplir l’espace négatif.
- `rows` contient des triplets `[y,gauche,droite]` ordonnés par y croissant, en pixels de l’image, origine en haut à gauche. `holes` soustrait des séries de triplets. `extend` fixe les deux lignes limites de prélèvement du tissu sous une couture. `fade` donne les hauteurs d’estompe en haut et en bas. `underpaint` fournit des masques explicites à combler derrière un détail détachable. Pour le fermoir, nettoyer d’abord son empreinte sur le corsage. `trim` suit un ruban contrasté dans une boîte aux bornes inclusives. Les seuils de canal se règlent en lisant la feuille.
- `transform` indique échelle X, échelle Y, translation X et translation Y vers le canevas. Une pièce peut redéfinir la transformation. `rig.shear` est une paire [pente, ligne pivot] dans l’image. `rig.pin` est en pixels du **canevas**. `rig.cell` contrôle la taille de grille, de 3 à 128 pixels. Un nombre plus petit densifie le maillage. Vérifier la marge d’atlas après chaque ajout.
- Déclare les bons raccords dans `seams`. Une nouvelle feuille recouvrant toutes les anciennes pièces du dessin indique un mauvais découpage. Examine visuellement les raccords même si les aires de contact sont positives. Consigne une demande de nouveau déformateur en l’absence de donneur. Les clés et la physique existantes sont conservées.

## Retouche de panneaux existants

Utilise `revise` pour une correction locale d'un dessin. Un exemple avec la veste et son fermoir sur une même feuille est donné ci-dessous.

```powershell
python -B $outil revise $image $patronSuivant Coat Clasp --output Avatar_v2 --brief $fiche
```

Le PNG doit être à côté du patron, aux dimensions exactes de la feuille et dans le même repère. L’outil crée un patron voisin, renseigne `art.file` et `art.sha256` sur les pièces choisies et indique les états affectés. Il conserve les masques de la feuille, les repères, les donneurs et les autres pièces. Une retouche sur un panneau partagé touche chaque tenue qui l'utilise. Vérifie la liste renvoyée. Pour un élément qui doit varier entre deux états, utilise deux panneaux à visibilité exclusive.

Le brief facultatif désigne un état existant qui utilise tous les panneaux choisis. Garde des noms distincts pour le PNG de retouche, le patron de travail et le CMO3. Compare les bords sous les bras et les raccords du vêtement sur `render --layers`. Un cadrage de même taille peut décaler le dessin. Ajuste alors les `rows` ou la transformation sur la copie. Si l’alpha fait varier les cellules visibles, le maillage peut changer même à placement d’atlas identique. Reconstruis puis contrôle l’export dans le Core.

## Contrats de sortie

`BodyRigDescriptor` sépare `observed`, `declared` et `unavailable`. Le `FitPlan` contient la fiche, les panneaux, les donneurs, les visibilités et les coutures. `layers.json` contient les fichiers, placements et empreintes. `rig.json` récapitule sommets et formes clés. `receipt.json` sert à la reprise. Le `RenderReport` rassemble les mesures post-export avec la portée de la vérification. Pour intégrer le catalogue à une application, garder les ID persistants et transmettre uniquement leur valeur entière avant l’évaluation du modèle. Prévoir un repli pour une version antérieure.
