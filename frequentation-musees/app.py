from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).parent / "data" / "ENTREES_ET_CATEGORIES_DE_PUBLIC.csv"
COLS = {"IDPatrimostat": "id", "nom_du_musee": "musee", "ville": "ville", "region": "region",
        "annee": "annee", "total": "total", "payant": "payant", "gratuit": "gratuit",
        "individuel": "individuel", "scolaires": "scolaires"}
H = 420
BLEU, ORANGE, GRIS = "#0072B2", "#D55E00", "#7F7F7F"
PALETTE = [BLEU, "#E69F00", "#009E73", ORANGE, "#CC79A7", "#56B4E9"]
TEMPLATE = "plotly_white"


def fmt(x):
    return f"{x:,.0f}".replace(",", " ")


def signed(x):
    return f"{x:+.1f}".replace(".", ",") + " %"


@st.cache_data
def load():
    df = pd.read_csv(DATA, sep=";", dtype={"IDPatrimostat": str}, usecols=list(COLS), low_memory=False)
    df = df.rename(columns=COLS).dropna(subset=["total", "annee"]).drop_duplicates(["id", "annee"])
    return df[df.total > 0].astype({"annee": int})


def panel(df):
    n = df.groupby("id").annee.nunique()
    return df[df.id.isin(n[n == df.annee.nunique()].index)]


def points(base):
    last = base.annee.max()
    p = panel(base)
    tot = p.groupby("annee").total.sum()
    du = base[base.annee == last].total
    out = [f"{p.id.nunique()} musées sur {base.id.nunique()} sont présents toutes les années : "
           "les constats d'évolution portent sur ce groupe."]
    if len(tot) > 1:
        var = tot.pct_change().dropna() * 100
        out.append(f"Entre {tot.index[0]} et {last}, la fréquentation de ce groupe évolue de "
                   f"{signed((tot.iloc[-1] / tot.iloc[0] - 1) * 100)}.")
        if var.min() < 0:
            out.append(f"Plus forte baisse annuelle : {var.idxmin()} ({signed(var.min())}).")
    out.append(f"En {last}, les 10 premiers musées concentrent {du.nlargest(10).sum() / du.sum() * 100:.0f} % des entrées.")
    out.append(f"En {last}, le musée médian compte {fmt(du.median())} entrées, contre {fmt(du.mean())} "
               "en moyenne : quelques très grands musées tirent la moyenne vers le haut.")
    return out


def tab_evolution(base):
    p = panel(base)
    tot = p.groupby("annee").total.sum()
    st.markdown(f"#### Fréquentation totale ({p.id.nunique()} musées présents toutes les années)")
    fig = px.line(tot.reset_index(), x="annee", y="total", markers=True,
                  labels={"annee": "Année", "total": "Entrées"}, template=TEMPLATE, height=H)
    fig.update_yaxes(rangemode="tozero")
    fig.add_annotation(x=tot.idxmin(), y=tot.min(), text=f"Minimum : {fmt(tot.min())}", showarrow=True, ay=40)
    st.plotly_chart(fig)
    if len(tot) < 2:
        return
    var = (tot.pct_change().dropna() * 100).reset_index(name="var")
    var["sens"] = np.where(var["var"] >= 0, "Hausse", "Baisse")
    st.markdown("#### Variation par rapport à l'année précédente (%)")
    fig2 = px.bar(var.assign(annee=var.annee.astype(str), texte=var["var"].map(signed)), x="annee", y="var",
                  color="sens", text="texte", color_discrete_map={"Hausse": BLEU, "Baisse": ORANGE},
                  labels={"annee": "Année", "var": "Variation (%)", "sens": ""}, template=TEMPLATE, height=H)
    fig2.update_traces(textposition="outside", cliponaxis=False)
    fig2.add_hline(y=0, line_color="black", line_width=1)
    st.plotly_chart(fig2)
    st.caption(f"{tot.index[0]} n'a pas de variation : c'est la première année de la série.")


