# Émissions de CO₂ en 2024 : même graphique, deux versions

Données : Our World in Data, jeu owid-co2-data (licence CC BY), année 2024. Lancer `python analyse_co2.py` depuis ce dossier pour regénérer les figures.

## Paire 1 : émissions totales

Sans règles :

![Totaux, sans règles](figures/1a_total_sans_regles.png)

Règles appliquées :

![Totaux, règles appliquées](figures/1b_total_regles.png)

La Chine émet plus que les États-Unis, l'Inde et la Russie réunis.

## Paire 2 : émissions par habitant

Sans règles :

![Par habitant, sans règles](figures/2a_habitant_sans_regles.png)

Règles appliquées :

![Par habitant, règles appliquées](figures/2b_habitant_regles.png)

Le Qatar est en tête avec 33,2 t par habitant, contre 4,7 t en moyenne mondiale.

## Le classement change selon l'indicateur

La Chine est 1re en totaux, mais 29e par habitant. Le Qatar est 1er par habitant, mais n'est pas dans le top 8 des totaux.

## Règles appliquées (1b et 2b)

Titre qui dit le message (1), axes et unités (2, 3), référence moyenne (5), barres triées (12), base zéro (17), étiquettes directes (9), huit catégories maximum (11), palette validée (19), couleur fixe par pays (24).

## Limites

- Huit pays par graphique, car la palette validée n'a que huit couleurs.
- Les couleurs ne sont pas les mêmes d'une paire à l'autre (seule l'Arabie saoudite est présente dans les deux, en rouge).
- Certaines couleurs ont un contraste faible sur fond blanc ; chaque barre porte donc son nom et sa valeur.
