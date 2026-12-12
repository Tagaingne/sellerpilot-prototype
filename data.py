"""Données de démonstration de SellerPilot (vendeur fictif d'accessoires de téléphone).

Les données sont générées de façon déterministe (graine fixe) : chaque testeur voit
exactement les mêmes chiffres, ce qui rend les tests utilisateurs comparables.
Les fonctions « IA » (thèmes, sentiment, réponses, prévisions, assistant) sont
simulées : le prototype teste l'interface, pas les modèles.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

TODAY = date(2026, 12, 10)
SEED = 7

PRODUCTS = pd.DataFrame(
    [
        ("P01", "Coque silicone iPhone 15", "Coques", 14.90, 320, 0.55),
        ("P02", "Coque antichoc Galaxy S24", "Coques", 19.90, 45, 0.50),
        ("P03", "Verre trempé iPhone 15 (x2)", "Protection écran", 9.90, 610, 0.70),
        ("P04", "Chargeur USB-C 30 W", "Charge", 24.90, 18, 0.45),
        ("P05", "Câble USB-C tressé 2 m", "Charge", 12.90, 280, 0.60),
        ("P06", "Support voiture magnétique", "Accessoires", 21.90, 95, 0.48),
        ("P07", "Écouteurs Bluetooth Pro", "Audio", 39.90, 60, 0.40),
        ("P08", "Batterie externe 10 000 mAh", "Charge", 29.90, 12, 0.42),
    ],
    columns=["product_id", "produit", "categorie", "prix", "stock", "marge"],
)

THEMES = {
    "Livraison": (
        ["Livré en 48 h, parfait.", "Colis arrivé avant la date prévue."],
        ["Livraison avec 6 jours de retard.", "Colis arrivé abîmé, emballage déchiré."],
    ),
    "Qualité": (
        ["Très bonne finition, solide.", "Matière agréable, rien à redire."],
        ["S'est cassé au bout d'une semaine.", "Plastique de mauvaise qualité."],
    ),
    "Compatibilité": (
        ["Parfaitement adapté à mon modèle.", "Les découpes tombent pile."],
        ["Ne correspond pas à mon modèle malgré la description.", "Bouton latéral mal placé."],
    ),
    "Prix": (
        ["Excellent rapport qualité-prix.", "Moins cher qu'en boutique."],
        ["Trop cher pour ce que c'est.", "J'ai trouvé moins cher ailleurs."],
    ),
    "Service client": (
        ["Vendeur très réactif.", "Échange effectué rapidement."],
        ["Aucune réponse du vendeur à mes messages.", "Remboursement toujours pas reçu."],
    ),
    "Charge / autonomie": (
        ["Charge rapide, très efficace.", "Tient bien toute la journée."],
        ["Charge très lentement.", "Chauffe beaucoup pendant la charge."],
    ),
}

FIRST_NAMES = ["Camille", "Léa", "Hugo", "Inès", "Lucas", "Yasmine", "Nathan", "Chloé", "Moussa", "Sarah"]


@dataclass(frozen=True)
class Recommendation:
    """Action recommandée au vendeur."""

    type: str
    titre: str
    detail: str
    priorite: str  # "haute" | "moyenne" | "basse"
    product_id: str | None = None


def sales_history(days: int = 180) -> pd.DataFrame:
    """Ventes quotidiennes par produit (tendance + saisonnalité hebdomadaire + bruit)."""
    rng = np.random.default_rng(SEED)
    dates = pd.date_range(TODAY - timedelta(days=days), TODAY - timedelta(days=1), freq="D")
    base = {"P01": 9, "P02": 4, "P03": 14, "P04": 5, "P05": 7, "P06": 3, "P07": 2.5, "P08": 4}
    trend = {"P01": 0.01, "P02": -0.005, "P03": 0.004, "P04": 0.012, "P05": 0.0, "P06": -0.002, "P07": 0.006, "P08": 0.015}
    weekly = np.array([0.9, 0.95, 1.0, 1.0, 1.1, 1.35, 1.2])
    rows = []
    for pid, level in base.items():
        for i, day in enumerate(dates):
            mean = level * (1 + trend[pid] * i / 10) * weekly[day.dayofweek]
            if day.month == 11 and 24 <= day.day <= 30:  # Black Friday
                mean *= 2.2
            rows.append((day, pid, int(rng.poisson(max(mean, 0.1)))))
    sales = pd.DataFrame(rows, columns=["date", "product_id", "quantite"])
    sales = sales.merge(PRODUCTS[["product_id", "prix"]], on="product_id")
    sales["ca"] = sales["quantite"] * sales["prix"]
    return sales.drop(columns="prix")


def reviews(n: int = 140) -> pd.DataFrame:
    """Avis clients avec thème, sentiment et note (résultat simulé de l'analyse IA)."""
    rng = np.random.default_rng(SEED + 1)
    theme_weights = {"P02": "Compatibilité", "P04": "Charge / autonomie", "P08": "Charge / autonomie"}
    rows = []
    for i in range(n):
        pid = rng.choice(PRODUCTS["product_id"], p=[0.2, 0.12, 0.2, 0.12, 0.12, 0.08, 0.06, 0.1])
        negative_rate = 0.55 if pid in {"P02", "P04", "P08"} else 0.2
        negative = rng.random() < negative_rate
        if pid in theme_weights and negative and rng.random() < 0.6:
            theme = theme_weights[pid]
        else:
            theme = rng.choice(list(THEMES))
        text = rng.choice(THEMES[theme][1 if negative else 0])
        rating = int(rng.choice([1, 2]) if negative else rng.choice([4, 5, 5]))
        if not negative and rng.random() < 0.1:
            rating = 3
        rows.append(
            {
                "review_id": f"A{i + 1:03d}",
                "date": pd.Timestamp(TODAY - timedelta(days=int(rng.integers(0, 60)))),
                "product_id": pid,
                "client": f"{rng.choice(FIRST_NAMES)} {chr(65 + int(rng.integers(0, 26)))}.",
                "note": rating,
                "texte": text,
                "theme": theme,
                "sentiment": "Négatif" if rating <= 2 else ("Neutre" if rating == 3 else "Positif"),
                "repondu": bool(rng.random() < 0.3) if rating > 2 else bool(rng.random() < 0.1),
            }
        )
    df = pd.DataFrame(rows).merge(PRODUCTS[["product_id", "produit"]], on="product_id")
    return df.sort_values("date", ascending=False).reset_index(drop=True)


SPECIFIC_REPLIES = {  # V2 : la réponse reprend le problème précis cité par le client
    "Livraison avec 6 jours de retard.": "nous sommes désolés pour ces 6 jours de retard. Nous avons signalé le problème au transporteur et vous offrons les frais de port de votre prochaine commande.",
    "Colis arrivé abîmé, emballage déchiré.": "nous sommes désolés que votre colis soit arrivé abîmé. Nous vous envoyons un produit de remplacement dès réception d'une photo du colis.",
    "S'est cassé au bout d'une semaine.": "nous sommes navrés que le produit se soit cassé au bout d'une semaine. Il est couvert par notre garantie : nous vous l'échangeons gratuitement.",
    "Plastique de mauvaise qualité.": "merci pour ce retour sur la qualité du plastique. Nous vous proposons un remboursement ou un échange contre notre modèle renforcé.",
    "Ne correspond pas à mon modèle malgré la description.": "nous sommes désolés que le produit ne corresponde pas à votre modèle. Nous vous l'échangeons contre le bon modèle, frais de retour offerts, et nous corrigeons la description.",
    "Bouton latéral mal placé.": "désolés pour ce bouton latéral mal placé : il s'agit sans doute d'une autre version de votre téléphone. Nous vous proposons un échange contre la bonne référence.",
    "Trop cher pour ce que c'est.": "merci pour votre retour sur le prix. Voici un code de réduction de 10 % pour votre prochaine commande : MERCI10.",
    "J'ai trouvé moins cher ailleurs.": "merci de nous l'avoir signalé. Envoyez-nous le lien de l'offre : nous vous remboursons la différence.",
    "Aucune réponse du vendeur à mes messages.": "toutes nos excuses pour notre silence. Votre demande est désormais prioritaire : nous vous répondons aujourd'hui même.",
    "Remboursement toujours pas reçu.": "toutes nos excuses pour ce retard de remboursement. Nous l'avons relancé aujourd'hui : vous le recevrez sous 3 à 5 jours ouvrés.",
    "Charge très lentement.": "désolés pour cette charge lente. Vérifiez que vous utilisez bien l'adaptateur fourni ; si le problème continue, nous vous échangeons le produit.",
    "Chauffe beaucoup pendant la charge.": "merci de nous avoir alertés : un produit qui chauffe ne doit plus être utilisé. Nous vous le remboursons ou vous l'échangeons immédiatement.",
}


def suggested_reply(review: pd.Series) -> str:
    """Réponse suggérée (simulation de la génération par IA), adaptée au problème cité."""
    name = str(review["client"]).split()[0]
    if review["sentiment"] != "Négatif":
        return f"Bonjour {name}, merci beaucoup pour votre avis ! Ravis que « {review['produit']} » vous plaise. À bientôt !"
    specific = SPECIFIC_REPLIES.get(str(review["texte"]), "nous sommes désolés pour ce désagrément et allons trouver une solution.")
    return (
        f"Bonjour {name}, {specific} "
        "Pour cela, écrivez-nous via la messagerie de la plateforme avec votre numéro de commande. Merci de votre patience."
    )


def fr(value: float, digits: int = 1) -> str:
    """Nombre à la française (virgule décimale)."""
    return f"{value:.{digits}f}".replace(".", ",")


def top_negative_theme(reviews_df: pd.DataFrame) -> tuple[str, int]:
    """Thème le plus cité dans les avis négatifs (V2 : mis en avant sur la page Avis)."""
    counts = reviews_df[reviews_df["sentiment"] == "Négatif"]["theme"].value_counts()
    return (str(counts.index[0]), int(counts.iloc[0])) if len(counts) else ("—", 0)


def order_quantity(row: pd.Series) -> int:
    """Quantité à commander pour couvrir 30 jours."""
    return max(0, int(np.ceil(row["ventes_jour_prevues"] * 30 - row["stock"])))


def forecast(sales: pd.DataFrame, product_id: str, horizon: int = 30) -> pd.DataFrame:
    """Prévision simple : moyenne des 4 dernières semaines × profil hebdomadaire, avec intervalle."""
    history = sales[sales["product_id"] == product_id].set_index("date")["quantite"]
    recent = history.iloc[-28:]
    profile = recent.groupby(recent.index.dayofweek).mean()
    level = recent.mean()
    profile = profile / profile.mean() if level > 0 else profile * 0 + 1
    dates = pd.date_range(TODAY, periods=horizon, freq="D")
    values = np.array([level * profile.get(d.dayofweek, 1.0) for d in dates])
    spread = 1.28 * recent.std() / np.sqrt(4)
    return pd.DataFrame(
        {"date": dates, "prevision": values.round(1), "bas": np.clip(values - spread, 0, None).round(1), "haut": (values + spread).round(1)}
    )


def stock_status(sales: pd.DataFrame) -> pd.DataFrame:
    """Jours de stock restants d'après la prévision."""
    rows = []
    for _, product in PRODUCTS.iterrows():
        daily = forecast(sales, product["product_id"])["prevision"].mean()
        days = product["stock"] / daily if daily > 0 else float("inf")
        rows.append({**product.to_dict(), "ventes_jour_prevues": round(daily, 1), "jours_de_stock": round(days, 1)})
    return pd.DataFrame(rows)


def recommendations(sales: pd.DataFrame, reviews_df: pd.DataFrame) -> list[Recommendation]:
    """Règles simples qui simulent l'assistant de recommandation."""
    recos: list[Recommendation] = []
    for _, row in stock_status(sales).sort_values("jours_de_stock").iterrows():
        if row["jours_de_stock"] < 10:
            qty = order_quantity(row)
            recos.append(Recommendation("Stock", f"Réapprovisionner « {row['produit']} »", f"Rupture prévue dans {fr(row['jours_de_stock'])} jours. Commander {qty} unités pour couvrir 30 jours.", "haute", row["product_id"]))
    pending = reviews_df[(reviews_df["sentiment"] == "Négatif") & (~reviews_df["repondu"])]
    if len(pending):
        theme, count = top_negative_theme(reviews_df)
        recos.append(Recommendation("Avis", f"Répondre à {len(pending)} avis négatifs", f"Problème n° 1 : « {theme} » ({count} avis négatifs). Des réponses adaptées sont déjà préparées.", "haute"))
    neg = reviews_df[reviews_df["sentiment"] == "Négatif"].groupby(["produit", "theme"]).size().sort_values(ascending=False)
    if len(neg):
        (prod, theme), count = neg.index[0], int(neg.iloc[0])
        recos.append(Recommendation("Produit", f"Corriger la fiche « {prod} »", f"{count} avis négatifs portent sur « {theme} ». Préciser les modèles compatibles dans la description.", "moyenne"))
    last7 = sales[sales["date"] >= pd.Timestamp(TODAY - timedelta(days=7))].groupby("product_id")["quantite"].sum()
    prev7 = sales[(sales["date"] < pd.Timestamp(TODAY - timedelta(days=7))) & (sales["date"] >= pd.Timestamp(TODAY - timedelta(days=14)))].groupby("product_id")["quantite"].sum()
    change = ((last7 - prev7) / prev7.replace(0, np.nan)).dropna().sort_values()
    if len(change) and change.iloc[0] < -0.15:
        pid = change.index[0]
        name = PRODUCTS.set_index("product_id").loc[pid, "produit"]
        recos.append(Recommendation("Prix", f"Tester une baisse de prix sur « {name} »", f"Ventes en baisse de {abs(change.iloc[0]):.0%} sur 7 jours. Essayer -5 % pendant une semaine.", "basse", pid))
    return recos
