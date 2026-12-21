# Les Premiers Gestes

Mon projet de NSI de première pour 2026-2027.

L'idée du site c'est d'apprendre les premiers secours avec des cours, des quiz et plus tard des TP.

## Ce qui marche pour l'instant

- On peut choisir un cours.
- Le cours avance slide par slide.
- Il y a des quiz avec une réponse à écrire et un mémo à la fin.
- Après avoir validé le quiz on garde sa réponse pour pouvoir la modifier.
- Le KNN aide à corriger les réponses.

## Les fichiers

- `Flask.py` sert à lancer le site et à afficher les pages.
- `knn.py` contient les fonctions pour corriger les réponses.
- `cours.json` contient les cours.
- `exemples_reponses_knn.json` contient les réponses modèles et les exemples du KNN.
- `templates/` contient les pages HTML.
- `static/static.css` sert à faire le style du site.
- `scenarios_1000.json` contient les scénarios que je pourrai utiliser pour les TP.

## Pour lancer le site

Dans le terminal, dans le dossier du projet, je tape `python3 Flask.py`.

Ensuite j'ouvre `http://127.0.0.1:5000` dans le navigateur. Si Flask n'est pas installé je peux le faire avec `python3 -m pip install flask`.

## Pour la suite

Je veux faire les TP et garder les résultats pour pouvoir conseiller les cours à revoir. Le site ne remplace pas une vraie formation aux premiers secours.

## Journal de bord de Paul

### 14 décembre 2026

- J'ai ajouté le livret PSC1 et la banque de scénarios.
- J'ai réfléchi à comment ranger les données des cours, des joueurs et des TP.
- Je me demandais comment relier les scénarios aux cours.

### 19 décembre 2026

- J'ai commencé le site avec Flask, le HTML et le CSS.
- J'ai mis les cours dans un JSON.
- Je voulais faire le plus de choses possible en Python et garder le HTML pour l'affichage.

### 20 décembre 2026

- J'ai ajouté des étapes, des quiz et des mémos dans les cours.
- J'ai fait afficher les cours et la page 404.
- J'ai travaillé sur les vecteurs, les distances, le tri et le vote du KNN.
- J'ai utilisé l'IA pour les exemples de réponses et les listes de mots, comme les négations et les petits mots.
- Je me demandais comment faire quand deux réponses veulent dire la même chose mais utilisent des mots différents.

### 21 décembre 2026

- J'ai mis les cours en slides et amélioré le CSS avec les cartes, les étiquettes et la barre de progression.
- J'ai ajouté le fait de garder la réponse après avoir cliqué sur valider.
- J'ai travaillé sur les conditions du KNN parce qu'il mettait trop souvent `a_verifier`.
- J'ai renommé le fichier de lancement en `Flask.py` et enlevé un ancien fichier de tests.
- Avec l'aide de l'IA j'ai aussi simplifié quelques fonctions du KNN avec des boucles.

#### Les tests et mes doutes

J'ai comparé les résultats avant et après sur 1 437 exemples du JSON.

| Résultat | Avant | Après |
| --- | --- | --- |
| Bien classés | 1 300 | 1 335 |
| À vérifier | 89 | 67 |

Le problème c'est que le KNN utilise déjà ces exemples. Il reste 6 réponses incorrectes et 2 partielles qui sont classées correctes. Je dois encore voir comment éviter ça.

Le formulaire a été testé avec Flask. La réponse reste affichée après validation. Pour la simplification du KNN, 1 554 réponses ont été comparées avec l'ancien code et les résultats étaient les mêmes.

Pour la suite je voudrais tester avec des réponses qui ne sont pas dans le JSON.

## Où j'ai trouvé de l'aide

- [Reddit r/Python](https://www.reddit.com/r/Python/) pour les idées et les conseils en Python.
- [MDN](https://developer.mozilla.org/fr/) pour le HTML et le CSS. J'ai regardé surtout [border-radius](https://developer.mozilla.org/fr/docs/Web/CSS/Reference/Properties/border-radius), [box-shadow](https://developer.mozilla.org/fr/docs/Web/CSS/Reference/Properties/box-shadow) et [progress](https://developer.mozilla.org/fr/docs/Web/HTML/Reference/Elements/progress).
- [Scikit-learn](https://scikit-learn.org/stable/modules/neighbors.html) pour comprendre le principe des plus proches voisins et du vote.
- [NTNU](https://franckc.folk.ntnu.no/idata2302/2024/sequences/sorting.html) pour le tri à bulles.
- [NVIDIA](https://developer.nvidia.com/blog/similarity-in-graphs-jaccard-versus-the-overlap-coefficient-2/) pour comprendre la comparaison avec les éléments communs dans deux listes.
- [Balisage](https://www.balisage.net/Proceedings/vol25/html/Huitfeldt01/BalisageVol25-Huitfeldt01.html) pour les groupes de mots et de lettres.
- [Python](https://docs.python.org/fr/3/library/unicodedata.html) pour enlever les accents avec `unicodedata`.

L'IA m'a aidé à générer du contenu des JSON et à chercher des explications pour le KNN.