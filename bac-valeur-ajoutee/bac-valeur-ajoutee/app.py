"""Taux de réussite au bac et valeur ajoutée des lycées."""

import plotly.express as px
import streamlit as st

from data_utils import NIVEAUX, charger, donnees_annee, par_territoire, reponse

st.set_page_config(page_title="Bac et valeur ajoutée", page_icon="🎓", layout="wide")


@st.cache_data
def lire():
    return charger()


df = lire()

with st.sidebar:
    annee = st.selectbox("Année", sorted(df["annee"].unique(), reverse=True))
    niveau_label = st.radio("Territoire", list(NIVEAUX), horizontal=True)

niveau = NIVEAUX[niveau_label]
d = donnees_annee(df, annee)

st.title("Taux de réussite au bac et valeur ajoutée")
if annee in (2020, 2021):
    st.info("Contrôle continu : taux plus élevés.")

r = reponse(d)
c1, c2, c3 = st.columns(3)
c1.metric("VA négative, taux ≥ 95 %", f"{r['part_hauts_va_negative']:.0%}")
c2.metric("VA positive, taux ≤ 85 %", f"{r['part_bas_va_positive']:.0%}")
c3.metric("Corrélation", f"{r['correlation']:.2f}".replace(".", ","))

fig = px.scatter(
    d,
    x="taux",
    y="va",
    color="va",
    color_continuous_scale="RdBu",
    color_continuous_midpoint=0,
    opacity=0.6,
    hover_name="etablissement",
    hover_data={"commune": True, "presents": True, "taux": ":.0f", "va": ":+.0f"},
    labels={"taux": "Taux brut (%)", "va": "Valeur ajoutée (points)"},
)
fig.add_hline(y=0, line_color="black")
fig.add_vline(x=95, line_dash="dot", line_color="grey")
fig.add_vline(x=85, line_dash="dot", line_color="grey")
fig.update_layout(height=480, template="plotly_white", coloraxis_showscale=False)
st.plotly_chart(fig)

t = par_territoire(d, niveau).sort_values("va", ascending=False)
t["rang_brut"] = t["taux"].rank(ascending=False, method="min").astype(int)
t["rang_va"] = t["va"].rank(ascending=False, method="min").astype(int)
st.dataframe(
    t.rename(columns={
        "territoire": niveau_label,
        "etablissements": "Lycées",
        "taux": "Taux brut (%)",
        "va": "VA (points)",
        "rang_brut": "Rang brut",
        "rang_va": "Rang VA",
    }),
    hide_index=True,
    column_config={
        "Taux brut (%)": st.column_config.NumberColumn(format="%.1f"),
        "VA (points)": st.column_config.NumberColumn(format="%+.1f"),
    },
)
