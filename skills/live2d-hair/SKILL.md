---
name: live2d-hair
description: Concevoir, assouplir et contrôler une coiffure Live2D animée sur le Web et Android. À utiliser pour des cheveux en bloc, des mèches libres, un raccord ouvert, un accessoire qui glisse ou un œil masqué en trois-quarts.
---

# Coiffures articulées

Résoudre le vrai chemin de ce fichier puis remonter trois dossiers vers VTube Physics Lab. Lire le [mode opératoire](../../tools/wardrobe/hair/README.md) et les consignes du personnage. Le Lab contient les algorithmes et le démonstrateur. Le dessin, le profil, les corrections d’angle et les essais sur le personnage restent chez le consommateur.

1. Relever le modèle courant, ses profils, sa révision et les sélecteurs de coupe et d’accessoires. Pour Jade, rappeler la règle du tutoriel et en étudier un ciblé avant chaque nouvelle modification. Commencer par celui du propriétaire s’il en fournit un. Préserver la session Cubism et les sources uniques.
2. Essayer `python tools/wardrobe/hair_lab.py demo --out "$OUT" --trace`. Reprendre le profil existant s’il y en a un. Vérifier les attaches sur les sommets réellement posés, le préfixe du modèle, l’échelle et le sens des UV. Séparer correction de pose, volume guidé et brins libres. Un rectangle peut recevoir une grille. Garder les triangles d’un panneau irrégulier. Prévoir des recouvrements sous les oreilles.
3. D’abord obtenir un raccord propre avec le visage à gauche, de face et à droite, bouche ouverte et yeux ouverts ou fermés. Ancrer les racines à leur propre panneau. Placer les corrections d’angle sur les cheveux et l’accessoire. Préserver la tête approuvée. Pour un brin distinct, tracer sa silhouette et échantillonner une zone continue de la peinture autorisée. Contrôler la transparence et les deux profils.
4. Lancer `review` hors Git. Dans `Hair.html`, comparer les zones au ralenti, varier fréquence, amortissement et course par famille. Tester l’arrêt depuis une rotation et la secousse volontaire. Exporter le profil. Ne reprendre que les réglages retenus. Utiliser `build` puis `verify` et, avec un JDK et org.json locaux, `--parity`.
5. Intégrer les deux lecteurs à la même révision. Associer l’empreinte au MOC effectivement chargé. Prélever la pose à chaque image après les autres vues. Garder une seule mise à jour par horloge, un retour simple au dessin original et une reprise sans vitesse résiduelle. Contrôler glissement, triangles inversés, allongement, regard, nuque, vêtements, changement de coupe et retour au calme. Comparer les mêmes images avant/après, tête entière. Une comparaison numérique du lecteur ne valide pas l’esthétique.
6. Rendre compte séparément du simulateur, du moteur dans l’application, de l’émulateur et du téléphone. Conserver les preuves privées hors Git. Fermer uniquement les processus lancés pour les essais. Lier le guide au dernier profil et documenter les défauts restants.
