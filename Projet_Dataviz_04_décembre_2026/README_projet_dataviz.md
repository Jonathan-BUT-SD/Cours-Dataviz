# Émissions de CO₂ : même graphique, deux versions

Données : Our World in Data, jeu owid-co2-data (licence CC BY), année 2024 (le fichier contient aussi 2025, que je n'ai pas utilisée car elle peut être provisoire).

Lancer : `pip install pandas matplotlib numpy`, puis `python analyse_co2.py` depuis le dossier `co2` (le CSV doit être dans `data/`). Les quatre graphiques sont créés dans `figures/`.

## Ce que contient le dossier

Il y a deux paires. Dans chaque paire, les deux graphiques montrent exactement les mêmes données, avec le même type de graphique. Seule la mise en forme change.

| Paire | Version « sans règles » | Version « règles appliquées » |
|---|---|---|
| Totaux 2024 | `1a_total_sans_regles.png` | `1b_total_regles.png` |
| Par habitant 2024 | `2a_habitant_sans_regles.png` | `2b_habitant_regles.png` |

## Paire 1 : émissions totales

Version sans règles : un graphique standard, sans message dans le titre, avec les pays classés par ordre alphabétique, une palette par défaut, des valeurs à deux décimales et aucune unité sur l'axe.

Version règles appliquées : les barres sont triées de la plus grande à la plus petite, chaque pays a sa couleur, le titre dit le résultat, l'axe porte son unité et les valeurs sont écrites au bout des barres.

Le résultat à lire : la Chine émet 12 401 Mt, soit plus que les États-Unis (4 912), l'Inde (3 176) et la Russie (1 788) réunis (9 876 Mt). Les huit premiers pays représentent 66 % des émissions mondiales.

## Paire 2 : émissions par habitant

Version sans règles : mêmes données, classées dans le désordre alphabétique, sans moyenne mondiale de référence et sans unité.

Version règles appliquées : les barres sont triées, l'axe part de zéro, la ligne pointillée donne la moyenne mondiale (4,7 t), et le titre explique le classement.

Le résultat à lire : le Qatar émet 33,2 t par habitant, Bahreïn 24,5 t, Brunéi 23,7 t. La moyenne mondiale est de 4,7 t.

## Le classement change selon l'indicateur

- La Chine est 1re en émissions totales, mais 29e par habitant sur 218 pays (8,7 t).
- Les États-Unis sont 2e en totaux, mais leur valeur par habitant est de 14,2 t. Ils ne sont pas dans le top 8 par habitant.
- Le Qatar est 1er par habitant, mais n'est pas dans le top 8 des totaux (101 Mt).

Il n'y a donc pas de « bon » classement : tout dépend de la question posée.

## Règles GoldenViz (numéros de la liste du cours)

Appliquées dans les versions « règles » (1b et 2b) :
- 1 : le titre dit le message.
- 2 et 3 : axes nommés, unités dans l'intitulé.
- 5 : contexte avec la moyenne mondiale (paire 2).
- 7 : graduations lisibles, pas de grille lourde.
- 9 : étiquetage direct, nom et valeur sur chaque barre.
- 11 : huit catégories au maximum. Au-delà, le graphique devient illisible.
- 12 : barres triées.
- 14 : précision adaptée (entiers pour les Mt, un décimal pour les tonnes par habitant).
- 16 : pas de cadres, pas de hachures, pas de décor.
- 17 : base zéro.
- 18 : des barres, car on compare des montants.
- 19 : palette sobre, huit couleurs validées par un test de daltonisme (script de validation du skill dataviz).
- 22 : format large et lisible.
- 24 : chaque pays garde la même couleur d'une figure à l'autre. Le Saoudien est en rouge dans les deux paires.
- 25 : référence zéro.

Violées dans les versions « sans règles » (1a et 2a) : 1 (titre sans message), 2 et 3 (pas d'unité sur l'axe), 5 (pas de référence), 12 (ordre alphabétique), 14 (deux décimales inutiles), 19 (palette par défaut de matplotlib).

## Limites

- Huit couleurs seulement : la palette validée n'en a que huit, donc chaque graphique montre huit pays. Je n'ai pas inventé de couleurs supplémentaires.
- Certaines couleurs ont un contraste faible sur fond blanc (orange, vert clair, jaune, rose). Le test le signale. Pour compenser, chaque barre porte son nom et sa valeur, donc on ne dépend pas de la couleur seule.
- Les couleurs sont fixes par pays dans chaque figure « règles », mais pas entre les figures : le bleu est la Chine dans la paire 1 et le Qatar dans la paire 2. Seule l'Arabie saoudite apparaît dans les deux paires, en rouge.
- Les émissions sont celles produites sur chaque territoire. Le jeu contient aussi des émissions liées à la consommation, que je n'ai pas analysées.
- Je n'ai pas représenté l'incertitude des estimations, que la règle 6 demande quand elle est importante.
