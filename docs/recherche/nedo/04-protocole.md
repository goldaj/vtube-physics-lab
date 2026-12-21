# 4. Adaptation proposée au Lab et protocole de décision

[Sommaire](README.md) · [Diagnostic](02-jade.md) · [Résultats](03-experiences.md) · [Travaux apparentés](05-sources.md)

Proposition d’ingénierie à tester. Aucune valeur de matière, de latence ou d’acceptation ci-dessous ne constitue une mesure en production.

## Ce que l’on veut voir

Sur un déplacement latéral, les épaules entraînent le haut du gilet sans ouvrir de jour. Les pans suivent avec un léger retard et s’arrêtent progressivement. Le nœud reste solidaire de la taille tandis que ses extrémités ont le droit de continuer leur mouvement. Le tricot garde son épaisseur apparente. Au repos, le tissu se stabilise sans vibration entretenue. Une amplitude plus élevée n’est souhaitable que si elle améliore cette lecture.

| Partie | Ancrer ou préserver | Mouvement à essayer | Principal risque visuel |
|---|---|---|---|
| Gilet d’hiver | Épaules, emmanchures, haut des torsades, alignement des poches | Balancement commun des pans, puis ouverture différentielle si nécessaire | Déformation caoutchouteuse des mailles ou jour à la hanche |
| Ruban | Centre du nœud et attaches | Inertie et retour distincts des pointes | Nœud qui glisse ou oscillation permanente |
| Pantalon à carreaux | Ceinture, entrejambe, chevilles | Souplesse locale autour du genou sur une vraie flexion | Carreaux étirés ou lignes brisées |
| Robe gothique | Dentelle, emmanchures, ceinture, liseré continu | Retard du bas et compression des plis, sous contrôle du geste | Bras coupés, hauteur d’ourlet et broderie instables |
| Robe verte | Silhouette et raccords de référence | Témoin inchangé durant le pilote | Régression par modification d’un groupe partagé |
| Pièces ajustées et base locale | Proportions et attaches | Suivi du corps, mouvement libre minimal | Double mouvement de la peau, ombres ou contours parasites |

Les ombres fixes sous les mèches, les différences de teint et les réserves insuffisantes sous les bras relèvent des [contrôles de matière et de raccords](../../../skills/live2d-outfit/references/raccords.md). Une déformation ne peut dévoiler correctement une zone jamais dessinée. Pour un pli qui change la lumière, prévoir au besoin un calque de creux et de relief piloté par la compression, masqué au vêtement, avec contrôle du scintillement. Tester séparément silhouette, texture et éclairage pour attribuer le gain.

## Voie A · deux sorties Cubism

