"""Les taux de réussite au bac reflètent-ils la performance des lycées ?

Application Streamlit : comparaison des taux bruts et des valeurs ajoutées (VA) des lycées
d'enseignement général et technologique (IVAL, ministère de l'Éducation nationale).
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from data_utils import (
    ANNEES_RUPTURE,
    INDICATEURS,
    NIVEAUX,
    SEUIL_BAS,
    SEUIL_EFFECTIF_VA,
    SEUIL_HAUT,
    charger_donnees,
    classements_croises,
    evolution_territoire,
    filtrer,
    paire_exemple,
    stats_cle,
    synthese_territoires,
)

st.set_page_config(
    page_title="Taux de réussite vs valeur ajoutée des lycées",
    page_icon="🎓",
    layout="wide",
)

# Règle GoldenViz 8 et 24 : palette adaptée au daltonisme, une couleur par groupe dans tout l'app.
SYMBOLE_SECTEUR = {"public": "circle", "privé sous contrat": "diamond"}
# Règles GoldenViz 19 et 25 : palette divergente centrée sur 0 pour les valeurs ajoutées.
ECHELLE_VA = "RdBu"
COULEUR_BRUT = "#4D4D4D"
COULEUR_NEG = "#B2182B"
COULEUR_POS = "#2166AC"
PLURIEL = {"region": "régions", "academie": "académies", "departement": "départements"}
FOOTER_SOURCE = (
    "Source : ministère de l'Éducation nationale, indicateurs de valeur ajoutée des lycées "
    "d'enseignement général et technologique (data.gouv.fr)."
)


def fr(valeur, decimales: int = 1, signe: bool = False) -> str:
    """Formate un nombre à la française (virgule décimale)."""
    if valeur is None or pd.isna(valeur):
        return "n.d."
    if decimales == 0:
        texte = f"{valeur:+,.0f}" if signe else f"{valeur:,.0f}"
        return texte.replace(",", " ")
    texte = f"{valeur:+.{decimales}f}" if signe else f"{valeur:.{decimales}f}"
    return texte.replace(".", ",")


@st.cache_data
def charger() -> pd.DataFrame:
    return charger_donnees()


# --------------------------------------------------------------------------- figures


def figure_nuage(d: pd.DataFrame, paire) -> go.Figure:
    """Taux brut en abscisse, valeur ajoutée en ordonnée : le désaccord se voit d'un coup d'œil."""
    d = d[d["va_eligible"]]
    fig = px.scatter(
        d,
        x="taux_reussite",
        y="va_reussite",
        color="va_reussite",
        symbol="secteur",
        symbol_map=SYMBOLE_SECTEUR,
        color_continuous_scale=ECHELLE_VA,
        color_continuous_midpoint=0,
        opacity=0.5,
        hover_name="etablissement",
        hover_data={
            "commune": True,
            "presents": True,
            "taux_acces": ":.0f",
            "taux_reussite": ":.0f",
            "va_reussite": ":+.0f",
            "secteur": False,
        },
        labels={
            "taux_reussite": "Taux de réussite brut (%)",
            "va_reussite": "Valeur ajoutée (points)",
            "presents": "Présents",
            "taux_acces": "Taux d'accès seconde→bac (%)",
            "commune": "Commune",
        },
    )
    x_min = max(0.0, float(np.floor(d["taux_reussite"].min() / 5) * 5) - 2)
    # Toute la plage est affichée : aucun point n'est coupé (règle 17).
    y_max = float(np.ceil(d["va_reussite"].abs().max()))
    fig.update_traces(marker=dict(size=7, opacity=0.8, line=dict(width=0.5, color="#333")),
                      selector=dict(mode="markers"))
    fig.update_xaxes(range=[x_min, 100.5], title_text="Taux de réussite brut (%)")
    fig.update_yaxes(range=[-y_max - 1, y_max + 1], title_text="Valeur ajoutée (points)")
    fig.add_vline(x=SEUIL_HAUT, line_dash="dot", line_color="#666",
                  annotation_text=f"{SEUIL_HAUT} %", annotation_position="top")
    fig.add_vline(x=SEUIL_BAS, line_dash="dot", line_color="#666",
                  annotation_text=f"{SEUIL_BAS} %", annotation_position="top")
    fig.add_hline(y=0, line_color="black", line_width=1.5,
                  annotation_text="VA = 0 : résultat conforme à ce qui est attendu",
                  annotation_position="top left")
    if paire:
        a, b = paire
        fig.add_trace(go.Scatter(
            x=[a["taux_reussite"], b["taux_reussite"]],
            y=[a["va_reussite"], b["va_reussite"]],
            mode="markers+text",
            text=["A", "B"],
            textposition="middle right",
            textfont=dict(size=14, color="black"),
            marker=dict(size=18, color="rgba(0,0,0,0)", line=dict(color="black", width=2.5)),
            name="Lycées de l'exemple",
            hoverinfo="skip",
        ))
    fig.update_layout(
        title="Un même taux brut recouvre des valeurs ajoutées très différentes",
        height=560,
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""),
        coloraxis_colorbar=dict(title="VA (pts)", x=1.01),
        margin=dict(t=110),
    )
    return fig


def figure_comparaison(t: pd.DataFrame, national: pd.Series | None) -> go.Figure:
    """Points par territoire : taux brut à gauche, VA à droite, triés par VA décroissante."""
    t = t.sort_values("va", ascending=False, na_position="last")
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.04,
        subplot_titles=("Taux brut (%)", "Valeur ajoutée (points)"),
    )
    fig.add_trace(
        go.Scatter(
            x=t["taux_brut"], y=t["territoire"], mode="markers",
            marker=dict(size=11, color=COULEUR_BRUT),
            name="Taux brut",
            hovertemplate="%{y} : %{x:.1f} %<extra></extra>",
        ),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=t["va"], y=t["territoire"], mode="markers",
            marker=dict(size=11, color=t["va"], colorscale=ECHELLE_VA, cmid=0,
                        colorbar=dict(title="VA (pts)", x=1.02, thickness=12)),
            name="Valeur ajoutée",
            hovertemplate="%{y} : %{x:+.1f} pts<extra></extra>",
        ),
        row=1, col=2,
    )
    fig.add_vline(x=0, line_color="black", line_width=1.5, row=1, col=2)
    if national is not None:
        fig.add_vline(x=national["taux_brut"], line_dash="dot", line_color="#666",
                      annotation_text="France", annotation_position="top", row=1, col=1)
        fig.add_vline(x=national["va"], line_dash="dot", line_color="#666",
                      annotation_text="France", annotation_position="top", row=1, col=2)
    fig.update_xaxes(title_text="Taux brut (%) : axe non nul, lire les positions", row=1, col=1)
    fig.update_xaxes(title_text="Points : 0 = résultat attendu", row=1, col=2)
    fig.update_layout(
        title="Le classement change selon l'indicateur retenu",
        height=max(380, 28 * len(t) + 140),
        template="plotly_white",
        showlegend=False,
        margin=dict(t=90),
    )
    return fig


def figure_evolution(e: pd.DataFrame, nom: str) -> go.Figure:
    """Deux panneaux empilés (pas d'axe double) : taux brut en haut, VA en barres en bas."""
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, row_heights=[0.55, 0.45],
        subplot_titles=(f"Taux de réussite brut, {nom} (%)", "Valeur ajoutée (points)"),
    )
    fig.add_trace(
        go.Scatter(x=e["annee"], y=e["taux_brut"], mode="lines+markers",
                   line=dict(color=COULEUR_BRUT), marker=dict(size=7), name="Taux brut",
                   hovertemplate="%{x} : %{y:.1f} %<extra></extra>"),
        row=1, col=1,
    )
    couleurs = [COULEUR_NEG if v < 0 else COULEUR_POS for v in e["va"]]
    fig.add_trace(
        go.Bar(x=e["annee"], y=e["va"], marker_color=couleurs, name="VA",
               hovertemplate="%{x} : %{y:+.1f} pts<extra></extra>"),
        row=2, col=1,
    )
    fig.add_hline(y=0, line_color="black", line_width=1.2, row=2, col=1)
    bande = dict(x0=min(ANNEES_RUPTURE) - 0.5, x1=max(ANNEES_RUPTURE) + 0.5,
                 fillcolor="grey", opacity=0.15, line_width=0)
    fig.add_vrect(**bande, row=1, col=1,
                  annotation_text="Contrôle continu : rupture de série",
                  annotation_position="top left")
    fig.add_vrect(**bande, row=2, col=1)
    fig.update_xaxes(dtick=1, tickformat="d")
    fig.update_layout(height=600, template="plotly_white", showlegend=False)
    return fig


