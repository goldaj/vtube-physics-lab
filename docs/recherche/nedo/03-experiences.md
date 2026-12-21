# 3. Expériences reproductibles

[Sommaire](README.md) · [Analyse du vrai modèle](02-jade.md) · [Code L0](experience.py) · [Résultats L0](experience.json) · [Code L1](sonde.py) · [Résultats L1](sonde.json)

## Questions isolées

**Q1.** Si l’on connaissait la déformation exacte, combien de mouvements indépendants faudrait-il pour la représenter sur un cas simple ?

**Q2.** Peut-on apprendre à corriger un état par échanges entre voisins et mémoire courte ? Que se passe-t-il si la matière change ?

Le cas L0 est entièrement synthétique. Le petit optimiseur linéaire original reprend quelques principes de NeDO. Il n’emploie ni ses poids, ni son architecture complète, ni son corpus. Il n’y a ni humain, ni texture, ni contact, ni surface 3D. Ces résultats ne quantifient pas un gain d’apparence sur Jade. L’expérience L1 indépendante porte sur le [MOC3 réel](02-jade.md).

## Reproduire

Depuis la racine du Lab, avec Python et NumPy déjà disponibles, en PowerShell ou dans un terminal acceptant ces chemins relatifs.

```sh
python docs/recherche/nedo/experience.py
```

La commande imprime un JSON. Comparer à [experience.json](experience.json) avec une tolérance de 0,001 point de pourcentage sur les mesures. Les coefficients publiés sont arrondis pour lecture. Le calcul utilise leurs valeurs complètes. Aucune graine aléatoire, écriture sur le modèle, connexion ou dépendance CUDA.

