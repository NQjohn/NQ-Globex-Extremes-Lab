# NQ C01 — confiance candidate, fiabilité et fréquence

Diagnostic sur prévisions archivées réellement calculées chronologiquement. Niveaux inchangés. 2017–2024 réutilisé ; aucun test indépendant, aucune probabilité live certifiée, aucun seuil sélectionné ni indicateur activé.

[Protocole gelé](NQ_C01_CALIBRATION_PROTOCOL.md). Quatre séries fixes N03 path/N04 résidus ×18h/00h, sans choisir après coup. Régression logistique monotone sur concentration, uniquement sur756prévisions antérieures clôturées ; minimum252observations et10succès. Contrôle constant calculé sur le même passé. Les concentrations brutes ne sont pas des probabilités.
Cible : succès conjoint anticipé vérifié ; les cibles inconnues comptent comme non-succès vérifiés. Cela ne mesure pas l’échec physique réel de ces séances manquantes. Toutes les259séances2024 restent dans le taux global. Les niveaux diagnostiques sont séparés du statut de confiance, qui reste unverified_research.

![Courbes fiabilité et fréquence](../research/kestrel/nq_c01_20261126/reliability_frequency.png)

## Scores propres sur exactement les mêmes jours

| Série | Scores /259 | Succès scorés | Brier candidat / constant | Log-loss candidat / constant |
|---|---:|---:|---:|---:|
| nq_n03/18:00 | 259/259 | 11 | 0.04077 / 0.04074 | 0.17697 / 0.17658 |
| nq_n03/00:00 | 258/259 | 4 | 0.01541 / 0.01547 | 0.08310 / 0.08433 |
| nq_n04/18:00 | 259/259 | 9 | 0.03361 / 0.03364 | 0.15188 / 0.15238 |
| nq_n04/00:00 | 258/259 | 5 | 0.01908 / 0.01912 | 0.09715 / 0.09789 |

## Fiabilité — effectifs et incertitude

| Série | Bin candidat | n | Moyenne prédite | Succès observés | Taux et IC95 descriptif |
|---|---:|---:|---:|---:|---:|
| nq_n03/18:00 | 0%–2% | 0 | — | — | — |
| nq_n03/18:00 | 2%–5% | 259 | 4.00% | 11 | 4.25% (1.98%–6.54%) |
| nq_n03/18:00 | 5%–10% | 0 | — | — | — |
| nq_n03/18:00 | 10%–20% | 0 | — | — | — |
| nq_n03/18:00 | 20%–50% | 0 | — | — | — |
| nq_n03/18:00 | 50%–100% | 0 | — | — | — |
| nq_n03/00:00 | 0%–2% | 0 | — | — | — |
| nq_n03/00:00 | 2%–5% | 258 | 2.65% | 4 | 1.55% (0.00%–3.41%) |
| nq_n03/00:00 | 5%–10% | 0 | — | — | — |
| nq_n03/00:00 | 10%–20% | 0 | — | — | — |
| nq_n03/00:00 | 20%–50% | 0 | — | — | — |
| nq_n03/00:00 | 50%–100% | 0 | — | — | — |
| nq_n04/18:00 | 0%–2% | 0 | — | — | — |
| nq_n04/18:00 | 2%–5% | 259 | 3.25% | 9 | 3.47% (1.60%–5.28%) |
| nq_n04/18:00 | 5%–10% | 0 | — | — | — |
| nq_n04/18:00 | 10%–20% | 0 | — | — | — |
| nq_n04/18:00 | 20%–50% | 0 | — | — | — |
| nq_n04/18:00 | 50%–100% | 0 | — | — | — |
| nq_n04/00:00 | 0%–2% | 0 | — | — | — |
| nq_n04/00:00 | 2%–5% | 258 | 2.81% | 5 | 1.94% (0.76%–3.29%) |
| nq_n04/00:00 | 5%–10% | 0 | — | — | — |
| nq_n04/00:00 | 10%–20% | 0 | — | — | — |
| nq_n04/00:00 | 20%–50% | 0 | — | — | — |
| nq_n04/00:00 | 50%–100% | 0 | — | — | — |

