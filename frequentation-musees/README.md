# Fréquentation des musées de France

Application : lien à ajouter après déploiement

Données : ministère de la Culture, data.gouv.fr (2014 à 2024).

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

Le CSV doit être dans le dossier `data/`.

## Résultats

- Sur les 547 musées présents toutes les années, les entrées passent de 53,1 à 59,3 millions entre 2014 et 2024 (+11,7 %).
- Le Covid fait chuter la fréquentation de 65 % en 2020, puis elle remonte.
- Les 10 premiers musées font environ 45 % des entrées. Le Louvre et Versailles en font 24 % en 2024.
- La médiane par région varie beaucoup : 35 889 entrées en Île-de-France, 8 419 en Bourgogne-Franche-Comté (2024).

## Règles appliquées

Les barres partent de zéro, les courbes servent pour le temps, deux couleurs pour les variations, pas de double axe, et une ligne de zéro sur les variations. Les régions avec moins de 5 musées sont grisées.
