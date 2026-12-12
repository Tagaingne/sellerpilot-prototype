"""SellerPilot — prototype de l'interface vendeur (module C2 Prototypage).

Lancement :  streamlit run app.py
"""

import streamlit as st

import data

st.set_page_config(page_title="SellerPilot", page_icon="🧭", layout="wide")


@st.cache_data
def _load() -> tuple:
    return data.sales_history(), data.reviews()


if "sales" not in st.session_state:
    sales, reviews = _load()
    st.session_state.sales = sales
    st.session_state.reviews = reviews.copy()
    st.session_state.messages = []

with st.sidebar:
    st.markdown("### 🧭 SellerPilot")
    st.caption("Boutique : **Accessoires Mobile Pro**\n\nMarketplace : Cdiscount · Amazon")

pages = st.navigation(
    {
        "": [st.Page("pages/tableau_de_bord.py", title="Tableau de bord", icon="🏠", default=True)],
        "Fonctions IA": [
            st.Page("pages/avis.py", title="Analyse des avis", icon="💬"),
            st.Page("pages/previsions.py", title="Prévision des ventes", icon="📈"),
            st.Page("pages/assistant.py", title="Assistant", icon="🤖"),
        ],
    }
)
pages.run()
