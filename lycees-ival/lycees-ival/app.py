"""Taux de réussite au bac et valeur ajoutée des lycées."""

import plotly.express as px
import streamlit as st

from data_utils import NIVEAUX, charger, donnees_annee, par_territoire, reponse

st.set_page_config(page_title="Bac : taux bruts et valeur ajoutée", page_icon="🎓", layout="wide")


@st.cache_data
def lire():
    return charger()


df = lire()

with st.sidebar:
    annee = st.selectbox("Année", sorted(df["annee"].unique(), reverse=True))
    niveau_label = st.radio("Territoire", list(NIVEAUX), horizontal=True)

niveau = NIVEAUX[niveau_label]
d = donnees_annee(df, annee)

st.title("Taux de réussite au bac et valeur ajoutée des lycées")
st.write("Un lycée à 95 % de réussite est-il forcément plus performant qu'un lycée à 85 % ?")

if annee in (2020, 2021):
    st.info("Années de contrôle continu : les taux sont plus élevés que les autres années.")

r = reponse(d)
c1, c2, c3 = st.columns(3)
c1.metric("Lycées à 95 % ou plus avec VA négative", f"{r['part_hauts_va_negative']:.0%}")
c2.metric("Lycées à 85 % ou moins avec VA positive", f"{r['part_bas_va_positive']:.0%}")
c3.metric("Corrélation taux brut / VA", f"{r['correlation']:.2f}".replace(".", ","))

st.subheader("Taux brut et valeur ajoutée des lycées")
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
    labels={"taux": "Taux de réussite brut (%)", "va": "Valeur ajoutée (points)"},
)
fig.add_hline(y=0, line_color="black")
fig.add_vline(x=95, line_dash="dot", line_color="grey")
fig.add_vline(x=85, line_dash="dot", line_color="grey")
fig.update_layout(height=480, template="plotly_white", coloraxis_showscale=False)
st.plotly_chart(fig)

st.subheader(f"Comparer les {niveau_label.lower()}s")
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
st.caption(
    "Source : ministère de l'Éducation nationale, indicateurs de valeur ajoutée des lycées (data.gouv.fr). "
    "Lycées d'au moins 40 présents. Moyennes pondérées par le nombre de présents."
)