# --------------------------------------------------------------------------- interface

df = charger()

st.title("Les taux de réussite au bac reflètent-ils la performance des lycées ?")
st.markdown(
    "Un lycée à **95 %** de réussite est-il nécessairement plus performant qu'un lycée à **85 %** ? "
    "Cette application compare les **taux bruts** aux **valeurs ajoutées**, qui tiennent compte "
    "du profil des élèves accueillis."
)

with st.sidebar:
    st.header("Paramètres")
    annee = st.selectbox("Année du baccalauréat", sorted(df["annee"].unique(), reverse=True))
    secteurs = st.multiselect("Secteur", list(SYMBOLE_SECTEUR), default=list(SYMBOLE_SECTEUR))
    effectif = st.slider(
        "Effectif minimum de présents",
        min_value=20, max_value=200, value=SEUIL_EFFECTIF_VA, step=10,
        help="Les valeurs ajoutées ne sont calculées qu'à partir de 40 candidats en série GT. "
             "Un seuil plus élevé réduit le bruit des petits établissements.",
    )
    niveau_label = st.radio("Niveau territorial", list(NIVEAUX), horizontal=True)
    niveau = NIVEAUX[niveau_label]
    indicateur = st.selectbox("Indicateur à comparer", list(INDICATEURS))
    options = sorted(df[niveau].dropna().unique())
    territoires = st.multiselect(
        f"{niveau_label}s comparés",
        options,
        default=options if len(options) <= 20 else options[:10],
        key=f"territoires_{niveau}",
    )
    st.divider()
    st.caption(FOOTER_SOURCE)