La sonde L1 est facultative et exige le modèle v57 du [dépôt Jade](https://github.com/goldaj/jade-vtuber/tree/385dfeb7f486a654b42c6b4732ab97a162614002), sa hiérarchie de fichiers, une bibliothèque Cubism Core locale autorisée et Pillow pour importer le lecteur du Lab. Exemple PowerShell en renseignant les deux variables d’environnement.

```powershell
$repertoire = Join-Path $env:JADE_REPO 'jade-modeling/assets/live2d/r21_professional_art/livraison/Jade_r21_v45_1/Jade_r21_v45'
$manifeste = Join-Path $repertoire 'Jade_r21_mobile.model3.json'
python docs/recherche/nedo/sonde.py --manifest $manifeste --core $env:CUBISM_CORE --span 0.0112 --pixels 1240
```

Comparer à [sonde.json](sonde.json). Le script vérifie l’empreinte du MOC3. `--span` est une donnée d’entrée historique issue d’un extrait distinct, `--pixels` une hypothèse d’affichage. Pour la course statique complète, prendre `--span 2`. La sonde ne régénère pas l’extrait Web. Pour les deux essais, conserver les assertions Python actives.

Environnement du relevé du 21 décembre 2026 · Windows x64, Python 3.11.1, NumPy 2.4.6, Pillow 12.3.0, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. Cubism Core répond `0x05000000` à `csmGetVersion`. Empreinte SHA-256 de la bibliothèque utilisée pour L1, `c265e8c1442afb2a73613844c3c3667ac5f8e0795ccf85e81276ad30452ec502`. Le JSON L1 contient celle du modèle. Aucun binaire n’est distribué.

## L0 · définition du problème

Trois bandes figurent deux pans et un lien central. Chacune comporte dix déplacements horizontaux relatifs à une racine fixée, soit 30 inconnues. $D$ prend la différence au voisin précédent avec une racine nulle. $B$ prend la différence entre les lignes adjacentes de $D$. La raideur positive de chaque bande vaut $K_j=k_j D^T D+b_j B^T B$. Les blocs sont indépendants et la commande est corrélée. La géométrie d’attache et les coefficients sont hypothétiques, sans calibration textile.

| Grandeur par bande | Gauche | Droite | Centre |
|---|---:|---:|---:|
| Masse par degré de liberté | 1 | 1 | 0,3 |
| Amortissement divisé par la masse | 6 | 6 | 3 |
| Coefficient $k$ | 4 200 | 4 200 | 3 400 |
| Coefficient $b$ | 2 200 | 2 200 | 180 |
| Accélération de l’attache | $c+d$ | $c-d$ | $c$ |

Pour $\omega=2\pi f$, la translation $c=\sin(\omega t)+0,35\sin(1,7\omega t)$ se combine à une inclinaison $d=0,45\sin(0,7\omega t)$. Chaque bande reçoit l’accélération relative opposée. Euler implicite à $h=1/60$ s, avec $C$ l’amortissement diagonal, $\lambda$ le facteur de raideur et $a$ l’accélération des attaches, donne

$$
A=M+hC+h^2\lambda K,\quad
b=M(2x_n-x_{n-1})+hCx_n-h^2Ma_n,\quad
Ax_{n+1}=b.
$$

La matrice est symétrique définie positive, vérifiée par Cholesky. La référence résout ce système directement en double précision à chaque pas avec l’opérateur constant préparé en amont. Elle représente la solution du système **discrétisé**, avec l’amortissement numérique de l’intégrateur. Cette résolution directe est une option pratique pour un système aussi petit.

| Lot | Fréquences de base en Hz | $\lambda$ | Conditionnement de $A$ |
|---|---|---:|---:|
| Ajustement | 0,8 / 1,3 / 1,7 | 1 | 44,567 |
| Test de mouvement | 1,1 / 1,9 / 2,4 | 1 | 44,567 |
| Test de matière | 1,1 / 1,9 / 2,4 | 4 | 141,735 |
| Recalibrage exploratoire | 0,8 / 1,3 / 1,7 | 4 | 141,735 |

Chaque fréquence repart du repos et dure huit secondes, soit 480 pas. Chaque lot comprend trois trajectoires entières, 1 440 états. Les deux tests utilisent les mêmes accélérations, ce qui isole la variation de raideur. Les fréquences de base de test sont distinctes, les formes d’onde appartiennent à la même famille. Les états successifs sont corrélés. On rapporte des erreurs déterministes agrégées, sans les traiter comme 1 440 observations statistiques indépendantes.

## Q1 · liberté de mouvement et compression

On extrait par décomposition en valeurs singulières des positions de référence pondérées par $\sqrt M$ une base fixe $U$ orthonormale pour $M$, sans soustraire la moyenne, avec le repos pour origine. Seules les trajectoires d’ajustement à $\lambda=1$ servent à construire la base.

- **Projection idéale** sur les $k$ premières directions, $U_k U_k^T M x$. Elle requiert l’état de référence du test à chaque image. Elle mesure la limite de cette base.
- **Évolution autonome** avec $U_k^T A U_k q=U_k^T b$ et $x=U_k q$. Elle réutilise ses propres états et reçoit les mêmes accélérations. Elle ne suit pas les positions idéales image par image.

La mesure est $100\sqrt{\sum_t\|\hat x_t-x_t\|_M^2/\sum_t\|x_t\|_M^2}$. Les tableaux JSON de mouvement donnent ensuite le 95e centile des erreurs absolues aux trois extrémités, normalisé par la plus grande excursion absolue de référence aux extrémités, en pourcentage.

| Modes | Projection, test | Évolution, test | Projection, raide ×4 | Évolution, raide ×4 |
|---:|---:|---:|---:|---:|
| 1 | 51,934 % | 52,012 % | 34,185 % | 34,222 % |
| 2 | 21,604 % | 21,794 % | 6,432 % | 6,625 % |
| 3 | 3,265 % | 4,330 % | 0,743 % | 0,857 % |
| 6 | 0,022 % | 0,026 % | 0,004 % | 0,005 % |
| 30 | ≈ 0 | ≈ 0 | ≈ 0 | ≈ 0 |

Avec deux modes, l’erreur quadratique globale diminue tandis que l’erreur d’extrémité au 95e centile reste à 31,82 % contre 32,09 % à un mode en évolution. À trois modes elle descend à 5,34 %. Un score moyen peut donc masquer l’extrémité qui attire le regard. Le cas raide est ici plus facile à compresser malgré un système moins bien conditionné.

Un mode SVD mélange librement les trois bandes. Un axe d’artiste lié à un seul ArtMesh obéit à une autre contrainte. Les chiffres ne prescrivent donc ni trois paramètres sur Jade ni une erreur de 52 % pour la v57. Ils justifient un essai à deux sorties et, seulement si les pans en ont besoin, une troisième direction.

## Q2 · apprendre une correction locale

Sur chaque pas des trajectoires complètes, partir de $x_n$ et former $r_0=b-Ax_n$. Le problème de correction est $Ae=r_0$. Initialiser $e=0$ et poser à chaque itération $r=r_0-Ae$, $z=\mathrm{diag}(A)^{-1}r$. La matrice $F$ réunit quatre colonnes par sommet, sa valeur $z$, la moyenne des $z$ voisins libres de la même bande, le $z$ précédent et la correction précédente. La mémoire repart de zéro à chaque pas temporel.

Six groupes de quatre coefficients sont appris, un par itération et partagés entre les sommets. La proposition est $\delta=Fw$. Pour chaque itération, minimiser la variation d’énergie sur les systèmes d’ajustement donne

$$
\left(\sum F^TAF+\epsilon I\right)w=\sum F^Tr,\qquad
\epsilon=10^{-8}\operatorname{tr}\left(\sum F^TAF\right).
$$

Si $\delta^T A\delta>2\delta^Tr$, remplacer la proposition par le pas qui minimise cette énergie le long de $z$. Aucun repli n’a été nécessaire sur les trajectoires de test. L’objectif local n’utilise pas d’étiquette de correction. La génération des états d’ajustement requiert ici le solveur de référence et la matrice $A$ est connue. Le réseau original ne repose pas sur cette hypothèse. Notre filtre linéaire à 24 coefficients n’a ni encodeur non linéaire, ni tête d’échelle, ni contact, ni mémoire entre pas.

Témoins numériques, avec un budget commun de six itérations par pas, de coût différent selon la méthode.

- Jacobi amorti avec poids 0,5.
- Gradient conjugué préconditionné par la diagonale, noté PCG.
- Filtre appris avec et sans voisinage, puis sans historique. Chaque ablation est réajustée. Une dernière variante est recalibrée sur la raideur quadruplée après observation du premier résultat. Cette exploration est donc à confirmer sur de nouvelles séquences.

### Sur les mêmes systèmes figés

Mesure $100\sqrt{\sum\|e-e^*\|_A^2/\sum\|e^*\|_A^2}$ avec $e^*=A^{-1}r_0$. Le [JSON](experience.json) conserve aussi $100\|r\|_F/\|r_0\|_F$ et le nombre de replis cumulés à chaque relevé. Les deux métriques peuvent classer les méthodes différemment.

| Méthode | Test, 1 it. | Test, 3 it. | Test, 6 it. | Raide ×4, 6 it. |
|---|---:|---:|---:|---:|
| Jacobi | 90,21 % | 74,59 % | 56,69 % | 83,64 % |
| PCG | 58,16 % | 15,80 % | 2,97 % | 11,30 % |
| Filtre appris | 30,97 % | 2,17 % | 0,088 % | 23,18 % |
| Sans voisins | 58,35 % | 16,01 % | 3,153 % | 48,07 % |
| Sans mémoire | 30,97 % | 5,41 % | 0,624 % | 28,05 % |
| Recalibré sur ×4 | — | — | — | 0,539 % |

### En réinjectant les états calculés

La simulation autonome repart du repos et réutilise les états approchés pendant les 480 pas de chaque mouvement. La métrique redevient celle de Q1. Les pourcentages ne sont donc pas ceux du tableau précédent.

| Méthode à six itérations | Erreur de mouvement, test | Erreur de mouvement, raide ×4 | Extrémités p95, raide ×4 |
|---|---:|---:|---:|
| Jacobi | 91,801 % | 96,954 % | 69,926 % |
| PCG | 5,955 % | 2,840 % | 2,954 % |
| Filtre appris | 0,283 % | 54,985 % | 42,694 % |
| Filtre recalibré sur ×4 | sans objet | 0,732 % | 0,763 % |

**Conclusion expérimentale.** Une correction apprise peut être très précise sur un système calibré. Une baisse d’énergie à chaque itération n’empêche pas une erreur temporelle importante sur une autre raideur. L’ordre des méthodes s’inverse. Pour ce système, six modes déterministes ont même une erreur de mouvement plus faible que le filtre recalibré dans les deux conditions correspondantes. Les coûts sont différents et le solveur direct reste disponible. On ne déduit aucun gain de vitesse de ces comparaisons à nombre d’itérations fixé.

Le facteur quatre constitue un test de sensibilité arbitraire. Il ne représente ni la différence réelle entre velours et laine, ni un échec démontré du véritable NeDO. Aucun résultat ici ne porte sur un pli 3D, une superposition, le rendu sur téléphone ou la préférence d’un observateur.