## Fréquence et abstention — aucun seuil retenu

| Série | Seuil | Sélections | Fréquence | Succès | Conditionnel (IC95) | Global /259 | Abstentions |
|---|---:|---:|---:|---:|---:|---:|---:|
| nq_n03/18:00 | 0% | 259 | 100.00% | 11 | 4.25% (1.98%–6.54%) | 4.25% | 0 |
| nq_n03/18:00 | 2% | 259 | 100.00% | 11 | 4.25% (1.98%–6.54%) | 4.25% | 0 |
| nq_n03/18:00 | 5% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/18:00 | 10% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/18:00 | 20% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/18:00 | 50% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/00:00 | 0% | 258 | 99.61% | 4 | 1.55% (0.00%–3.41%) | 1.54% | 1 |
| nq_n03/00:00 | 2% | 258 | 99.61% | 4 | 1.55% (0.00%–3.41%) | 1.54% | 1 |
| nq_n03/00:00 | 5% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/00:00 | 10% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/00:00 | 20% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n03/00:00 | 50% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/18:00 | 0% | 259 | 100.00% | 9 | 3.47% (1.60%–5.28%) | 3.47% | 0 |
| nq_n04/18:00 | 2% | 259 | 100.00% | 9 | 3.47% (1.60%–5.28%) | 3.47% | 0 |
| nq_n04/18:00 | 5% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/18:00 | 10% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/18:00 | 20% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/18:00 | 50% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/00:00 | 0% | 258 | 99.61% | 5 | 1.94% (0.76%–3.29%) | 1.93% | 1 |
| nq_n04/00:00 | 2% | 258 | 99.61% | 5 | 1.94% (0.76%–3.29%) | 1.93% | 1 |
| nq_n04/00:00 | 5% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/00:00 | 10% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/00:00 | 20% | 0 | 0.00% | 0 | — | 0.00% | 259 |
| nq_n04/00:00 | 50% | 0 | 0.00% | 0 | — | 0.00% | 259 |

L’abstention peut modifier la précision conditionnelle, jamais transformer un non-succès en succès global. Une sélection vide n’a aucune précision définie. Les bins et seuils peu fournis restent visibles dans les tableaux. Les axes de fiabilité sont limités à20% pour rendre les faibles probabilités lisibles ; les sorties JSON conservent tous les bins.
IC descriptifs par blocs de quatre semaines de l’ensemble du calendrier2024,2000réplicats,seed26011. Pas de correction pour multiplicité/réutilisation, ni garantie prospective. Les scores propres ponctuels ne démontrent aucune amélioration statistique ou calibration individuelle. Aucun taux de50% sur sous-groupe ne remplace la cible globale.
Nombre de fits de calibration non convergés dans toute l’archive : 0. Ces cas n’émettent pas de score. Les transformations/fits n’emploient que des labels clôturés ; vérification de chaque max_label_end. Les22comparaisons de niveaux demeurent inchangées ; ce lot ajoute4séries diagnostiques et24points de seuil, sans optimisation de seuil.
Suite : aucune promotion de confiance sans validation sur un périmètre intact ou des publications prospectives archivées. Ne pas consommer le holdout pour choisir un seuil. Les deux niveaux diagnostiques quotidiens peuvent continuer à exister avec statut non validé. R2 et alertes intacts ; aucune production.

## Lecture des courbes obtenues

Tous les scores candidats2024 émis se situent dans le même bin2–5%. Aux seuils gelés0%/2%, toutes les prévisions scorées sont sélectionnées ; dès5%, aucune ne l’est. Les points de la courbe fréquence se superposent donc : ces seuils ne produisent aucun tri intermédiaire utile. Aucun seuil plus fin n’est ajouté après observation. La proximité du taux moyen avec la diagonale sur un seul bin ne prouve ni discrimination ni fiabilité individuelle.