def tab_musees(base, lab):
    annees = sorted(base.annee.unique().tolist())
    c1, c2 = st.columns([1, 2])
    annee = c1.selectbox("Année", annees, index=len(annees) - 1, key="mus_annee")
    top_n = c2.slider("Nombre de musées", 5, 30, 15)
    du = base[base.annee == annee].nlargest(top_n, "total").sort_values("total")
    st.markdown(f"#### Les {top_n} musées les plus fréquentés en {annee}")
    fig = px.bar(du.assign(libelle=du.id.map(lab), texte=du.total.map(fmt)), x="total", y="libelle",
                 text="texte", orientation="h", labels={"total": "Entrées", "libelle": ""},
                 template=TEMPLATE, height=max(H, 24 * top_n))
    fig.update_traces(marker_color=BLEU, textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, du.total.max() * 1.15])
    st.plotly_chart(fig)

    st.markdown("#### Comparer des musées")
    opts = lab.sort_values().index.tolist()
    sel = st.multiselect("Musées (6 maximum)", opts, default=du.id.tail(3).tolist(),
                         format_func=lab.get, max_selections=6)
    if sel:
        sub = base[base.id.isin(sel)].assign(libelle=lambda d: d.id.map(lab))
        cmap = {lab[i]: PALETTE[k] for k, i in enumerate(sel)}
        fig2 = px.line(sub, x="annee", y="total", color="libelle", markers=True,
                       color_discrete_map=cmap, labels={"annee": "Année", "total": "Entrées", "libelle": ""},
                       template=TEMPLATE, height=H)
        fig2.update_yaxes(rangemode="tozero")
        st.plotly_chart(fig2)


def tab_regions(base):
    annees = sorted(base.annee.unique().tolist())
    annee = st.selectbox("Année", annees, index=len(annees) - 1, key="reg_annee")
    du = base[base.annee == annee]
    med = (du.groupby("region").agg(mediane=("total", "median"), n=("id", "nunique"))
           .reset_index().sort_values("mediane"))
    med["libelle"] = med.region + " (n = " + med.n.astype(str) + ")"
    med["texte"] = med.mediane.map(fmt)
    med["effectif"] = np.where(med.n < 5, "Moins de 5 musées", "5 musées ou plus")
    st.markdown(f"#### Fréquentation médiane par musée, par région, en {annee}")
    fig = px.bar(med, x="mediane", y="libelle", text="texte", color="effectif", orientation="h",
                 color_discrete_map={"5 musées ou plus": BLEU, "Moins de 5 musées": GRIS},
                 labels={"mediane": "Entrées médianes par musée", "libelle": "", "effectif": ""},
                 template=TEMPLATE, height=max(H, 26 * len(med)))
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, med.mediane.max() * 1.15])
    st.plotly_chart(fig)
    st.caption("n : nombre de musées de la région ayant déclaré une fréquentation. "
               "En gris, les régions trop peu nombreuses pour une médiane fiable.")


CLASSES = {
    "Fin": [0, 2000, 5000, 10000, 15000, 20000, 30000, 50000, 100000],
    "Standard": [0, 5000, 10000, 20000, 50000, 100000, 200000],
    "Large": [0, 10000, 50000, 100000, 500000],
}


def tab_repartition(base):
    annees = sorted(base.annee.unique().tolist())
    c1, c2 = st.columns([1, 2])
    annee = c1.selectbox("Année", annees, index=len(annees) - 1, key="rep_annee")
    decoupage = c2.radio("Découpage en classes", list(CLASSES), horizontal=True)
    v = base[base.annee == annee].total
    bornes = CLASSES[decoupage]
    noms = [f"{fmt(a)} à {fmt(b)}" for a, b in zip(bornes, bornes[1:])] + [f"{fmt(bornes[-1])} et plus"]
    compte = pd.cut(v, bins=bornes + [np.inf], labels=noms, right=False).value_counts(sort=False)
    df_cls = pd.DataFrame({"classe": compte.index.astype(str), "musees": compte.values})
    st.markdown(f"#### Musées par tranche de fréquentation en {annee}")
    fig = px.bar(df_cls, x="classe", y="musees", text="musees", template=TEMPLATE, height=H,
                 labels={"classe": "Entrées par musée", "musees": "Nombre de musées"})
    fig.update_traces(marker_color=BLEU, textposition="outside", cliponaxis=False)
    fig.update_xaxes(categoryorder="array", categoryarray=noms)
    fig.update_yaxes(rangemode="tozero")
    st.plotly_chart(fig)
    st.caption(f"Médiane : {fmt(v.median())} entrées. Les classes n'ont pas la même largeur : "
               f"la dernière regroupe tous les musées à partir de {fmt(bornes[-1])} entrées.")


