# Architecture de recherche modulaire

```text
Séquences IA / VTS ou démonstration automatique
             │ (timings + IDs de paramètres, versionnés)
             ▼
  Core portable : schema → interpolation → horloge de replay
             │
             ├─────> banc Physics Lab : masse/ressort/amortissement
             │                  │
             │                  └─> prototype de vêtement 2D
             │
             ├─────> aperçu géométrique synthétique autonome sans assets tiers
             ├─────> futur Cubism SDK Web (binaire obtenu sous licence utilisateur)
             └─────> futur adaptateur VTube Studio (WS + autorisation explicite)

Distribution plus tard : manifest de version + assets autorisés,
cache PWA mobile / cloud optionnel; pas de serveur de production requis pour rejouer.
```

## Contrat de données v1
`vtube-physics/replay`, `version:1`, `durationMs` (0 à 600 000), `channels` avec IDs autorisés, limites `min/default/max`, `keys` en temps croissant. La sérialisation canonique ne stocke ni assets, ni mot de passe, ni vidéo, ni snapshot sensible.

## Choix de départ
JavaScript ECMAScript modules, Node 22 pour tests, UI statique sans runtime propriétaire ni dépendances, production de JSON validé. Les calculs purs sont importables depuis Node et navigateur. Le web prototype peut illustrer un squelette fictif uniquement.

## Pont vêtements
Sur corps canonique, points d'attache (cou/épaules/hanches) sont fournis *par la démo*. Le placement/maillage se calcule sans rig vestimentaire manuel. Dans un vrai modèle Live2D, retrouver ces attaches depuis `.moc3`/ArtMesh n'est pas garanti. Essayer des repères explicites / inférence sur PSD/segments. VTube Studio ItemPin peut attacher un élément à un ArtMesh mais ne l'intègre pas automatiquement à l'animation/deformation du modèle.

## Licences
`Cubism Core` n'est pas distribué sur GitHub selon la documentation officielle. Les licences SDK et de publication doivent être vérifiées à l'étape d'intégration réelle. Le POC n'inclut aucun composant propriétaire.

## Réemploi des outils

[Gestuelle 2D](../tools/wardrobe/gesture/README.md) · `inspect_rig` lit l’arbre de `cubism_document`. `motion` et `retarget` transforment les trajectoires et les attaches en données pour les deux lecteurs. Le consommateur choisit le geste, fournit son profil et place le lecteur après l’habillage, avant la projection et le rendu. Le cache de géométrie, les profils, les commandes du modèle conversationnel et les preuves de rendu restent chez le consommateur.

La démo, les outils de fabrication et les études restent autonomes. Le registre `research/` décrit le travail et les preuves. Il ne pilote ni la physique ni l’éditeur. Les expériences gardent leurs propres dépendances, licences et autorisations.

| Fonction exportable | Référence maintenue ici | Contrôle de transfert |
|---|---|---|
| Extraction de calques | [Repérage](../tools/wardrobe/trace_panels.py) et [découpe](../tools/wardrobe/layers.mjs) | Recomposer les pixels visibles et l’alpha, examiner les pièces jointes et les trous |
| Assemblage PSD | [Feuilles et atlas](../tools/wardrobe/layers.mjs) | Vérifier les noms, positions, transparence, ordre et pixels de chaque calque et du composite |
| Simulation 2D | [Ressort](../src/physics.mjs) et [rejeu](../src/replay.mjs) | Rejouer les mêmes clés aux mêmes instants et distinguer fréquence de calcul et cadence d’affichage |
| Qualité des animations | [Mesures](../src/garment-quality.mjs) et [lecteur](../experiments/hiver-v57/comparer.html) | Comparer les échantillons, les extrêmes, les déformations et les témoins négatifs, puis examiner le rendu séparément |
| Mesure de production IA | [Relevés de fabrication](auto-clothing/06-MESURES-FABRICATION.md) | Retrouver les deux observations sans compter deux fois le cache et sans inférer un prix du quota |

Le transfert d’une fonction ne déplace pas sa source. Tout nouvel écart doit être expliqué et testé des deux côtés avant de changer une référence. Les patrons, coutures, grilles de déformation, intégrations Cubism et VTS restent du ressort de l’atelier.
