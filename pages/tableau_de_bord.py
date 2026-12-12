"""Tableau de bord vendeur : indicateurs clés, ventes, actions prioritaires."""

from datetime import timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

import data

sales: pd.DataFrame = st.session_state.sales
reviews: pd.DataFrame = st.session_state.reviews
today = pd.Timestamp(data.TODAY)

st.title("Tableau de bord")
st.caption(f"Données au {data.TODAY:%d/%m/%Y}")

period = st.segmented_control("Période", ["7 jours", "30 jours", "90 jours"], default="30 jours")
days = int((period or "30 jours").split()[0])
current = sales[sales["date"] >= today - timedelta(days=days)]
previous = sales[(sales["date"] < today - timedelta(days=days)) & (sales["date"] >= today - timedelta(days=2 * days))]
recent_reviews = reviews[reviews["date"] >= today - timedelta(days=days)]
pending = reviews[(reviews["sentiment"] == "Négatif") & (~reviews["repondu"])]


def delta(now: float, before: float) -> str:
    return f"{(now - before) / before:+.0%}" if before else "—"


c1, c2, c3, c4 = st.columns(4)
c1.metric("Chiffre d'affaires", f"{current['ca'].sum():,.0f} €".replace(",", " "), delta(current["ca"].sum(), previous["ca"].sum()))
c2.metric("Unités vendues", f"{current['quantite'].sum():,}".replace(",", " "), delta(current["quantite"].sum(), previous["quantite"].sum()))
c3.metric(f"Note moyenne ({days} j)", f"{data.fr(recent_reviews['note'].mean())} / 5" if len(recent_reviews) else "—", f"{len(recent_reviews)} avis", delta_color="off")
c4.metric("Avis négatifs sans réponse", len(pending), "à traiter" if len(pending) else "aucun", delta_color="inverse" if len(pending) else "off")

st.subheader("⚡ Actions prioritaires")
recos = data.recommendations(sales, reviews)
links = {"Stock": "pages/previsions.py", "Avis": "pages/avis.py", "Produit": "pages/avis.py", "Prix": "pages/assistant.py"}
icons = {"haute": "🔴", "moyenne": "🟠", "basse": "🟢"}
for reco in recos[:4]:
    with st.container(border=True):
        left, right = st.columns([5, 1.3])
        left.markdown(f"{icons[reco.priorite]} **{reco.titre}**  \n{reco.detail}")
        right.page_link(links[reco.type], label="Voir →")

left, right = st.columns([3, 2])
with left:
    st.subheader("Ventes")
    daily = current.groupby("date", as_index=False)["ca"].sum()
    fig = px.area(daily, x="date", y="ca", labels={"ca": "CA (€)", "date": ""})
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Meilleurs produits")
    top = (
        current.groupby("product_id", as_index=False)["ca"].sum()
        .merge(data.PRODUCTS[["product_id", "produit", "stock"]], on="product_id")
        .sort_values("ca", ascending=False)[["produit", "ca", "stock"]]
    )
    st.dataframe(
        top, hide_index=True, width="stretch",
        column_config={"produit": "Produit", "ca": st.column_config.NumberColumn("CA", format="%.0f €"), "stock": "Stock"},
    )
