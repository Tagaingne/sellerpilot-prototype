"""Analyse des avis clients : thèmes, sentiment, réponses suggérées."""

import pandas as pd
import plotly.express as px
import streamlit as st

import data

reviews: pd.DataFrame = st.session_state.reviews

st.title("Analyse des avis clients")
st.caption("Thèmes et sentiment détectés automatiquement par l'IA sur vos avis des 60 derniers jours.")

f1, f2, f3 = st.columns([2, 2, 1.5])
product = f1.selectbox("Produit", ["Tous les produits", *data.PRODUCTS["produit"]])
sentiments = f2.multiselect("Sentiment", ["Positif", "Neutre", "Négatif"], default=["Positif", "Neutre", "Négatif"])
only_pending = f3.toggle("Sans réponse uniquement")

view = reviews[reviews["sentiment"].isin(sentiments)]
if product != "Tous les produits":
    view = view[view["produit"] == product]
if only_pending:
    view = view[~view["repondu"]]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Avis", len(view))
k2.metric("Note moyenne", f"{view['note'].mean():.1f} / 5" if len(view) else "—")
k3.metric("Part négative", f"{(view['sentiment'] == 'Négatif').mean():.0%}" if len(view) else "—")
k4.metric("Sans réponse", int((~view["repondu"]).sum()))

left, right = st.columns(2)
colors = {"Positif": "#2E9E5B", "Neutre": "#A0A0A0", "Négatif": "#D64545"}
with left:
    st.subheader("Thèmes les plus cités")
    themes = view.groupby(["theme", "sentiment"], as_index=False).size()
    fig = px.bar(themes, y="theme", x="size", color="sentiment", orientation="h", color_discrete_map=colors,
                 labels={"size": "Nombre d'avis", "theme": "", "sentiment": "Sentiment"})
    fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0), yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Sentiment par semaine")
    weekly = view.assign(semaine=view["date"].dt.to_period("W").dt.start_time).groupby(["semaine", "sentiment"], as_index=False).size()
    fig = px.bar(weekly, x="semaine", y="size", color="sentiment", color_discrete_map=colors,
                 labels={"size": "Avis", "semaine": "", "sentiment": "Sentiment"})
    fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, width="stretch")

st.subheader(f"Avis ({len(view)})")
stars = {1: "★☆☆☆☆", 2: "★★☆☆☆", 3: "★★★☆☆", 4: "★★★★☆", 5: "★★★★★"}
for index, review in view.head(25).iterrows():
    badge = {"Positif": "🟢", "Neutre": "⚪", "Négatif": "🔴"}[review["sentiment"]]
    status = "✅ Répondu" if review["repondu"] else "⏳ Sans réponse"
    with st.expander(f"{badge} {stars[review['note']]}  ·  {review['produit']}  ·  {review['theme']}  ·  {status}"):
        st.markdown(f"> {review['texte']}  \n— {review['client']}, le {review['date']:%d/%m/%Y}")
        if review["repondu"]:
            st.success("Vous avez déjà répondu à cet avis.")
            continue
        key = f"reply_{review['review_id']}"
        if st.button("✨ Générer une réponse", key=f"gen_{review['review_id']}"):
            st.session_state[key] = data.suggested_reply(review)
        if key in st.session_state:
            text = st.text_area("Réponse suggérée (modifiable)", st.session_state[key], key=f"edit_{review['review_id']}", height=110)
            if st.button("Envoyer la réponse", type="primary", key=f"send_{review['review_id']}"):
                st.session_state.reviews.loc[index, "repondu"] = True
                st.toast(f"Réponse envoyée à {review['client']}", icon="✅")
                st.rerun()
if len(view) > 25:
    st.caption(f"25 avis affichés sur {len(view)}. Affinez les filtres pour voir les autres.")