if not secteurs:
    st.info("Sélectionnez au moins un secteur dans la barre latérale.")
    st.stop()

d_annee = filtrer(df, annee, secteurs, effectif)
onglets = st.tabs(["1 · La question", "2 · Comparer", "3 · Classements", "4 · Évolution", "5 · Méthode"])

# ---- 1. La question
with onglets[0]:
    s = stats_cle(d_annee)
    if annee in ANNEES_RUPTURE:
        st.warning(
            f"{annee} est une année de contrôle continu : les taux sont anormalement élevés "
            "et ne sont pas comparables aux années d'examen terminal."
        )
    if s["n_hauts"] and s["n_bas"]:
        st.markdown(
            f"**Non.** En {annee}, parmi les {fr(s['n_hauts'], 0)} lycées à {SEUIL_HAUT} % ou plus de réussite, "
            f"**{fr(100 * s['part_hauts_va_negative'], 0)} %** ont une valeur ajoutée négative : ils font réussir "
            "leurs élèves moins que ne le laisse prévoir leur public. À l'inverse, parmi les "
            f"{fr(s['n_bas'], 0)} lycées à {SEUIL_BAS} % ou moins, **{fr(100 * s['part_bas_va_positive'], 0)} %** "
            "ont une valeur ajoutée positive."
        )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Lycées analysés", fr(s["n"], 0))
    c2.metric(f"≥ {SEUIL_HAUT} % avec VA < 0",
              f"{fr(100 * s['part_hauts_va_negative'], 0)} %" if s["n_hauts"] else "n.d.")
    c3.metric(f"≤ {SEUIL_BAS} % avec VA > 0",
              f"{fr(100 * s['part_bas_va_positive'], 0)} %" if s["n_bas"] else "n.d.")
    c4.metric("Corrélation taux brut / VA", fr(s["correlation"], 2),
              help="Coefficient de Pearson. Proche de 1 : les deux indicateurs vont dans le même sens, "
                   "mais pas au point de se remplacer.")

    paire = paire_exemple(d_annee)
    if s["n"] == 0:
        st.info("Aucun lycée ne correspond aux filtres choisis.")
    else:
        st.plotly_chart(figure_nuage(d_annee, paire))
        st.caption(
            "Chaque point est un lycée. Forme : public (rond) ou privé sous contrat (losange). "
            "Couleur : valeur ajoutée, bleu au-dessus de 0, rouge en dessous. L'axe horizontal ne part pas de "
            "zéro : il sert à lire les positions, pas à comparer des longueurs."
        )

    if paire:
        a, b = paire
        ca, cb = st.columns(2)
        with ca.container(border=True):
            st.markdown(f"**A · {a['etablissement']}**")
            st.markdown(f"{a['commune']} · {a['secteur']} · {fr(a['presents'], 0)} présents")
            st.metric("Taux de réussite brut", f"{fr(a['taux_reussite'], 0)} %")
            st.metric("Valeur ajoutée", f"{fr(a['va_reussite'], 0, signe=True)} pts")
        with cb.container(border=True):
            st.markdown(f"**B · {b['etablissement']}**")
            st.markdown(f"{b['commune']} · {b['secteur']} · {fr(b['presents'], 0)} présents")
            st.metric("Taux de réussite brut", f"{fr(b['taux_reussite'], 0)} %")
            st.metric("Valeur ajoutée", f"{fr(b['va_reussite'], 0, signe=True)} pts")
        ecart_brut = a["taux_reussite"] - b["taux_reussite"]
        ecart_va = b["va_reussite"] - a["va_reussite"]
        if ecart_va > 0:
            st.markdown(
                f"Le lycée A affiche **{fr(ecart_brut, 0)} points de plus** que B au taux brut, "
                f"mais une valeur ajoutée **inférieure de {fr(ecart_va, 0)} points**. "
                "Le classement brut et le classement ajusté ne racontent pas la même histoire."
            )
    st.caption(
        "Exemple choisi parmi les lycées d'au moins 100 présents, pour limiter l'effet des très petits effectifs. "
        f"{FOOTER_SOURCE}"
    )

