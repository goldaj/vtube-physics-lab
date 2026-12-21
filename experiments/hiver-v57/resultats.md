# Résultats · Quelle différence peut-on vraiment voir ?

[Sommaire](README.md) · [Méthode](methode.md) · [Données agrégées](resultats.json) · [Reproduction](reproduction.md)

**Conclusion de fabrication.** Le tricot peut se déplacer davantage sans que le nœud entraîne les carreaux. La séparation du ruban change surtout **le moment du retour**. Les trois nouvelles versions ont la même course de gilet et presque la même excursion des pointes sur le geste dirigé. Leurs positions relatives diffèrent sensiblement près de l’arrêt. À l’échelle d’une silhouette entière, l’effet au repos reste petit. Aucune variante n’a encore gagné de comparaison humaine.

## 1. Observation principale sur le geste réservé

Les valeurs ci-dessous sont en pixels du canevas, après soustraction du parent à pose identique. TEST dure 13 s à 60 Hz. Le centile porte sur la valeur absolue de la composante horizontale du repère d’ourlet gauche. Les autres excursions sont les maxima de la norme du déplacement. Le retour est compté depuis 10,55 s au seuil de 0,02 de la demi-course.

| Cas | Ourlet max. | Ourlet p95 horizontal | Pointe G max. | Pointe D max. | Nœud max. | Carreaux max. | Retour stable |
|---|---:|---:|---:|---:|---:|---:|---:|
| A0 · actuel | 2,91 | 2,49 | 2,69 | 2,69 | 0,019 | 2,49 | 0,050 s |
| Gain seul sur A0 | 7,38 | 6,33 | 6,81 | 6,81 | 0,049 | 6,32 | 0,233 s |
| A1 · lié | 25,04 | 21,70 | 25,27 | 24,78 | 0 | 0 | 0,150 s |
| A2 · ruban libre | 25,04 | 21,70 | 25,72 | 25,41 | 0 | 0 | 0,150 s |
| B · brins séparés | 25,04 | 21,70 | 26,40 | 26,18 | 0 | 0 | 0,350 s |

Le témoin à gain seul monte jusqu’à 0,618 de commande contre 0,613 pour la maille des candidats. L’écart d’ourlet à niveaux de commande voisins montre le rôle des formes du rig. Le contrôle historique déplace la flanelle avec le lien. Les nouveaux repères de carreaux, du nœud et de la manche de contrôle restent fixes relativement au parent. Cet écart A0 → A1 est composite. On ne peut l’attribuer entièrement à l’optimisation de forme.

**L’instant le plus discriminant** est la fin du changement d’appui autour de 4,1 s. Comparée à A1 au même instant, la pointe gauche d’A2 se trouve jusqu’à 20,83 px plus loin, pour un écart quadratique moyen de 6,55 px sur la séquence. Entre A2 et B, le maximum passe à 15,10 px à gauche et 8,62 px à droite. En cadrage ruban du film, les deux maxima à gauche correspondent respectivement à environ 29,6 et 21,4 px dans l’image Full HD. En plan en pied, les mêmes différences ne représenteraient que 3,46 et 2,51 px. Le changement de plan et le ralenti rendent l’effet plus facile à examiner.

La figure locale `Mouvement.svg` montre pourquoi le changement d’appui est révélateur. À 4,10 s, la pointe gauche d’A1 est encore à 12,1 px à gauche de sa position héritée du parent. Celle d’A2 est déjà revenue 8,6 px à droite. Dans B, les deux extrémités sont simultanément de part et d’autre de leurs positions de référence, à −6,1 et +14,9 px. Ces écarts signés sur un seul axe se distinguent des normes euclidiennes du tableau.

Le maximum de la différence de déplacement horizontal entre les brins est de 0,91 px pour A1, 0,86 pour A2 et 22,77 pour B. Une commande partagée peut produire un petit écart géométrique entre deux pointes distinctes. Sur B, l’écart horizontal minimal entre les centres des extrémités est de 73,30 px sur TEST. Aucune contrainte de contact n’est résolue.

