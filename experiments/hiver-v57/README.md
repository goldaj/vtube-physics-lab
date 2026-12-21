# Jade · Le gilet d’hiver en mouvement

**Pilote du 21 décembre 2026 · r21 v57 · niveau L1 · préférence visuelle ouverte**

Le gilet peut suivre le buste tout en laissant les extrémités du ruban continuer leur course. Le modèle public d’origine liait le mouvement de la flanelle à celui du ruban. Le premier gain concret vient de la séparation des matières. Sur le geste d’essai, le repère des carreaux bougeait de 2,49 px sous la seule action du canal textile. Le déplacer davantage en augmentant simplement le gain portait cette dérive à 6,32 px. **Les trois propositions maintiennent le repère des carreaux et celui du nœud à 0 px de dérive** par rapport au corps.

L’[étude de faisabilité NeDO](../../docs/recherche/nedo/README.md) a motivé une première expérience légère. Une projection élastique hors ligne prépare les formes de la maille. Les groupes de physique Cubism animent ces formes à la lecture. Aucun poids neuronal ni solveur 3D n’est utilisé. La préférence pour une inertie ou une autre reste à mesurer.

## Essai dans Jade pour Android

Le pilote est accessible depuis [Jade pour Android 2.4.3](https://github.com/goldaj/jade-vtuber/blob/26939fce3ad23b2ec9e505521c8f1c91ae9bcf5d/android/jade/README.md#essayer-le-gilet-en-mouvement). **Config → Apparence → Tenue → Test dynamique** ouvre **Physique** et **Rejouer les appuis · 13 s**. B est le point d’entrée pour observer les brins séparés. A2 les réunit, A1 y associe le tricot. Revenir à **Cozy hiver** rétablit le témoin A0. La commande de rejeu appartient aux seuls essais A1, A2 et B. Le film conserve la comparaison simultanée avec A0.

Le [contrôle sur émulateur](https://github.com/goldaj/jade-vtuber/blob/26939fce3ad23b2ec9e505521c8f1c91ae9bcf5d/docs/operations/handoffs/2026-12-21-codex-test-dynamique.md#protocole-et-vérification-distincte) porte sur les trois valeurs de sortie de Cubism Java. Le rejeu suit les 780 échantillons de [gestes.py](gestes.py) pour les trois entrées du solveur textile. La lecture à l’écran et les expressions continuent à la cadence de l’application. Les écarts observés sur Android ont leur propre tableau, séparé des relevés Web du pilote. Le téléphone physique et la préférence visuelle restent à documenter.

## Voir et reproduire

- [Protocole avant réglage](protocole.md) et amendement · [méthode et contrôles](methode.md) · [résultats détaillés](resultats.md) · [données agrégées](resultats.json) · [répétition](repetition.json).
- [Reproduction en ligne de commande](reproduction.md) · [lecteur hors ligne à copier auprès des vidéos](comparer.html).
- [Branche Jade, sources et physique au commit de l’expérience](https://github.com/goldaj/jade-vtuber/tree/7d7be59c5eae244d27a9d202cb8e3df220d507b5/jade-modeling/recherche/hiver-v57) · [passation ART-017](https://github.com/goldaj/jade-vtuber/blob/7d7be59c5eae244d27a9d202cb8e3df220d507b5/docs/operations/handoffs/2026-12-21-codex-hiver-dynamique.md).
- Les films, les traces et les comptes rendus bruts restent dans le rapport local `Jade-Hiver-Dynamique-2026-12-21`. Le Lab contient les programmes et des résultats sans images du personnage. Aucun SDK n’est distribué.

## Ce que l’on compare

| Repère du film | Gilet | Ruban | Question |
|---|---|---|---|
| A0 · Actuel v57 | Géométrie et groupe livrés | Le panneau comprend du pantalon | Que voit-on aujourd’hui ? |
| A1 · Mouvement lié | Forme élastique, commande amortie | Les deux pointes ont la même commande que la maille | Que gagne-t-on avec la nouvelle découpe et une seule réponse ? |
| A2 · Ruban libre | Identique à A1 | Un pendule commun aux deux pointes | Décaler le ruban par rapport au gilet est-il préférable ? |
| B · Brins séparés | Identique à A1 | Chaque pointe a sa dynamique | Cette asymétrie améliore-t-elle la lecture à l’arrêt ? |

L’étude initiale nommait « B » une future comparaison de géométries. **B dans le film désigne les brins**. Les trois nouvelles variantes utilisent le même tricot pour isoler l’effet du temps. L’effet de la forme seule est ici quantifié hors ligne sur les arêtes. Un cinquième calcul de contrôle, le gain seul sur l’ancien rig, figure dans les mesures. Il ne fait pas partie des propositions.

## Lecture du film

`Comparatif-Jade-Hiver.mp4` dure 53 s en 1 920 × 1 080, 30 images/s. Les ralentis utilisent les vrais calculs à 60 Hz. Les déplacements n’ont pas été amplifiés au montage.

| Début | Ce qu’il faut regarder |
|---:|---|
| 0 s | Les quatre modèles à la même échelle sur les changements d’appui prescrits. |
| 8 s | A0 et A1, poches et bord du gilet par rapport aux carreaux. |
| 15,5 s | A1 et A2, réponse du ruban au demi-ralenti. L’écart entre pointes gauches culmine vers **20,7 s** dans ce plan. |
| 24 s | A2 et B, retour des deux brins à demi-vitesse. Écart maximal à gauche vers **29,2 s**. |
| 32,5 s | Les mêmes gestes à vitesse réelle, cadrage suivi sur la taille pour les quatre conditions. |
| 39,5 s | Sept secondes de la boucle de repos, de 16,5 à 23,5 s dans la source. |
| 46,5 s | Silhouettes en pied et arrêt. |

Pour choisir librement une paire, ouvrir localement `Comparer.html` à côté de `Plans-synchronises.mp4` et du montage. Le lecteur découpe chaque paire dans une même image vidéo. Il donne accès aux 13 s d’appuis puis aux 36 s complètes de repos. À 4,1 s du geste dirigé, les trajectoires des pointes se distinguent davantage que ne le laissent penser leurs amplitudes maximales pourtant proches.

## Jugement perceptif

Pour une première lecture avec les identités masquées, commencer par **Comparer à l’aveugle** avant de regarder le film légendé. Faire la série sur les appuis à vitesse normale, puis une seconde sur le repos. Les six paires sont mélangées. Chaque variante apparaît au moins une fois de chaque côté. Le lecteur affiche les positions et les choix à la fin, sans envoi et sans conservation après fermeture du relevé. Une préférence, une égalité et un défaut observé ont des sens différents. Un exemple de fiche à conserver localement figure dans les [résultats](resultats.md#fiche-de-décision).

Le contrôle de lecture montre qu’un calcul à 30 Hz atténue le mouvement. Une expérience complémentaire à deux sous-pas rapproche la commande de la référence à 60 Hz. **Cela mérite une vérification sur le lecteur cible avant toute livraison.** Le choix, la bascule à chaud et l’intégration ne sont pas exécutés ici. La production de Jade reste inchangée.