# ---- 2. Comparer
with onglets[1]:
    if not territoires:
        st.info(f"Sélectionnez au moins un {niveau_label.lower()} dans la barre latérale.")
    else:
        d_terr = d_annee[d_annee[niveau].isin(territoires)]
        t = synthese_territoires(d_terr, niveau, indicateur)
        if t.empty:
            st.warning(
                f"Aucune donnée pour « {indicateur} » en {annee} : cet indicateur n'est pas publié "
                "pour cette année (les taux de mentions commencent en 2017)."
            )
        else:
            nat = synthese_territoires(d_annee.assign(france="France"), "france", indicateur)
            national = nat.iloc[0] if not nat.empty else None
            st.plotly_chart(figure_comparaison(t, national))
            st.caption(
                "Chaque ligne est un territoire. Le taux brut ne tient pas compte du public accueilli ; "
                "la VA le compare à ce qui est attendu. Les moyennes par territoire sont pondérées par "
                "les effectifs (approximation, voir l'onglet Méthode)."
            )
            ecart = (
                t.dropna(subset=["rang_va"])
                .assign(ecart=lambda x: (x["rang_brut"] - x["rang_va"]).abs())
                .sort_values("ecart", ascending=False)
            )
            if not ecart.empty:
                g = ecart.iloc[0]
                st.markdown(
                    f"Plus grand décalage : **{g['territoire']}** est "
                    f"{int(g['rang_brut'])}ᵉ pour le taux brut et {int(g['rang_va'])}ᵉ pour la valeur ajoutée "
                    f"(sur {len(t)} {PLURIEL[niveau]} affichés)."
                )
            st.dataframe(
                t[["territoire", "nb_etablissements", "presents", "taux_brut", "va",
                   "rang_brut", "rang_va"]].rename(columns={
                    "territoire": niveau_label,
                    "nb_etablissements": "Établissements",
                    "presents": "Présents",
                    "taux_brut": "Taux brut (%)",
                    "va": "VA (pts)",
                    "rang_brut": "Rang brut",
                    "rang_va": "Rang VA",
                }).sort_values("VA (pts)", ascending=False),
                hide_index=True,
                column_config={
                    "Présents": st.column_config.NumberColumn(format="%d"),
                    "Taux brut (%)": st.column_config.NumberColumn(format="%.1f"),
                    "VA (pts)": st.column_config.NumberColumn(format="%+.1f"),
                    "Rang brut": st.column_config.NumberColumn(format="%d"),
                    "Rang VA": st.column_config.NumberColumn(format="%d"),
                },
            )

# ---- 3. Classements
with onglets[2]:
    n_top = st.slider("Nombre de lycées par classement", 5, 20, 10, key="n_top")
    tb, tv, communs = classements_croises(d_annee, n_top)
    s = stats_cle(d_annee)
    st.markdown(
        f"En {annee}, **{fr(s['nb_100'], 0)} lycées** affichent 100 % de réussite. Au sommet du classement brut, "
        "les places sont donc à égalité et l'ordre dépend surtout de l'effectif. "
        f"**{communs} établissement(s)** figure(nt) à la fois dans le top {n_top} brut et dans le top {n_top} VA."
    )
    colonnes = {
        "etablissement": "Établissement",
        "commune": "Commune",
        "taux_reussite": "Taux brut (%)",
        "va_reussite": "VA (pts)",
        "presents": "Présents",
    }
    cfg = {
        "Taux brut (%)": st.column_config.NumberColumn(format="%.0f"),
        "VA (pts)": st.column_config.NumberColumn(format="%+.0f"),
        "Présents": st.column_config.NumberColumn(format="%d"),
    }
    g1, g2 = st.columns(2)
    with g1:
        st.subheader("Top par taux brut")
        st.dataframe(tb[list(colonnes)].rename(columns=colonnes), hide_index=True, column_config=cfg)
    with g2:
        st.subheader("Top par valeur ajoutée")
        st.dataframe(tv[list(colonnes)].rename(columns=colonnes), hide_index=True, column_config=cfg)
    st.caption(
        "Classements calculés sur les lycées d'au moins le nombre de présents choisi dans la barre latérale. "
        "À égalité de taux brut, les effectifs les plus grands passent devant."
    )

