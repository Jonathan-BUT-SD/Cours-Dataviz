"""Préparation et calculs sur les indicateurs de valeur ajoutée des lycées (IVAL).

Source : Ministère de l'Éducation nationale, indicateurs de valeur ajoutée des lycées
d'enseignement général et technologique (data.gouv.fr, jeu de données « indicateurs-de-valeur-ajoutee-des-lycees-denseignement-general-et-technologique-2 »).

Ce module ne dépend pas de Streamlit : il peut être testé et réutilisé seul.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

CHEMIN_DONNEES = Path(__file__).resolve().parent / "data" / "ival_lycees_2012_2025.csv"

# Seuil réglementaire : taux attendus et valeurs ajoutées non calculés sous 40 candidats en série GT.
SEUIL_EFFECTIF_VA = 40
# Années marquées par le contrôle continu : taux de réussite nettement plus élevés, rupture de série.
ANNEES_RUPTURE = (2020, 2021)
# Bornes de la problématique : seuils de taux bruts utilisés dans la question de départ.
SEUIL_HAUT = 95
SEUIL_BAS = 85

COLONNES = {
    "Année": "annee",
    "UAI": "uai",
    "Etablissement": "etablissement",
    "Secteur": "secteur",
    "Commune": "commune",
    "Département": "departement",
    "Académie": "academie",
    "Region": "region",
    "Présents - Toutes séries": "presents",
    "Effectif de seconde": "effectif_seconde",
    "Taux de réussite - Toutes séries": "taux_reussite",
    "Valeur ajoutée du taux de réussite - Toutes séries": "va_reussite",
    "Taux d'accès 2nde-bac": "taux_acces",
    "Valeur ajoutée du taux d'acces 2nde-bac": "va_acces",
    "Taux de mentions - Toutes séries": "taux_mentions",
    "Valeur ajoutée du taux de mentions - Toutes séries": "va_mentions",
}

# Libellé affiché -> (taux brut, valeur ajoutée, poids pour les moyennes pondérées).
INDICATEURS = {
    "Taux de réussite au bac": ("taux_reussite", "va_reussite", "presents"),
    "Taux d'accès seconde → bac": ("taux_acces", "va_acces", "effectif_seconde"),
    "Taux de mentions": ("taux_mentions", "va_mentions", "presents"),
}

NIVEAUX = {"Région": "region", "Académie": "academie", "Département": "departement"}

# Orthographes corrigées dans le fichier source.
CORRECTIONS_REGION = {"NORMAIE": "NORMANDIE", "GRA EST": "GRAND EST"}


def charger_donnees(chemin: Path = CHEMIN_DONNEES) -> pd.DataFrame:
    """Lit le CSV source et renvoie une table aux noms de colonnes courts."""
    df = pd.read_csv(
        chemin,
        sep=";",
        dtype={"UAI": str},
        usecols=list(COLONNES),
        low_memory=False,
    ).rename(columns=COLONNES)
    df["region"] = df["region"].replace(CORRECTIONS_REGION)
    df["annee"] = df["annee"].astype(int)
    df["va_eligible"] = df["va_reussite"].notna()
    df["rupture"] = df["annee"].isin(ANNEES_RUPTURE)
    return df


def filtrer(
    df: pd.DataFrame,
    annee: int | None = None,
    secteurs: list[str] | None = None,
    effectif_min: int = SEUIL_EFFECTIF_VA,
) -> pd.DataFrame:
    """Filtre par année, par secteur et par effectif minimum de présents."""
    d = df
    if annee is not None:
        d = d[d["annee"] == annee]
    if secteurs:
        d = d[d["secteur"].isin(secteurs)]
    return d[d["presents"] >= effectif_min]


def _moyenne_ponderee(df: pd.DataFrame, valeur: str, poids: str, par: str) -> pd.Series:
    """Moyenne de `valeur` pondérée par `poids`, groupée par `par`.

    Seules les lignes où la valeur ET le poids sont renseignés entrent dans le calcul.
    """
    ok = df[valeur].notna() & df[poids].notna()
    w = df[poids].where(ok, 0.0)
    num = df[valeur].where(ok, 0.0) * w
    somme = pd.DataFrame({"k": df[par], "num": num, "den": w}).groupby("k").sum()
    return (somme["num"] / somme["den"]).where(somme["den"] > 0).rename_axis(par)


def synthese_territoires(
    df: pd.DataFrame, niveau: str, indicateur: str
) -> pd.DataFrame:
    """Un ligne par territoire : taux brut, valeur ajoutée moyenne et rangs.

    Les moyennes sont pondérées (par le nombre de présents, ou par l'effectif de seconde
    pour le taux d'accès). C'est une approximation : la méthode officielle d'agrégation
    des valeurs ajoutées n'est pas documentée dans le fichier.
    """
    brut, va, poids = INDICATEURS[indicateur]
    out = pd.DataFrame(
        {
            "nb_etablissements": df.groupby(niveau).size(),
            "presents": df.groupby(niveau)["presents"].sum(),
            "taux_brut": _moyenne_ponderee(df, brut, poids, niveau),
            "va": _moyenne_ponderee(df, va, poids, niveau),
            "nb_va": df.groupby(niveau)[va].count(),
        }
    )
    out = out[out["taux_brut"].notna()].reset_index().rename(columns={niveau: "territoire"})
    out["rang_brut"] = out["taux_brut"].rank(ascending=False, method="min").astype(int)
    out["rang_va"] = out["va"].rank(ascending=False, method="min")
    return out


def evolution_territoire(
    df: pd.DataFrame, niveau: str, nom: str, indicateur: str
) -> pd.DataFrame:
    """Taux brut et valeur ajoutée moyens par année pour un territoire."""
    brut, va, poids = INDICATEURS[indicateur]
    d = df[df[niveau] == nom]
    out = pd.DataFrame(
        {
            "taux_brut": _moyenne_ponderee(d, brut, poids, "annee"),
            "va": _moyenne_ponderee(d, va, poids, "annee"),
        }
    )
    return out.rename_axis("annee").reset_index()


def stats_cle(d: pd.DataFrame) -> dict:
    """Chiffres de la problématique : un taux brut élevé garantit-il une VA positive ?"""
    d = d[d["va_eligible"]]
    hauts = d[d["taux_reussite"] >= SEUIL_HAUT]
    bas = d[d["taux_reussite"] <= SEUIL_BAS]
    return {
        "n": len(d),
        "n_hauts": len(hauts),
        "part_hauts_va_negative": float((hauts["va_reussite"] < 0).mean()) if len(hauts) else float("nan"),
        "n_bas": len(bas),
        "part_bas_va_positive": float((bas["va_reussite"] > 0).mean()) if len(bas) else float("nan"),
        "correlation": float(d[["taux_reussite", "va_reussite"]].corr().iloc[0, 1]) if len(d) > 2 else float("nan"),
        "nb_100": int((d["taux_reussite"] >= 100).sum()),
    }


def paire_exemple(d: pd.DataFrame, effectif_min: int = 100) -> tuple[pd.Series, pd.Series] | None:
    """Deux lycées qui illustrent le désaccord entre taux brut et VA.

    - A : le lycée à 95 % ou plus dont la VA est la plus basse ;
    - B : le lycée à 90 % ou moins dont la VA est la plus haute.
    Un effectif minimal de 100 présents évite les cas extrêmes portés par très peu d'élèves.
    """
    d = d[d["va_eligible"] & (d["presents"] >= effectif_min)]
    hauts = d[d["taux_reussite"] >= SEUIL_HAUT]
    bas = d[d["taux_reussite"] <= 90]
    if hauts.empty or bas.empty:
        return None
    return hauts.loc[hauts["va_reussite"].idxmin()], bas.loc[bas["va_reussite"].idxmax()]


def classements_croises(d: pd.DataFrame, n: int = 10) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Top n par taux brut et top n par VA, et nombre d'établissements présents dans les deux.

    À égalité de taux, les effectifs les plus grands passent devant.
    """
    d = d[d["va_eligible"]]
    top_brut = d.sort_values(["taux_reussite", "presents"], ascending=False).head(n)
    top_va = d.sort_values("va_reussite", ascending=False).head(n)
    communs = len(set(top_brut["uai"]) & set(top_va["uai"]))
    return top_brut, top_va, communs