## 2. Stabilité selon le geste et la fréquence

| Geste et pas | Instants | Ourlet A0 | Ourlet commun A1, A2, B | Pointe G A1 | Pointe G A2 | Pointe G B |
|---|---:|---:|---:|---:|---:|---:|
| CAL 60 Hz | 481 | 3,43 | 30,04 | 30,32 | 32,08 | 31,97 |
| CAL 30 Hz | 241 | 2,33 | 20,06 | 20,25 | 24,75 | 26,58 |
| TEST 60 Hz | 781 | 2,91 | 25,04 | 25,27 | 25,72 | 26,40 |
| TEST 30 Hz | 391 | 1,91 | 16,43 | 16,59 | 19,47 | 19,07 |
| IDLE 60 Hz | 2 161 | 0,42 | 3,38 | 3,42 | 3,81 | 4,69 |
| IDLE 30 Hz | 1 081 | 0,22 | 1,72 | 1,74 | 1,13 | 1,42 |
| RAF local répété | 741 | 2,88 | 24,80 | 25,05 | 25,85 | 26,30 |
| PAUSE imposée | 754 | 2,91 | 25,04 | 25,27 | 29,63 | 28,25 |

Ces huit traces totalisent **6 631 instants par condition**. Chacune comporte un instant initial. Il n’y a eu aucune saturation selon le seuil de 0,99999. Le résidu maximal à partir de deux secondes après arrêt est nul à la précision sauvegardée. Le retour stable le plus long atteint 1,25 s pour B sur CAL à 30 Hz. Le bloc local de 91 intervalles présente un minimum de 16,5 ms, une médiane de 16,7 ms, un p95 de 25,05 ms et un maximum de 33,4 ms. Les résultats d’une pause artificielle montrent que le retour d’une interruption peut augmenter l’excursion de certaines pointes.

À 1 240 px de hauteur de canevas, le facteur d’échelle est 0,248. Sur TEST à 60 Hz, l’ourlet passe d’environ 0,72 à 6,21 px à l’écran. Sur la boucle IDLE complète, son maximum passe de 0,10 à **0,84 px**. Les mesures de la [première étude](../../docs/recherche/nedo/02-jade.md) portaient sur une autre fenêtre et le lecteur en fonctionnement. Le film montre un extrait du repos, puis le lecteur par paires permet d’examiner tout le cycle.

## 3. Projection élastique hors ligne

Les critères définis par [l’amendement](protocole.md) concernent la maille. L’amplitude horizontale maximale vaut 44 px dans toutes les lignes. Les pourcentages portent sur les arêtes, y compris les triangles de support hors pigment. Le ratio d’aire rapporte l’aire signée après transformation à celle du neutre.

| Raideur numérique | Allongement absolu p95 | Maximum | Ratio d’aire minimum | Excursion verticale | Itérations |
|---:|---:|---:|---:|---:|---:|
| Consigne lisse | 4,901 % | 36,68 % | 0,639 | 5,50 px | 0 |
| 0,25 | 4,651 % | 24,64 % | 0,773 | 5,72 px | 15 |
| 1 | 4,186 % | 14,56 % | 0,869 | 5,95 px | 29 |
| 4 | 3,391 % | 7,19 % | 0,935 | 7,56 px | 56 |
| 12 | 2,509 % | **4,27 %** | **0,958** | 10,30 px | 96 |
| 32 | 1,938 % | 5,95 % | 0,942 | 13,14 px | 153 |
| **80 retenu** | **1,575 %** | 6,75 % | 0,934 | 15,27 px | 209 |

