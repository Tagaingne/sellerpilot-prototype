# Protocole de tests utilisateurs — SellerPilot (V1)

## 1. Objectif
Vérifier qu'un vendeur indépendant comprend le tableau de bord et réussit à traiter
ses avis, anticiper une rupture et obtenir une recommandation, **sans aide**.

## 2. Participants (5 minimum)
| # | Profil | Lien avec la cible |
|---|---|---|
| P1 | […] | vend / a vendu en ligne (Vinted, Leboncoin, Amazon…) ? |
| P2 | […] | |
| P3 | […] | |
| P4 | […] | |
| P5 | […] | |

Idéalement au moins 2 personnes qui vendent réellement en ligne.

## 3. Déroulement (≈ 15 min par personne)
1. **Accueil (1 min)** : « On teste l'outil, pas vous. Pensez à voix haute. »
2. **Scénario (lu à voix haute)** :
   > « Vous êtes Karim, vous vendez des accessoires de téléphone sur Cdiscount.
   > C'est lundi matin, vous avez 10 minutes pour gérer votre boutique avant d'aller travailler. »
3. **5 tâches** (ci-dessous), sans aide. Le testeur dit « fini » quand il pense avoir réussi.
4. **Questionnaire (2 min)** : facilité de 1 à 5 par tâche + 3 questions ouvertes.
5. Pendant la séance, noter : temps, clics, hésitations, **phrases exactes** (verbatims).

Matériel : le lien du prototype, un chronomètre, la grille `grille_resultats.csv`.

## 4. Tâches et critères de réussite

| # | Tâche (consigne donnée) | Fonction | Critère de réussite | Temps cible |
|---|---|---|---|---|
| T1 | « Quel est votre chiffre d'affaires des 30 derniers jours, et est-il en hausse ou en baisse ? » | Tableau de bord | Donne le bon montant **et** le sens de l'évolution | < 30 s |
| T2 | « Trouvez le thème qui revient le plus dans les avis négatifs. » | Avis | Cite le bon thème | < 60 s |
| T3 | « Répondez à un avis négatif qui n'a pas encore de réponse. » | Avis | Réponse générée **et** envoyée (statut « Répondu ») | < 90 s |
| T4 | « Quel produit risque d'être en rupture en premier, et combien d'unités faut-il commander ? » | Prévisions | Bon produit **et** quantité | < 60 s |
| T5 | « Demandez à l'outil ce que vous devez faire en priorité cette semaine. » | Assistant | Obtient la liste des priorités | < 45 s |

Échelle de résultat : **Réussi** (seul, dans le temps) · **Réussi avec difficulté**
(hésitation > 20 s ou détour) · **Échec** (abandon ou mauvaise réponse).

## 5. Questionnaire de fin
1. Facilité de chaque tâche (1 = très difficile, 5 = très facile).
2. Qu'est-ce qui vous a le plus gêné ?
3. Qu'est-ce qui vous a été le plus utile ?
4. Utiliseriez-vous cet outil ? Pourquoi ?

## 6. Indicateurs calculés
- Taux de réussite par tâche (réussis / 5).
- Temps moyen par tâche.
- Note moyenne de facilité.
- Problèmes classés par fréquence (nombre de testeurs concernés) et gravité
  (bloquant / gênant / mineur) → choix de l'itération V2.
