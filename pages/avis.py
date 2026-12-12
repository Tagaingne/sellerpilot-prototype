"""Analyse des avis clients : thèmes, sentiment, réponses suggérées.

V2 (après les tests utilisateurs) :
- le problème n° 1 des avis négatifs est affiché en tête de page ;
- le graphique des thèmes ne montre que les avis négatifs, triés du plus au moins cité ;
- les avis négatifs sans réponse sont listés en premier, avec le bouton de réponse visible
  sans avoir à ouvrir l'avis ;
- une confirmation s'affiche après l'envoi, avec le nombre d'avis restant à traiter.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

import data

reviews: pd.DataFrame = st.session_state.reviews

st.title("Analyse des avis clients")
st.caption("Thèmes et sentiment détectés automatiquement par l'IA sur vos avis des 60 derniers jours.")

# --- Confirmation de la dernière réponse envoyée (V2) ---------------------------------
if "last_sent" in st.session_state:
    client, remaining = st.session_state.pop("last_sent")
    st.success(f"✅ Réponse envoyée à **{client}**. Il reste **{remaining}** avis négatifs sans réponse.")

# --- Problème n° 1 mis en avant (V2) ---------------------------------------------------
theme, count = data.top_negative_theme(reviews)
pending_all = reviews[(reviews["sentiment"] == "Négatif") & (~reviews["repondu"])]
st.error(
    f"🔎 **Problème n° 1 dans vos avis négatifs : « {theme} »** ({count} avis). "
    f"{len(pending_all)} avis négatifs attendent une réponse."
)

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
k2.metric("Note moyenne (60 j)", f"{data.fr(view['note'].mean())} / 5" if len(view) else "—")
k3.metric("Part négative", f"{(view['sentiment'] == 'Négatif').mean():.0%}" if len(view) else "—")
k4.metric("Négatifs sans réponse", int(((view["sentiment"] == "Négatif") & (~view["repondu"])).sum()))

left, right = st.columns(2)
colors = {"Positif": "#2E9E5B", "Neutre": "#A0A0A0", "Négatif": "#D64545"}
with left:
    st.subheader("Thèmes des avis négatifs")
    negatives = view[view["sentiment"] == "Négatif"]["theme"].value_counts().rename_axis("theme").reset_index(name="avis")
    if len(negatives):
        fig = px.bar(negatives, y="theme", x="avis", orientation="h", text="avis",
                     color_discrete_sequence=[colors["Négatif"]], labels={"avis": "Avis négatifs", "theme": ""})
        fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0), yaxis={"categoryorder": "total ascending"}, showlegend=False)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    else:
        st.info("Aucun avis négatif avec ces filtres.")
with right:
    st.subheader("Sentiment par semaine")
    weekly = view.assign(semaine=view["date"].dt.to_period("W").dt.start_time).groupby(["semaine", "sentiment"], as_index=False).size()
    fig = px.bar(weekly, x="semaine", y="size", color="sentiment", color_discrete_map=colors,
                 labels={"size": "Avis", "semaine": "", "sentiment": "Sentiment"})
    fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=-0.18, x=0))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def reply_block(index: int, review: pd.Series) -> None:
    """Bouton de réponse, réponse modifiable et envoi."""
    key = f"reply_{review['review_id']}"
    if key not in st.session_state:
        if st.button("✨ Générer une réponse", key=f"gen_{review['review_id']}", type="primary"):
            st.session_state[key] = data.suggested_reply(review)
            st.rerun()
        return
    st.text_area("Réponse suggérée (modifiable)", st.session_state[key], key=f"edit_{review['review_id']}", height=100)
    if st.button("📨 Envoyer la réponse", type="primary", key=f"send_{review['review_id']}"):
        st.session_state.reviews.loc[index, "repondu"] = True
        reviews_now = st.session_state.reviews
        remaining = int(((reviews_now["sentiment"] == "Négatif") & (~reviews_now["repondu"])).sum())
        st.session_state["last_sent"] = (review["client"], remaining)
        st.rerun()


stars = {1: "★☆☆☆☆", 2: "★★☆☆☆", 3: "★★★☆☆", 4: "★★★★☆", 5: "★★★★★"}
to_answer = view[(view["sentiment"] == "Négatif") & (~view["repondu"])]
others = view.drop(to_answer.index)

st.subheader(f"💬 À traiter : avis négatifs sans réponse ({len(to_answer)})")
for index, review in to_answer.head(8).iterrows():
    with st.container(border=True):
        st.markdown(
            f"🔴 {stars[review['note']]} · **{review['produit']}** · {review['theme']}  \n"
            f"> {review['texte']}  \n— {review['client']}, le {review['date']:%d/%m/%Y}"
        )
        reply_block(index, review)
if len(to_answer) > 8:
    st.caption(f"8 avis affichés sur {len(to_answer)} à traiter. Filtrez par produit pour voir les autres.")

with st.expander(f"Voir les autres avis ({len(others)})"):
    for _, review in others.head(25).iterrows():
        badge = {"Positif": "🟢", "Neutre": "⚪", "Négatif": "🔴"}[review["sentiment"]]
        status = "✅ Répondu" if review["repondu"] else "⏳ Sans réponse"
        st.markdown(f"{badge} {stars[review['note']]} · {review['produit']} · {review['theme']} · {status}  \n> {review['texte']}")