Le compromis est réel. La valeur 80 minimise le centile retenu sur la grille et garde l’excursion verticale sous 18 px. Le résidu relatif du système avant renormalisation vaut $8{,}81\times10^{-10}$. La valeur 12 donne un meilleur pire cas. Si les torsades ou un coin de la poche surprennent en mouvement, comparer 12 et 80 avec les mêmes commandes avant d’affiner la grille. Aucune identité de matériau réel ne peut être déduite de ce coefficient.

Après export et relecture native, la maille présente un p95 de 1,5752 %, un allongement maximal de 6,75 % et un ratio d’aire minimum de 0,93365. Les pointes ont des p95 de 6,50 et 6,28 %, avec des maxima de 18,12 et 17,15 % sur la grille complète à pleine course. La courbure préserve mieux la ligne centrale que ses bords. La valeur minimale de l’aire signée relative parmi les poses combinées examinées est de 0,81857. Aucune inversion n’a été observée sur ces essais discrets.

## 4. Réglages, témoins et intégrité

Les indices de ligne partent de zéro dans la grille des 240 essais. Les valeurs d’échelle sont arrondies à six décimales dans le paquet. Les cibles et les coûts sont conservés dans le champ `calibration` de [resultats.json](resultats.json).

| Sortie | Ligne | Mobilité | Retard | Accélération | Rayon | Échelle | Premier minimum relatif à 1,2 s | Rebond relatif |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Maille | 20 | 0,64 | 0,82 | 1,6 | 8 | 1,321893 | −150 ms | 0 % |
| Ruban | 160 | 0,89 | 0,52 | 2,3 | 5 | 1,411892 | −250 ms | 23,9 % |
| Gauche | 163 | 0,89 | 0,67 | 1,0 | 8 | 1,275155 | −183 ms | 12,0 % |
| Droite | 191 | 0,91 | 0,52 | 2,3 | 4 | 1,437998 | −283 ms | 32,2 % |

- **Racines** · Contrôle de 641 sommets de maille sur 1 346, 35 sur 346 à gauche et 36 sur 320 à droite. Les sommets de contrôle sont en amont de la coupe avec une marge de 0,05 px. Écart maximal nul. La maille des trois candidats coïncide sur toutes les traces.
- **Autres tenues** · Aux états 0, 1 et 2, mêmes ensembles de 26, 30 et 33 objets visibles respectivement sur une pose par état, aucune pièce d’hiver et aucun décalage de sommet visible relevé. Ces poses ne garantissent pas la transition à chaud.
- **Continuité** · Neuf contrôles de 467 200 pixels chacun sur la page finale. Alpha minimum 255 sur les trois configurations neutres avec sortie de maille à −1, 0 et +1 et sur les six extrêmes retenus dans TEST. Les manches et les contours extérieurs ont aussi fait l’objet d’une lecture visuelle ciblée.
- **Rejeu** · Écart maximal nul entre les 53 paramètres communs. Écart entrée commandée / lue inférieur à $4{,}64\times10^{-7}$. Les trois manifestes relus indépendamment depuis le disque donnent un maximum de 0 sur 781 × 56 valeurs par variante relativement aux données du film.
- **Chargement** · 34 fichiers de ressources plus trois manifestes pour le dossier mutualisé. Taille des fichiers nécessaires à un seul cas, sans compter deux fois une référence ni inclure l’éditeur, 35 172 501 octets pour A0, 35 284 267 pour A1, 35 285 721 pour A2, 35 287 178 pour B. La différence maximale est de 114 677 octets. Ces tailles ne prédisent ni la mémoire vive ni la taille d’un APK.

## 5. Cadence et coût · essais exploratoires après rendu

