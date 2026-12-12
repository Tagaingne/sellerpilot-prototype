# Parcours utilisateur (user flow) — vendeur SellerPilot

Persona : **Karim, 34 ans**, vend des accessoires de téléphone sur Cdiscount et Amazon,
seul, 1 h par jour pour gérer sa boutique. Objectif : savoir en 2 minutes ce qu'il doit
faire aujourd'hui.

## Vue d'ensemble

```mermaid
flowchart TD
    A([Connexion]) --> B[🏠 Tableau de bord<br/>CA · unités · note · avis sans réponse]
    B --> C{Actions prioritaires}
    C -->|Avis négatifs à traiter| D
    C -->|Rupture prévue| G
    C -->|Prix / ventes en baisse| J
    B -->|Menu| D & G & J

    subgraph F1 [Fonction 1 — Analyse des avis]
        D[💬 Analyse des avis<br/>thèmes · sentiment · filtres] --> E[Filtrer : produit, sentiment,<br/>« sans réponse uniquement »]
        E --> E2[Ouvrir un avis]
        E2 --> E3[✨ Générer une réponse]
        E3 --> E4[Modifier le texte]
        E4 --> E5[Envoyer] --> E6([Avis marqué « Répondu »])
    end

    subgraph F2 [Fonction 2 — Prévision des ventes]
        G[📈 Prévision des ventes] --> H[Choisir un produit]
        H --> H2[Courbe réelle + prévision 30 j<br/>+ intervalle]
        H2 --> H3{Couverture < 10 j ?}
        H3 -->|Oui| H4[Alerte + quantité à commander]
        H3 -->|Non| H5([Stock OK])
    end

    subgraph F3 [Fonction 3 — Assistant]
        J[🤖 Assistant] --> K[Question suggérée<br/>ou question libre]
        K --> L[Réponse + action recommandée]
        L -->|lien vers| D
        L -->|lien vers| G
    end
```

## Détail par fonction

| Fonction | Point d'entrée | Étapes | Résultat attendu |
|---|---|---|---|
| Analyse des avis | Tableau de bord → « Répondre à N avis négatifs » → *Voir* | filtrer → ouvrir → générer → modifier → envoyer | réponse envoyée, compteur « sans réponse » diminué |
| Prévision des ventes | Tableau de bord → « Réapprovisionner … » → *Voir* | choisir le produit → lire la courbe → lire l'alerte | quantité à commander connue |
| Assistant | Menu → Assistant | cliquer une suggestion ou taper une question | liste d'actions de la semaine |