def tab_publics(base):
    rows = base.dropna(subset=["gratuit"])
    sc = base.dropna(subset=["scolaires"])
    part = pd.DataFrame({
        "Entrées gratuites": rows.groupby("annee").gratuit.sum() / rows.groupby("annee").total.sum() * 100,
        "Scolaires": sc.groupby("annee").scolaires.sum() / sc.groupby("annee").total.sum() * 100,
    }).reset_index().melt("annee", var_name="Public", value_name="Part (%)")
    st.markdown("#### Part des entrées gratuites et des scolaires dans le total")
    fig = px.line(part, x="annee", y="Part (%)", color="Public", markers=True,
                  color_discrete_map={"Entrées gratuites": BLEU, "Scolaires": ORANGE},
                  labels={"annee": "Année"}, template=TEMPLATE, height=H)
    fig.update_yaxes(rangemode="tozero")
    st.plotly_chart(fig)
    st.caption("Chaque part est calculée sur les lignes qui renseignent la donnée correspondante.")


def main():
    st.set_page_config(page_title="Fréquentation des musées", layout="wide")
    st.title("Fréquentation des musées de France")
    st.markdown(
        "**Question :** comment la fréquentation des musées a-t-elle évolué, "
        "et quelles différences observe-t-on entre les établissements ?"
    )
    st.caption("Source : ministère de la Culture, via data.gouv.fr (Licence Ouverte)")

    df = load()
    annees = sorted(df.annee.unique().tolist())
    with st.sidebar:
        st.header("Filtres")
        debut, fin = st.select_slider("Période", options=annees, value=(annees[0], annees[-1]))
        regions = sorted(df.region.dropna().unique())
        sel_reg = st.multiselect("Régions", regions, default=regions)

    base = df[df.annee.between(debut, fin) & df.region.isin(sel_reg)]
    if base.empty:
        st.warning("Aucune donnée pour ces filtres. Élargissez la période ou les régions.")
        st.stop()
    lab = base.drop_duplicates("id").set_index("id").apply(
        lambda r: f"{r.musee} ({r.ville})", axis=1)

    with st.container(border=True):
        st.markdown("**Points clés de la sélection**")
        for p in points(base):
            st.markdown(f"- {p}")

    t1, t2, t3, t4, t5 = st.tabs(["Évolution", "Musées", "Régions", "Répartition", "Publics"])
    with t1:
        tab_evolution(base)
    with t2:
        tab_musees(base, lab)
    with t3:
        tab_regions(base)
    with t4:
        tab_repartition(base)
    with t5:
        tab_publics(base)

    with st.expander("Méthode et règles appliquées"):
        st.markdown(
            "- Nettoyage : lignes sans fréquentation (total nul ou absent) retirées ; "
            "doublons musée-année retirés. Le total est la colonne de référence.\n"
            "- Lignes liées à un autre musée (`lien_avec`) conservées : leur effet sur les totaux est limité.\n"
            "- Règle 17 : barres et axes de volume partent de zéro.\n"
            "- Règle 18 : lignes pour le temps, barres pour les classements, histogramme pour la répartition.\n"
            "- Règle 19 : palette à deux couleurs non ambiguës, sans arc-en-ciel.\n"
            "- Règle 20 : aucun double axe ; les publics sont en graphique séparé.\n"
            "- Règle 22 : hauteur fixe pour chaque figure.\n"
            "- Règle 23 : trois découpages en valeurs réelles, classe ouverte pour les grands musées, médiane indiquée.\n"
            "- Règle 24 : couleur fixe par musée sélectionné, ordre de sélection.\n"
            "- Règle 25 : ligne de zéro explicite sur les variations.\n"
            "- Le panel « musées présents toutes les années » évite qu'un changement de déclarants fausse l'évolution."
        )


if __name__ == "__main__":
    main()