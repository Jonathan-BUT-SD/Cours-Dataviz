# Taux de réussite au bac et valeur ajoutée des lycées

Application : lien à ajouter après déploiement

Données : ministère de l'Éducation nationale, indicateurs de valeur ajoutée des lycées (IVAL), data.gouv.fr (2012 à 2025).

## Résultats

- En 2025, 23 % des lycées à 95 % ou plus de réussite ont une valeur ajoutée négative. Parmi ceux à 85 % ou moins, 7 % ont une valeur ajoutée positive. Un taux élevé ne garantit donc pas une performance supérieure.
- Taux brut et valeur ajoutée sont corrélés (r = 0,60) sans se confondre.
- 433 lycées affichent 100 % : le classement brut est à égalité, et aucun lycée du top 10 brut n'est dans le top 10 par valeur ajoutée.
- Le privé sous contrat est à 100 % dans 55 % des cas, contre 4 % pour le public. Les valeurs ajoutées médianes sont pourtant de +1 et 0 point.
- En 2020, le taux brut national passe de 91,1 % à 97,2 % (contrôle continu), alors que la valeur ajoutée reste autour de −0,5 point.

## Règles GoldenViz appliquées

Règles 1, 2, 3, 4, 5, 6 (partielle), 8, 9, 12, 13, 14, 17, 18, 19, 20, 24 et 25.

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run app.py
```
