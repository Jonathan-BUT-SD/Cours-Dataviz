"""Chargement et calculs sur les indicateurs de valeur ajoutée des lycées (IVAL)."""

from pathlib import Path

import pandas as pd

CHEMIN = Path(__file__).resolve().parent / "data" / "ival_lycees_2012_2025.csv"
EFFECTIF_MIN = 40  # seuil officiel de calcul des valeurs ajoutées (série GT)
NIVEAUX = {"Région": "region", "Académie": "academie", "Département": "departement"}

COLONNES = {
    "Année": "annee",
    "Etablissement": "etablissement",
    "Commune": "commune",
    "Académie": "academie",
    "Département": "departement",
    "Region": "region",
    "Présents - Toutes séries": "presents",
    "Taux de réussite - Toutes séries": "taux",
    "Valeur ajoutée du taux de réussite - Toutes séries": "va",
}
# Orthographes corrigées dans le fichier source.
CORRECTIONS_REGION = {"NORMAIE": "NORMANDIE", "GRA EST": "GRAND EST"}


def charger(chemin: Path = CHEMIN) -> pd.DataFrame:
    df = pd.read_csv(chemin, sep=";", usecols=list(COLONNES), low_memory=False)
    df = df.rename(columns=COLONNES)
    df["region"] = df["region"].replace(CORRECTIONS_REGION)
    return df


def donnees_annee(df: pd.DataFrame, annee: int) -> pd.DataFrame:
    """Lycées d'une année ayant une valeur ajoutée calculée."""
    return df[(df["annee"] == annee) & (df["presents"] >= EFFECTIF_MIN) & df["va"].notna()]


def par_territoire(d: pd.DataFrame, niveau: str) -> pd.DataFrame:
    """Taux brut et VA moyens par territoire, pondérés par le nombre de présents."""
    poids = d.groupby(niveau)["presents"].sum()
    taux = (d["taux"] * d["presents"]).groupby(d[niveau]).sum() / poids
    va = (d["va"] * d["presents"]).groupby(d[niveau]).sum() / poids
    return pd.DataFrame({
        "etablissements": d.groupby(niveau).size(),
        "taux": taux,
        "va": va,
    }).rename_axis("territoire").reset_index()


def reponse(d: pd.DataFrame) -> dict:
    """Part des lycées à 95 % ou plus avec VA négative, et l'inverse à 85 % ou moins."""
    hauts = d[d["taux"] >= 95]
    bas = d[d["taux"] <= 85]
    return {
        "part_hauts_va_negative": (hauts["va"] < 0).mean(),
        "part_bas_va_positive": (bas["va"] > 0).mean(),
        "correlation": d["taux"].corr(d["va"]),
    }