# ---- 4. Évolution
with onglets[3]:
    d_hist = filtrer(df, None, secteurs, effectif)
    nom = st.selectbox(f"{niveau_label} à suivre", options, key=f"evo_{niveau}")
    e = evolution_territoire(d_hist, niveau, nom, indicateur)
    if e["taux_brut"].isna().all():
        st.warning(f"« {indicateur} » n'est pas publié pour {nom} sur la période.")
    else:
        st.plotly_chart(figure_evolution(e, nom))
        st.caption(
            "En 2020 et 2021, le contrôle continu a gonflé les taux bruts : ils ne sont pas comparables aux "
            "autres années. Le taux brut est tracé sur un axe non nul ; les barres de VA partent de 0."
        )
        dernier = e.dropna(subset=["va"]).tail(1)
        if not dernier.empty:
            st.markdown(
                f"En {int(dernier['annee'].iloc[0])}, {nom} affiche un taux brut de "
                f"**{fr(dernier['taux_brut'].iloc[0])} %** et une valeur ajoutée de "
                f"**{fr(dernier['va'].iloc[0], signe=True)} pts**."
            )

# ---- 5. Méthode
with onglets[4]:
    st.markdown("### Ce que mesurent les indicateurs")
    st.markdown(
        "- **Taux de réussite brut** : part des présents reçus au bac. Il ne tient pas compte du public accueilli.\n"
        "- **Valeur ajoutée (VA)** : écart entre le résultat observé et le résultat attendu, compte tenu des caractéristiques "
        "des élèves (âge, sexe, niveau à l'entrée, profil social, note au brevet, part d'élèves en retard). "
        "Une VA positive signifie que l'établissement fait réussir ses élèves plus que prévu.\n"
        "- **Taux d'accès seconde→bac** : part des élèves entrés en seconde qui obtiennent le bac, "
        "disponible seulement pour les lycées à cycle complet."
    )
    st.markdown("### Limites à garder en tête")
    st.markdown(
        "- **Petits effectifs** : la VA n'est pas calculée sous 40 candidats (série GT). Le filtre de la barre latérale "
        "permet d'exclure les établissements trop petits pour être comparés.\n"
        "- **Années 2020 et 2021** : contrôle continu, rupture de série, taux bruts nettement plus élevés.\n"
        "- **Unité de la VA** : la documentation consultée ne précise pas l'unité ; l'application la lit comme des "
        "points de pourcentage, en cohérence avec des taux exprimés en %.\n"
        "- **Agrégation** : les moyennes par territoire sont pondérées par les effectifs. La méthode officielle "
        "d'agrégation des VA n'est pas documentée ici : les valeurs de territoire sont donc indicatives.\n"
        "- **Corrélation, pas causalité** : une VA négative ne prouve pas à elle seule un mauvais enseignement."
    )
    st.markdown("### Règles GoldenViz appliquées")
    st.markdown(
        "| Règle | Application |\n"
        "|---|---|\n"
        "| 1 · Titre clair | Chaque graphique énonce son message |\n"
        "| 2 et 3 · Étiquettes d'axes, unités | Axes titrés, unités en % ou en points |\n"
        "| 5 · Contexte d'annotation | Seuils 85 % et 95 %, zéro de la VA, bande grise 2020-2021 |\n"
        "| 6 · Incertitude (partiel) | Effectif visible au survol, seuil de 40 présents pour la VA ; pas d'intervalle de confiance |\n"
        "| 8 et 24 · Accessibilité, couleurs cohérentes | Palette adaptée au daltonisme, un symbole par secteur |\n"
        "| 9 · Étiquetage direct | Lycées A et B annotés directement sur le graphique |\n"
        "| 12 · Trier les barres | Territoires triés par VA décroissante |\n"
        "| 13 · Surimpression | Points semi-transparents dans le nuage |\n"
        "| 14 · Précision décimale | Un chiffre après la virgule pour les taux, entier pour les exemples |\n"
        "| 17 · Échelle appropriée | Zéro conservé pour les barres ; axe non nul seulement pour les positions |\n"
        "| 18 · Type de graphique | Nuage pour une relation, points pour une comparaison, lignes pour le temps |\n"
        "| 19 et 25 · Palette continue, référence zéro | Palette divergente centrée sur 0, zéro visible |\n"
        "| 20 · Pas de double axe | Évolution en deux panneaux superposés |\n"
    )
    st.caption(FOOTER_SOURCE)