Le film intègre à 60 Hz. Sur TEST, calculer une seule fois à chaque image de 30 Hz réduit de 34,4 % le maximum de l’ourlet commun. Le [lecteur officiel de paramètres](https://github.com/Live2D/CubismWebFramework/blob/develop/src/physics/cubismphysicsjson.ts) et [l’intégrateur officiel](https://github.com/Live2D/CubismWebFramework/blob/develop/src/physics/cubismphysics.ts) décrivent une cadence physique. Une copie avec `Meta.Fps=60` a donné ici exactement les mêmes cinq commandes échantillonnées que la copie sans ce champ, sur TEST et IDLE à 30 Hz. Cette observation est propre à la pile installée.

[cadence.py](cadence.py) intercale la moyenne des deux poses mesurées à 30 Hz et effectue deux pas de 1/60 s à l’arrivée de la seconde. La référence est la vraie trajectoire à 60 Hz, sous-échantillonnée aux temps communs. L’erreur RMS porte sur la **commande** normalisée. Les sorties historiques ne doivent pas être recalculées en double dans l’application. Rejouer seulement les groupes supplémentaires donne les mêmes trois signaux textiles que le rejeu complet en sous-pas, sur ces deux traces.

| Geste | Commande | Un pas | Deux sous-pas |
|---|---|---:|---:|
| TEST | Maille | 0,108378 | 0,000337 |
| TEST | Ruban commun | 0,084806 | 0,000950 |
| TEST | Pointe gauche B | 0,107899 | 0,000386 |
| TEST | Pointe droite B | 0,069216 | 0,001342 |
| IDLE | Maille | 0,016724 | 0,000009 |
| IDLE | Ruban commun | 0,012501 | 0,001004 |

Les gestes sont lisses et connus. Le calcul à deux pas constitue une piste pour un lecteur à 30 Hz. Les grandes interruptions, la reconstruction de mouvements rapides entre deux poses et les cadences variables restent des problèmes distincts. Aucune correction de cadence n’a été intégrée dans l’application ni dans le film.

[cout.js](cout.js) mesure en arrière-plan un modèle à la fois sur un canevas WebGL de 720 × 1 280, avec lecture d’un pixel central pour attendre la fin du dessin. Les ressources sont préchargées. On effectue quatre passages équilibrés en ordre, chacun avec 32 images d’échauffement et 120 chronométrées par cas. Les temps d’image comprennent les entrées, la physique, le Core et le rendu synchronisé. Ils excluent l’interface de Jade, le suivi, l’encodage vidéo et le rafraîchissement physique de l’écran. La dernière colonne donne la médiane de 64 moyennes de 128 appels mesurant uniquement la pose et la physique.

| Condition | p50 image | p95 image | p99 image | Entrée + physique |
|---|---:|---:|---:|---:|
| A0 | 4,0 ms | 8,9 ms | 9,8 ms | 32,0 µs |
| A1 | 4,2 ms | 9,1 ms | 11,7 ms | 33,6 µs |
| A2 | 4,2 ms | 9,5 ms | 12,6 ms | 33,2 µs |
| B | 4,1 ms | 9,1 ms | 11,1 ms | 34,4 µs |

Une seule machine en utilisation normale, un seul contexte de test et des fenêtres corrélées ne permettent pas de classer ces petites différences de coût. Ces chiffres ne prédisent pas le débit sur téléphone. Aucun profil de mémoire de pointe n’a été réalisé. Les 96 Mio réservés au Core dans le banc à deux modèles sont une configuration de lecture.

## 6. Répétition depuis un répertoire vide

Une seconde exécution a reconstruit les sources, réassemblé l’export Cubism existant, refait les 240 essais de calibration, recalculé les trajectoires et les contrôles, puis rendu et décodé les deux films. Le bloc de 91 intervalles est le même. Les [résultats de répétition](repetition.json) proviennent de [repetition.py](repetition.py). Les deux passages emploient le même poste, les mêmes outils et le même export MOC3. C’est une mesure de répétabilité locale.

Les neuf documents de mesures hors chronométrage et les **108 tableaux des 22 fichiers NPZ** concordent, types et valeurs compris. La courbe de lecture, le PSD, le CMO et la page du comparateur sont reproductibles octet pour octet. Dans les deux bilans globaux, seules les rubriques `timing` et `films` changent. Les médianes de rendu de la seconde passe sont comprises entre 4,0 et 4,1 ms et les p95 entre 6,71 et 7,90 ms. La variation entre deux passages rend peu convaincant un classement de coût entre variantes.

Les fichiers H.264 ont des empreintes différentes. Les filtres [SSIM](https://ffmpeg.org/ffmpeg-filters.html#ssim) et [PSNR](https://ffmpeg.org/ffmpeg-filters.html#psnr) de FFmpeg comparent les trames décodées en YUV 4:2:0 à huit bits, avec le même découpage et le même ordre de présentation. Le tableau utilise la moyenne arithmétique et le minimum de la valeur SSIM globale par trame, et le minimum du PSNR global par trame.

| Fichier | Images comparées | SSIM moyen | SSIM minimum | PSNR minimum | Images identiques |
|---|---:|---:|---:|---:|---:|
| Montage de 53 s | 1 590 | 0,998630 | 0,996025 | 46,85 dB | 318 |
| Planche de 49 s | 1 470 | 0,997815 | 0,995480 | 47,60 dB | 35 |

Ces petits écarts n’ont pas été isolés entre rendu graphique et compression. Ils ne mesurent ni la fidélité à un vrai vêtement ni une préférence visuelle. Le rendu avec encodage a pris 129,65 puis 129,17 s pour le montage, 191,31 puis 192,03 s pour la planche. Ces temps excluent préparation, réglage, chargement, mesure, vérification et documentation. Ils ne constituent pas une nouvelle mesure du coût de fabrication de la tenue v57.

## 7. Reprises et limites de l’expérience

- Au premier export, le gilet dévoilait un manque de carreaux et un second bord vert. Le fond a été prolongé, la chemise et le nœud séparés. Une dernière réserve de maille emportait une pointe de revers près de la main. Sa correction a changé un calque sur 42. Le MOC3 des deux derniers exports est identique. La vérification d’alpha et les vidéos utilisent la texture finale.
- Lors des premiers essais de rendu côte à côte, le témoin pouvait rester immobile après chargement du second MOC3. Les prises ont été écartées. Réserver la mémoire du Core avant les deux chargements et tester les sommets de manche a rétabli deux géométries mobiles concordantes. Cette intervention n’établit pas à elle seule une cause interne du SDK.
- Le procédé a demandé un tracé spécifique des deux liens, des seuils de masque et une retouche de poignet. Il y a eu trois exports d’éditeur. Un seul vêtement ne permet pas d’estimer un taux d’autonomie. La reprise depuis un dossier neuf a reproduit le PSD et le CMO3 bit à bit. Un nouvel export graphique peut dépendre de l’éditeur et du poste.
- Le pilote n’atteste ni station debout dans une session de suivi VTS, ni lecture Android, ni assise, ni masquage pendant un changement en direct. Aucun apprentissage ni validation sur un autre avatar n’a eu lieu. Le vêtement reste une illustration frontale. Les variations d’éclairage et les plis hors du plan ne sont pas simulés.

## Fiche de décision

En local, conserver une ligne par paire et par geste. Le lecteur masque les noms pendant la série, puis restitue le résultat. Si le montage légendé a déjà été vu, noter cette exposition préalable. La présentation masquée ne rend pas les mouvements méconnaissables. Un unique propriétaire peut exprimer sa préférence, sans conclusion générale sur les spectateurs.

| Date | Geste et cadrage | Vitesse | Gauche | Droite | Préférence ou égalité | Défaut, instant et raison |
|---|---|---|---|---|---|---|
| À renseigner | | | | | | |

La recette automatisée du lecteur utilise des choix simulés sans valeur perceptive. Aucun vote humain n’est enregistré dans ce dossier. Si le propriétaire ne perçoit pas de bénéfice en situation normale, conserver A0. Sinon préférer la variante la plus simple qui répond à son choix sans introduire de défaut. Toute migration nécessite un contrôle du paquet cible avec les textures et le sélecteur appropriés.
