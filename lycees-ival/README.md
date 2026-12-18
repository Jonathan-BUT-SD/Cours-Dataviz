# Les taux de réussite au bac reflètent-ils la performance des lycées ?

Application Streamlit qui compare les **taux bruts** de réussite au baccalauréat et les **valeurs ajoutées** (VA) des lycées d'enseignement général et technologique, de 2012 à 2025.

**Application déployée :** `À COMPLÉTER après déploiement sur Streamlit Community Cloud`

## Problématique

Un lycée affichant 95 % de réussite est-il nécessairement plus performant qu'un lycée affichant 85 % ?

La réponse est **non**. Le taux brut ne tient pas compte du public accueilli. La valeur ajoutée compare le résultat observé au résultat attendu, compte tenu des caractéristiques des élèves : âge, sexe, niveau à l'entrée, profil social, note au brevet, part d'élèves en retard.

## Données

- **Source :** ministère de l'Éducation nationale, indicateurs de valeur ajoutée des lycées d'enseignement général et technologique, sur [data.gouv.fr](https://www.data.gouv.fr/datasets/indicateurs-de-valeur-ajoutee-des-lycees-denseignement-general-et-technologique-2).
- **Fichier :** `data/ival_lycees_2012_2025.csv`, copie du fichier fourni (32 485 lignes, 2012 à 2025, séparateur `;`).
- **Indicateurs utilisés :** taux de réussite et valeur ajoutée (réussite) ; taux d'accès seconde→bac et sa VA ; taux de mentions et sa VA (publiés à partir de 2017).

## Ce que montre l'analyse

Les chiffres ci-dessous portent sur l'année 2025, avec les établissements d'au moins 40 présents (seuil de calcul des VA). Ils se recalculent dans l'application pour n'importe quelle année et n'importe quel secteur.

**1. Un taux élevé ne garantit pas une VA positive.** Parmi les 1 616 lycées à 95 % ou plus, **23 %** ont une VA négative : ils font réussir leurs élèves moins que ne le laisse prévoir leur public. À l'inverse, parmi les 60 lycées à 85 % ou moins, seuls **7 %** ont une VA positive.

**2. Les deux indicateurs vont dans le même sens, sans se confondre.** La corrélation entre taux brut et VA est de **0,60** : un taux élevé va souvent de pair avec une VA positive, mais le lien est loin d'être parfait. Le nuage de points de l'onglet 1 montre qu'un même taux brut couvre plusieurs points de VA d'écart.

**3. Le sommet du classement brut est une question d'ex æquo.** En 2025, **433 lycées** affichent 100 % de réussite. Le top 10 par taux brut est donc composé d'établissements à égalité, et aucun de ses lycées ne figure dans le top 10 par VA. Dans l'application, les égalités sont départagées par l'effectif, ce qui reste un choix arbitraire.

**4. Un exemple concret.** Le *Lycée international Victor Hugo* (Colomiers, public, 419 présents) a un taux brut de 95 % et une VA de −3 points. Le *Lycée Lumina Sophie* (Saint-Laurent-du-Maroni, public, 132 présents) a un taux brut de 86 % et une VA de +10 points. Le premier réussit mieux au brut ; le second fait réussir ses élèves davantage que prévu.

**5. Le secteur : un écart brut qui se réduit fortement.** En 2025, **55 %** des lycées privés sous contrat sont à 100 %, contre **4 %** des lycées publics. Les taux médians sont de 100 % et 96 %, mais les VA médianes sont de +1 et 0 point. La moyenne des VA est de +0,7 point pour le privé sous contrat et de −0,6 point pour le public. Le classement brut exagère donc l'écart entre secteurs.

**6. Au niveau régional, le classement change.** La Bretagne est première au taux brut (97,9 %) mais huitième pour la VA (+0,2 point). La Guadeloupe est quatorzième au taux brut (94,5 %) mais première pour la VA (+4,3 points), sur 18 établissements seulement. Hors Corse et outre-mer, les VA régionales vont de −1,4 à +0,3 point : les écarts sont faibles et doivent être lus avec prudence.

**7. L'année 2020 montre la fragilité du taux brut.** Le taux brut national passe de 91,1 % en 2019 à 97,2 % en 2020, année du contrôle continu. La VA moyenne reste proche de −0,5 point. La documentation consultée ne détaille pas comment les attendus sont recalculés, donc on ne peut pas conclure sur la cause de ce décalage.

## Ce que fait l'application

| Onglet | Question | Contenu |
|---|---|---|
| 1 · La question | Le taux brut dit-il la performance ? | Réponse chiffrée, nuage taux brut / VA, deux lycées comparés |
| 2 · Comparer | Le classement change-t-il selon l'indicateur ? | Régions, académies ou départements : taux brut et VA côte à côte, avec les rangs |
| 3 · Classements | Qui est en tête, et pourquoi ? | Top N par taux brut et par VA, lycées communs aux deux listes |
| 4 · Évolution | Comment évolue un territoire ? | Taux brut et VA de 2012 à 2025, rupture 2020-2021 signalée |
| 5 · Méthode | Comment lire les chiffres ? | Définitions, limites, règles GoldenViz appliquées |

Barre latérale : année, secteur, effectif minimum de présents (de 20 à 200), niveau territorial, indicateur, territoires comparés.

## Règles GoldenViz appliquées

Référence : [goldenviz.org/fr](https://goldenviz.org/fr/), synthèse des règles d'or (page `summary.html`).

| Règle | Application dans l'app |
|---|---|
| 1 · Titre clair | Chaque graphique énonce son message dans son titre |
| 2 · Étiquettes d'axes | Tous les axes sont titrés |
| 3 · Clarté des unités et de l'échelle | Unités en % pour les taux, en points pour les VA |
| 4 · Clarté de la légende | Légende de secteur explicite ; barre de couleur titrée « VA (pts) » |
| 5 · Contexte d'annotation | Seuils 85 % et 95 %, zéro de la VA annoté, bande grise pour la rupture 2020-2021 |
| 6 · Représentation de l'incertitude (partiel) | Effectif visible au survol, seuil de 40 présents pour les VA ; pas d'intervalle de confiance |
| 8 · Accessibilité des couleurs | Palette bleu/rouge et symboles distincts ; palette Okabe-Ito pour les secteurs |
| 9 · Étiquetage direct | Lycées A et B annotés directement sur le graphique |
| 12 · Trier les barres | Territoires triés par VA décroissante |
| 13 · Surimpression dans les nuages de points | Points semi-transparents avec contour fin |
| 14 · Précision décimale | Un chiffre après la virgule pour les taux et les VA des territoires |
| 17 · Échelle appropriée | Zéro conservé pour les barres ; aucun point coupé ; axe non nul seulement pour les positions, signalé |
| 18 · Type de graphique | Nuage pour une relation, points pour une comparaison, lignes pour le temps |
| 19 · Palette continue | Palette divergente pour les VA |
| 20 · Éviter les doubles axes | Évolution en deux panneaux superposés, pas d'axe secondaire |
| 24 · Cohérence des couleurs catégorielles | Un symbole et une couleur par secteur dans toute l'application |
| 25 · Référence zéro pour valeurs divergentes | Ligne à 0 sur tous les graphiques de VA |

## Méthode et limites

- **Taux bruts et VA des territoires** : moyennes pondérées par le nombre de présents (taux de réussite et de mentions) ou par l'effectif de seconde (taux d'accès). La méthode officielle d'agrégation des VA n'est pas documentée dans le fichier : les valeurs de territoire sont donc **indicatives**.
- **Seuil d'effectif** : par défaut 40 présents, le seuil réglementaire de calcul des VA en série GT. Le réglage est modifiable dans la barre latérale.
- **Années 2020 et 2021** : contrôle continu. Les taux bruts sont nettement plus élevés et ne sont pas comparables aux années d'examen terminal.
- **Unité de la VA** : la documentation consultée ne précise pas l'unité. L'application la lit comme des points de pourcentage, cohérents avec des taux exprimés en %.
- **Données provisoires** : la documentation consultée ne précise pas si les dernières années sont définitives.
- **Corrélation, pas causalité** : une VA négative ne prouve pas à elle seule un mauvais enseignement. Elle dépend du modèle d'attendu et des variables retenues.
- **Données de la documentation** : les définitions de la VA et les limites sont tirées de la page data.gouv.fr du jeu de données ; la méthode détaillée est publiée par le ministère.

## Lancer l'application en local

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Tests de la couche de données :

```bash
pip install pytest
python -m pytest tests
```

## Déploiement sur Streamlit Community Cloud

1. Pousser le dépôt sur GitHub (le fichier `data/ival_lycees_2012_2025.csv` fait environ 8 Mo, sous la limite de GitHub).
2. Se connecter sur [share.streamlit.io](https://share.streamlit.io) avec son compte GitHub.
3. Cliquer sur **Create app**, choisir le dépôt, la branche `main` et le fichier principal `app.py`.
4. Dans **Advanced settings**, choisir **Python 3.13**, la version utilisée pour les tests.
5. Cliquer sur **Deploy**, puis reporter l'URL publique en tête de ce README.

Documentation : [docs.streamlit.io/deploy/streamlit-community-cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud).

## Structure du dépôt

```
.
├── app.py                 # Interface Streamlit (5 onglets)
├── data_utils.py          # Chargement, agrégations et calculs (sans Streamlit)
├── data/
│   └── ival_lycees_2012_2025.csv
├── tests/
│   └── test_data_utils.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Sources

- Ministère de l'Éducation nationale, indicateurs de valeur ajoutée des lycées d'enseignement général et technologique, [data.gouv.fr](https://www.data.gouv.fr/datasets/indicateurs-de-valeur-ajoutee-des-lycees-denseignement-general-et-technologique-2).
- GoldenViz, [goldenviz.org/fr](https://goldenviz.org/fr/).
- Documentation Streamlit : [docs.streamlit.io/get-started](https://docs.streamlit.io/get-started).
