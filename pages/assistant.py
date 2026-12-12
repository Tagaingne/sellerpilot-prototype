"""Assistant conversationnel qui recommande des actions (réponses simulées)."""

import pandas as pd
import streamlit as st

import data

sales: pd.DataFrame = st.session_state.sales
reviews: pd.DataFrame = st.session_state.reviews

st.title("Assistant SellerPilot")
st.caption("Posez une question sur vos ventes, votre stock, vos prix ou vos avis.")


def answer(question: str) -> str:
    q = question.lower()
    recos = data.recommendations(sales, reviews)
    status = data.stock_status(sales).sort_values("jours_de_stock")
    if any(w in q for w in ["stock", "rupture", "réappro", "commander"]):
        lines = [f"- **{r['produit']}** : {r['jours_de_stock']:.0f} jours de stock ({int(r['stock'])} unités)" for _, r in status.head(3).iterrows()]
        return "Voici les produits les plus à risque :\n" + "\n".join(lines) + "\n\n➡️ Je vous conseille de réapprovisionner en priorité les produits sous 10 jours de stock."
    if any(w in q for w in ["avis", "client", "répon", "note"]):
        pending = reviews[(reviews["sentiment"] == "Négatif") & (~reviews["repondu"])]
        top = pending["theme"].value_counts()
        theme_txt = f" Le thème le plus fréquent est **{top.index[0]}** ({top.iloc[0]} avis)." if len(top) else ""
        return f"Vous avez **{len(pending)} avis négatifs sans réponse**.{theme_txt}\n\n➡️ Ouvrez *Analyse des avis*, activez « Sans réponse uniquement » et utilisez « Générer une réponse »."
    if any(w in q for w in ["prix", "baisse", "promo", "tarif"]):
        price = [r for r in recos if r.type == "Prix"]
        if price:
            return f"**{price[0].titre}** — {price[0].detail}"
        return "Vos ventes sont stables : je ne recommande pas de changement de prix cette semaine."
    if any(w in q for w in ["semaine", "faire", "priorit", "conseil", "quoi"]):
        return "Voici vos priorités cette semaine :\n" + "\n".join(f"{i}. **{r.titre}** — {r.detail}" for i, r in enumerate(recos, 1))
    if any(w in q for w in ["vente", "chiffre", "ca", "meilleur"]):
        last30 = sales[sales["date"] >= pd.Timestamp(data.TODAY) - pd.Timedelta(days=30)]
        best = last30.groupby("product_id")["ca"].sum().idxmax()
        name = data.PRODUCTS.set_index("product_id").loc[best, "produit"]
        return f"Sur 30 jours, votre chiffre d'affaires est de **{last30['ca'].sum():,.0f} €**. Votre meilleur produit est **{name}**.".replace(",", " ")
    return "Je peux vous aider sur : vos **ventes**, votre **stock**, vos **prix** et vos **avis clients**. Essayez « Que dois-je faire cette semaine ? »"


st.markdown("**Suggestions :**")
cols = st.columns(4)
suggestions = ["Que dois-je faire cette semaine ?", "Quels produits vont être en rupture ?", "Dois-je baisser un prix ?", "Où en sont mes avis ?"]
clicked = None
for col, text in zip(cols, suggestions):
    if col.button(text, width="stretch"):
        clicked = text

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Votre question…") or clicked
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.messages.append({"role": "assistant", "content": answer(prompt)})
    st.rerun()