1. **Capturer.** Dans le lecteur de test, prendre les valeurs avant physique, après physique et avant mise à jour des sommets. Enregistrer temps monotone, pas effectif, variante, poids de fondu, pose, sélecteur, paramètres normalisés, état de la physique et échelle caméra. Suivre quelques repères visibles des attaches, pointes et bords dans le repère du parent. Les images et traces restent locales. Publier les statistiques et les réglages non sensibles.
2. **Isoler l’entrée.** Rejouer le même geste avec la sortie actuelle, puis avec une entrée dédiée au vêtement qui observe l’appui et l’inclinaison réellement utilisés. Si le tronc visible bouge tardivement, alimenter la branche textile au bon moment. Éviter de déplacer tous les groupes, de doubler un signal ou d’écrire deux fois le même paramètre.
3. **Isoler la matière.** Sur une copie de travail, affecter le maillage de maille à une commande et celui du ruban à une autre. Conserver les trois clés spatiales de chacun. Pour que le témoin reste identique, créer si nécessaire deux sorties dédiées à l’hiver, par exemple `ParamJadeKnitHem` et `ParamJadeRibbon`, et laisser `ParamJadeSkirtSway` inchangé pour les autres usages. Vérifier les bornes, les valeurs par défaut et la visibilité par état.
4. **Régler.** Utiliser un décalage d’appui, un arrêt puis un retour brusque. Quantifier l’amplitude, le premier extremum et la décroissance. Ajuster les deux groupes de particules Cubism par recherche bornée sur mobilité, retard, accélération, rayon et échelle de sortie. Tester un ruban plus vif et un tricot mieux amorti, puis l’inverse comme contrôle si la préférence est ambiguë. La masse seule ne détermine pas la fréquence. Éviter de convertir directement des unités de ressort en paramètres Cubism.
5. **Exporter et relire.** Étendre [l’assemblage](../../../tools/wardrobe/runtime_pack.py#L103-L128) pour prendre explicitement en compte le nouveau `physics3.json`. Contrôler dans les fichiers livrés les identifiants, les entrées, les sorties et les groupes préexistants. Vérifier la réinitialisation ou la continuité volontaire au changement de tenue, au retour d’une pause et au rechargement. Revenir au paquet complet antérieur si le modèle et la physique ne concordent plus.

Une courbe cuite dans une animation convient aux gestes connus. Pour le suivi spontané VTS, préférer des formes de déformation exportées et des entrées physiques évaluées en direct. Des courbes et un groupe physique qui pilotent le même axe nécessitent une règle d’arbitrage explicite.

## Voie B · fabriquer des formes avec une simulation réduite

Le précédent le plus proche est [Willett et al. sur l’animation 2D jouée](https://pixl.cs.princeton.edu/gfx/pubs/Willett_2017_SMF/index.php). [Hahn et al.](https://studios.disneyresearch.com/2012/08/05/rig-space-physics/) suggèrent de simuler directement dans les commandes éditables. Une implémentation hors ligne peut suivre les étapes ci-dessous.

### Géométrie

Extraire du patron un maillage de calcul grossier par panneau. Traiter séparément sommet fixé, couture souple, bord libre, réserve masquée et zone de motif. Conserver une correspondance barycentrique vers les triangles de rendu et leurs UV. Le maillage de rendu peut être dense aux bords ou contenir des triangles invisibles. Sa densité n’est pas une estimation de masse. Pondérer la masse par surface utile et densité conventionnelle.

Soit $X_0(p)$ la pose donnée par le rig primaire $p$. Modéliser l’écart dans le repère du parent par $X=X_0(p)+Uq$. Les appuis sont à déplacement résiduel nul. Le mouvement de l’attache excite le tissu via son accélération dans ce repère. Lisser les dérivées avec un filtre causal mesuré, rééchantillonner à pas régulier, borner le rattrapage après une pause. Retirer aussi le zoom et la translation caméra. Une mesure de déplacement global du personnage confondrait animation et tissu.

Pour éviter de refaire le mouvement du corps, s’inspirer de [Complementary Dynamics](https://www.dgp.toronto.edu/projects/complementary-dynamics/). Sur la zone textile, calculer par différences finies le jacobien $J_p$ des seules commandes primaires et vérifier $J_p^TMU\approx0$ après retrait des degrés fixés. Exclure les axes de tissu à apprendre. Éliminer les directions mal conditionnées par SVD tronquée. Si cette contrainte supprime un mouvement utile, préférer une pénalité douce sur la composante redondante.

### Énergie et intégration

Un modèle implicite de départ pour les coordonnées libres minimise

$$
\frac{\|X-Y\|_M^2}{2h^2}
+\sum_{ij} k_{ij}(\|x_i-x_j\|-l_{ij})^2
+\sum_j b_j\|\Delta^2 x_j-\Delta^2 x_j^0\|^2
+E_{\rm couture}+E_{\rm motif}+E_{\rm limite}.
$$

Les longueurs de repos et les secondes différences sont exprimées dans le repère local. Les directions de trame et de chaîne peuvent recevoir des élasticités distinctes. En 2D, la courbure du contour n’identifie pas la flexion hors du plan. Une énergie [ARAP](https://www.dgp.toronto.edu/`tomer/store/papers/rigid2005.pdf) locale sur les carreaux ou la broderie limite le cisaillement visuel. Préserver les recouvrements dessinés aux coutures. Rejeter une proposition qui retourne un triangle utile, découvre un bord ou traverse une limite interdite, puis réduire le pas. Cette vérification discrète ne constitue pas une garantie continue comparable à DAT.

Pour un petit nombre de modes, commencer avec $M_r=U^TMU$, $K_r=U^TKU$ et amortissement positif. Sur une zone stable, préparer une factorisation de $M_r+hC_r+h^2K_r$. Recalculer si les attaches, la pose, le pas ou la matière modifient la matrice. Si des contraintes non linéaires dominent, comparer [XPBD](https://mmacklin.com/xpbd.pdf) avec compliance divisée par $h^2$, et [Projective Dynamics](https://www.tiantianliu.cn/papers/bouaziz14projective/bouaziz14projective.html) avec projections locales. Garder les mêmes attaches et les mêmes entrées pour tous.

### Compression vers le rig

Construire $U$ à partir de déformations d’artiste ou de résidus simulés sur gestes d’ajustement. Tester 1, 2, 3 puis 6 modes en projection idéale, puis dans le vrai rig avec ses limites. Ajuster les valeurs en minimisant une erreur locale pondérée, avec régularisation des écarts entre images et bornes par paramètre. Pondérer davantage les contours visibles, la dentelle et les pointes du ruban. Refaire le test sur les sommets réexportés, en contrôlant les poses intermédiaires et les combinaisons extrêmes.

Si la projection idéale échoue, modifier les formes ou le nombre de commandes. Si la projection réussit mais le rejeu échoue, travailler l’entrée, les délais ou le solveur. Si les deux passent et que la préférence ne change pas, examiner la matière et le dessin. Une base adaptée aux poses comme chez [Hahn et al. 2014](https://studios.disneyresearch.com/2014/07/27/subspace-clothing-simulation-using-adaptive-bases/) est à réserver aux rotations qui mettent en défaut la base fixe.

## Voie C · apprentissage ou référence 3D conditionnels

- **Filtre maison.** Uniquement si le profilage montre un coût de résolution limitant. Commencer par le [filtre linéaire](experience.py). Comparer au solveur direct, à PCG et à une méthode sans apprentissage de même temps mural. Si le système varie, entraîner sur plusieurs pas, masses, raideurs, amplitudes et topologies autorisées. Conditionner la correction sur des rapports sans dimension comme $h^2 k/m$ et sur le masque d’attache. Tester une petite agrégation de voisins avec historique, normalisation protégée près du repos, pas borné et repli classique. Mesurer aussi la dérive sur un cycle long. Réserver prêt-à-exporter les seules formes qui améliorent le rendu.
- **Référence 2,5D ou 3D.** Si une jupe passe devant puis derrière un membre, construire localement des volumes simplifiés, des épaisseurs, des paires de collision permises et la caméra, avec validation artistique. [Jain et al.](https://la.disneyresearch.com/publication/augmenting-hand-animation-with-three-dimensional-secondary-motion/) ont déjà combiné une animation dessinée et une jupe simulée. La base locale aide aux proportions. Une vue frontale seule ne détermine ni le dos, ni l’aisance de coupe, ni les propriétés mécaniques. Faire varier la profondeur supposée et vérifier la robustesse de la projection. Une superposition de pixels ne suffit jamais à décider un choc.
- **NeDO complet.** Après validation d’une géométrie 3D et des droits, produire hors ligne des trajectoires candidates. Confronter la même scène à VBD ou à une référence convergée. Conserver matériaux, contacts, pas, conditions initiales et procédures de troncature comparables. Mesurer les temps à erreur égale et les erreurs à temps égal, avec échauffement, synchronisation GPU, versions, mémoire maximale, décompte d’échecs et plusieurs répétitions. Vérifier la déviation éventuelle des articulations imposées. Reprojeter, compresser et rejouer le résultat dans Cubism avant de décider. Écarter cette voie si le rig élimine le gain.

## Expérience décisive à préenregistrer

| Condition | Variable modifiée | Hypothèse réfutable |
|---|---|---|
| A0 | v57 inchangée | Établir le bruit, la plage naturelle et les défauts de départ. |
| A1 | Entrée ou gain dédié, un seul axe | Une excitation suffisante explique à elle seule une amélioration visible. |
| A2 | Même entrée, deux axes et réponses différentes | Le déphasage améliore le rendu à amplitude de maille comparable. |
| B | Même entrée et nombre d’axes, formes issues de la simulation réduite | La géométrie améliore les silhouettes et les motifs. |
| C | Même représentation, solveur appris ou référence 3D, un changement à la fois | Le gain additionnel survit à la compression et à la lecture réelle. |

1. **Échantillonnage.** Séparer par familles entières les gestes de réglage et les gestes réservés. Fixer variantes, cadrage, tenue, coiffure, éclairage, gains et fond. Conserver un repos complet de 36 s, une accélération suivie d’un arrêt, un mouvement asymétrique, une combinaison de gestes et un retour de pause. Évaluer à 30 et 60 Hz et avec une trace réelle irrégulière. Distinguer à chaque fois le signal naturel et l’excitation forcée de diagnostic.
2. **Sécurité visuelle.** Exiger zéro nouveau trou visible, triangle utile retourné, double vêtement, fuite de texture privée ou perte d’expression sur les cas examinés. Vérifier l’aire signée relative au neutre, la longueur de bord, les distances entre coutures appariées, la couverture alpha des réserves et la distorsion locale des motifs. Définir les tolérances par rapport au témoin et à la résolution de livraison avant d’observer les variantes.
3. **Dynamique.** Par pièce et par geste, mesurer en pixels d’écran la course résiduelle et son p95, l’erreur de pointe, le retard à l’arrêt, le temps de stabilisation et le temps en butée. Une corrélation de phase est indéterminée si l’entrée varie à peine. Pour un signal périodique, préciser la fréquence et limiter la recherche de retard à une fenêtre plausible. Rapporter séparément les échecs et les reprises de position.
4. **Coût.** Mesurer les p50, p95 et p99 des images entières et le temps supplémentaire de physique après échauffement, plus mémoire et taille du paquet. Pour 60 Hz le budget total est 16,67 ms, à 30 Hz il est 33,33 ms. Comparer à l’application habituelle sur le même appareil à charge comparable. Séparer coût de fabrication hors ligne et coût de lecture. Les [mesures de fabrication](../../auto-clothing/06-MESURES-FABRICATION.md) restent indépendantes.
5. **Perception.** Montrer à l’aveugle des paires courtes, ordre équilibré, sans nom de méthode. Demander préférence, égalité possible, puis défaut constaté. Faire deux lectures, en pied et au cadrage habituel. Compter les victoires, égalités et défaites par **geste**, signaler les désaccords. Avec un seul propriétaire, la conclusion vaut pour son usage. Pour une étude externe, déterminer au préalable l’effet d’intérêt, dimensionner le panel et estimer l’incertitude par rééchantillonnage des personnes et familles de gestes, jamais des images prises pour des sujets indépendants.
6. **Décision.** Garder la variante la plus simple que le propriétaire préfère de façon répétée sur les gestes réservés, sans nouvelle anomalie ni perte de cadence. En cas d’égalité, conserver le témoin moins coûteux. Un gain numérique sans bénéfice visible ne justifie pas une dépendance supplémentaire. Arrêter dès que le besoin est satisfait.

Le premier lot utile est A0–A2 sur Jade. L2 exige une vraie session VTube Studio et un retour vérifié à la configuration initiale. La validation Android sur téléphone est une preuve distincte. L3 sur un autre humanoïde reste reporté selon le périmètre du projet.
