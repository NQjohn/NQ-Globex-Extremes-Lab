# C02 : confiance sur une capture N14 encore future

NiveauxN14 inchangés, masse de l’union de scénarios appariés dépassant le préfixe, puis un seul calibrateur logistique causal. Seuil50 % fixé avant scores, aucun meilleur seuil recherché. Cible : au moins un extrême capturé dont première occurrence strictementfuture ; ni joint complet ni simple retouche. Aucun prix2025/2026 lu.

| Cohorte | Séances | Probabilités | Publications≥50 % | Captures/toutes séances | Précision conditionnelle |
|---|---:|---:|---:|---:|---:|
| initial | 1031 | 755 | 529 | 295/1031 | 0.55765595463138 |
| validation | 775 | 775 | 0 | 0/775 | None |
| evaluation | 259 | 258 | 0 | 0/259 | None |

Brier/logloss sur mêmes prédictions éligibles et labels connus (plus petit meilleur) :

initial : p n=708, Brier=0.23763651181173862, logloss=0.6686230085551329, baseline n=708, Brier=0.2487217517795896, logloss=0.6912879556651262, score n=708, Brier=0.23637460609203434, logloss=0.6669890778931339.

validation : p n=749, Brier=0.21927210130852298, logloss=0.6303147536045691, baseline n=749, Brier=0.22403550281065854, logloss=0.6413014036294532, score n=749, Brier=0.21817142769682663, logloss=0.6269196548183578.

evaluation : p n=247, Brier=0.22066608344622957, logloss=0.6336882133329126, baseline n=247, Brier=0.21987057536868107, logloss=0.6319581179206858, score n=247, Brier=0.23453513209152305, logloss=0.6646205808931545.

2024 est réutilisé, les probabilités sont des estimations historiques non garanties. Tous les jours restent au dénominateur global ; abstentions/inconnues échouent. Les niveaux diagnostiques quotidiens demeurent ; aucune activation ni confiance live. Fiabilité par cinq classes fixes, fréquences et inconnues détaillées dans evaluation.json. Une masse de scénarios n’est pas par déclaration une probabilité. Une hausse conditionnelle ou un meilleur Brier ne démontre ni50 %global ni meilleur placement. Aucun seuil alternatif ne sera testé après ces scores.

## Limites et audit final

**Aucune publication au seuil50 % en2021–2023 ou2024.** Pas de précision conditionnelle estimable, aucune confiance individuelle exploitable démontrée. En2024,Brier0,220666 contre0,219871 pour la fréquence passée, logloss0,633688 contre0,631958 : le calibrateur ne fait pas mieux. Ne pas abaisser le seuil après lecture.

Les labels inconnus sont exclus du fit ; les probabilités sont donc apprises sur les prévisions à cibles historiquement certifiables, avec risque de représentativité/missingness. Elles ne certifient pas une probabilité physique sur les jours inconnus. La qualité finale du jour ne filtre jamais la publication ; les inconnues sont échecs au dénominateur opérationnel. Le champ historique `unknown_targets` du résumé additionne en réalité les labels inéligibles (absence de prévision OU cible inconnue), et ne doit pas être lu comme un compte pur de cibles inconnues. Décomposition exacte :

initial : {"sessions": 1031, "true_target_unknown": 63, "missing_level_forecast": 150, "fit_label_ineligible": 203, "missing_probability": 276, "probability_min": 0.2240755198156583, "probability_max": 0.8060386993374151}.

validation : {"sessions": 775, "true_target_unknown": 26, "missing_level_forecast": 0, "fit_label_ineligible": 26, "missing_probability": 0, "probability_min": 0.1835376926499185, "probability_max": 0.4769112945466466}.

evaluation : {"sessions": 259, "true_target_unknown": 12, "missing_level_forecast": 1, "fit_label_ineligible": 12, "missing_probability": 1, "probability_min": 0.3171799105757901, "probability_max": 0.4386215521848196}.

Audit :2065labels/fenêtres contrôlés,1914probabilités/replis rejoués et poisons du label courant,18fits indépendants par optimisation de vraisemblance, écart maximal1.06e-09. Le score apparié a été vérifié par union indépendante des indices de donneurs avant calibration.4tests passent,aucun repli numérique. Aucun nouveau niveau ou prix2026consulté. C02 clos sans filtre exploitable ; modèles de niveaux cumulés41inchangés.
