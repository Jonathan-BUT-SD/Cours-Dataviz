"""Tests de la couche de données (lancer : python -m pytest tests)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import data_utils as du  # noqa: E402


@pytest.fixture(scope="module")
def donnees() -> pd.DataFrame:
    return du.charger_donnees()


def _etablissements(lignes: list[dict]) -> pd.DataFrame:
    """Petite table synthétique avec les colonnes utilisées par les calculs."""
    base = {
        "annee": 2025, "uai": "0000000A", "etablissement": "X", "secteur": "public",
        "commune": "C", "departement": "D1", "academie": "A1", "region": "R1",
        "presents": 100, "effectif_seconde": 100, "taux_reussite": 95.0,
        "va_reussite": 0.0, "taux_acces": 80.0, "va_acces": 0.0,
        "taux_mentions": 50.0, "va_mentions": 0.0,
    }
    lignes_completes = [{**base, **ligne} for ligne in lignes]
    d = pd.DataFrame(lignes_completes)
    d["va_eligible"] = d["va_reussite"].notna()
    d["rupture"] = d["annee"].isin(du.ANNEES_RUPTURE)
    return d


def test_chargement_corrige_les_regions(donnees):
    regions = set(donnees["region"].dropna())
    assert "NORMAIE" not in regions and "GRA EST" not in regions
    assert {"NORMANDIE", "GRAND EST"} <= regions


def test_chargement_colonnes_et_annees(donnees):
    assert {"taux_reussite", "va_reussite", "presents", "annee"} <= set(donnees.columns)
    assert donnees["annee"].min() == 2012 and donnees["annee"].max() == 2025
    assert donnees["uai"].str.len().eq(8).all()


def test_moyenne_ponderee_manuelle():
    d = _etablissements([
        {"region": "R1", "taux_reussite": 90.0, "presents": 100},
        {"region": "R1", "taux_reussite": 100.0, "presents": 300},
        {"region": "R2", "taux_reussite": 80.0, "presents": 50},
    ])
    t = du.synthese_territoires(d, "region", "Taux de réussite au bac").set_index("territoire")
    assert t.loc["R1", "taux_brut"] == pytest.approx((90 * 100 + 100 * 300) / 400)
    assert t.loc["R2", "taux_brut"] == pytest.approx(80.0)


def test_valeur_manquante_exclue_de_la_moyenne():
    d = _etablissements([
        {"region": "R1", "va_reussite": 2.0, "presents": 100},
        {"region": "R1", "va_reussite": np.nan, "presents": 900},
    ])
    t = du.synthese_territoires(d, "region", "Taux de réussite au bac").set_index("territoire")
    assert t.loc["R1", "va"] == pytest.approx(2.0)
    assert t.loc["R1", "nb_va"] == 1


def test_rangs_brut_et_va_differents():
    d = _etablissements([
        {"region": "R1", "taux_reussite": 99.0, "va_reussite": -2.0},
        {"region": "R2", "taux_reussite": 90.0, "va_reussite": 3.0},
    ])
    t = du.synthese_territoires(d, "region", "Taux de réussite au bac").set_index("territoire")
    assert t.loc["R1", "rang_brut"] == 1 and t.loc["R1", "rang_va"] == 2
    assert t.loc["R2", "rang_brut"] == 2 and t.loc["R2", "rang_va"] == 1


def test_stats_cle_seuils_95_et_85():
    d = _etablissements([
        {"taux_reussite": 95.0, "va_reussite": -3.0},   # haut, VA négative
        {"taux_reussite": 96.0, "va_reussite": 2.0},    # haut, VA positive
        {"taux_reussite": 85.0, "va_reussite": 4.0},    # bas, VA positive
        {"taux_reussite": 88.0, "va_reussite": -1.0},   # ni haut ni bas
    ])
    s = du.stats_cle(d)
    assert s["n_hauts"] == 2 and s["part_hauts_va_negative"] == pytest.approx(0.5)
    assert s["n_bas"] == 1 and s["part_bas_va_positive"] == pytest.approx(1.0)
    assert s["nb_100"] == 0


def test_paire_exemple_respecte_les_seuils():
    d = _etablissements([
        {"etablissement": "A", "taux_reussite": 95.0, "va_reussite": -3.0, "presents": 200},
        {"etablissement": "A2", "taux_reussite": 97.0, "va_reussite": -1.0, "presents": 200},
        {"etablissement": "B", "taux_reussite": 86.0, "va_reussite": 10.0, "presents": 150},
        {"etablissement": "petit", "taux_reussite": 80.0, "va_reussite": 30.0, "presents": 20},
    ])
    a, b = du.paire_exemple(d)
    assert a["etablissement"] == "A"   # VA la plus basse parmi les taux >= 95
    assert b["etablissement"] == "B"   # VA la plus haute parmi les taux <= 90 (effectif >= 100)


def test_classements_croises_sans_recouvrement():
    d = _etablissements([
        {"uai": "1", "taux_reussite": 100.0, "va_reussite": -5.0, "presents": 300},
        {"uai": "2", "taux_reussite": 90.0, "va_reussite": 9.0, "presents": 300},
    ])
    tb, tv, communs = du.classements_croises(d, n=1)
    assert tb.iloc[0]["uai"] == "1" and tv.iloc[0]["uai"] == "2"
    assert communs == 0


def test_evolution_territoire_une_ligne_par_annee():
    d = _etablissements([
        {"annee": 2024, "region": "R1", "taux_reussite": 95.0},
        {"annee": 2025, "region": "R1", "taux_reussite": 96.0},
    ])
    e = du.evolution_territoire(d, "region", "R1", "Taux de réussite au bac")
    assert list(e["annee"]) == [2024, 2025]
    assert list(e["taux_brut"]) == pytest.approx([95.0, 96.0])
