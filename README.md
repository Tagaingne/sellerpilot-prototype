# SellerPilot — prototype de l'interface vendeur

Prototype fonctionnel (MVP Streamlit) de **SellerPilot**, SaaS pour vendeurs
indépendants des marketplaces. Rattrapage MD5 — module **C2 Prototypage**.

| Page | Fonction de l'offre |
|---|---|
| 🏠 Tableau de bord | KPIs, ventes, actions prioritaires |
| 💬 Analyse des avis | thèmes, sentiment, réponses suggérées par l'IA |
| 📈 Prévision des ventes | prévision 30 jours, alerte de rupture |
| 🤖 Assistant | recommandations (prix, stock, avis) |

Les données (vendeur fictif « Accessoires Mobile Pro ») et les sorties « IA » sont
**simulées** et déterministes : le prototype teste l'interface, pas les modèles.

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Mettre en ligne (lien à rendre)

1. Pousser ce dossier sur un dépôt GitHub **public**.
2. Aller sur https://share.streamlit.io → *Create app* → choisir le dépôt, la branche
   `main` et le fichier `app.py` → *Deploy*.
3. Copier l'URL `https://….streamlit.app` dans le rapport.

## Documents
- [`docs/user_flow.md`](docs/user_flow.md) : parcours utilisateur des 3 fonctions
- [`docs/protocole_tests.md`](docs/protocole_tests.md) : scénario, tâches, critères de réussite
- [`docs/grille_resultats.csv`](docs/grille_resultats.csv) : grille à remplir pendant les tests
