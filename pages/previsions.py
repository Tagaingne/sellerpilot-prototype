"""Prévision des ventes par produit et couverture du stock."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data

sales: pd.DataFrame = st.session_state.sales

st.title("Prévision des ventes")
st.caption("Prévision à 30 jours calculée à partir de votre historique de ventes.")

status = data.stock_status(sales)
names = data.PRODUCTS.set_index("produit")["product_id"]
choice = st.selectbox("Produit", list(names.index))
pid = names[choice]
row = status.set_index("product_id").loc[pid]

history = sales[sales["product_id"] == pid].groupby("date", as_index=False)["quantite"].sum().tail(60)
prev = data.forecast(sales, pid)

c1, c2, c3 = st.columns(3)
c1.metric("Ventes prévues (30 j)", f"{prev['prevision'].sum():.0f} unités")
c2.metric("Stock actuel", f"{int(row['stock'])} unités")
days = row["jours_de_stock"]
c3.metric("Couverture du stock", f"{days:.0f} jours", "Risque de rupture" if days < 10 else "OK", delta_color="inverse" if days < 10 else "normal")

if days < 10:
    need = int(row["ventes_jour_prevues"] * 30 - row["stock"])
    st.error(f"⚠️ Rupture prévue vers le {(pd.Timestamp(data.TODAY) + pd.Timedelta(days=days)):%d/%m}. Commandez environ **{need} unités** pour couvrir 30 jours.")

fig = go.Figure()
fig.add_trace(go.Scatter(x=history["date"], y=history["quantite"], name="Ventes réelles", line=dict(color="#4C72B0")))
fig.add_trace(go.Scatter(x=pd.concat([prev["date"], prev["date"][::-1]]), y=pd.concat([prev["haut"], prev["bas"][::-1]]),
                         fill="toself", fillcolor="rgba(255,127,14,0.15)", line=dict(width=0), name="Intervalle probable"))
fig.add_trace(go.Scatter(x=prev["date"], y=prev["prevision"], name="Prévision", line=dict(color="#FF7F0E", dash="dash")))
fig.update_layout(height=380, margin=dict(l=0, r=0, t=10, b=0), yaxis_title="Unités / jour", legend=dict(orientation="h", y=-0.15))
st.plotly_chart(fig, width="stretch")

st.subheader("Stock de tous les produits")
table = status.sort_values("jours_de_stock")[["produit", "stock", "ventes_jour_prevues", "jours_de_stock"]]
st.dataframe(
    table, hide_index=True, width="stretch",
    column_config={
        "produit": "Produit", "stock": "Stock",
        "ventes_jour_prevues": st.column_config.NumberColumn("Ventes / jour prévues", format="%.1f"),
        "jours_de_stock": st.column_config.ProgressColumn("Jours de stock", format="%.0f j", min_value=0, max_value=60),
    },
)
