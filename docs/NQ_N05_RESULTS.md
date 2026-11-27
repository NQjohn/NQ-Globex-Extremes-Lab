# NQ N05 — dispersion conditionnelle doublement préquentielle

Recherche exploratoire2017–2024 réutilisée ; aucun test indépendant, aucune production. Deux nouvelles variantes distinctes, deux replays de contrôle non comptés comme essais nouveaux ; cumul24comparaisons de niveaux.

## Hypothèse et protocole

[Gel N05](NQ_N05_PROTOCOL.md). Centres bruts C/logR N04 conservés exactement. Une ridge régularisée de log-erreur absolue préquentielle prédit deux échelles positives ; chaque résidu historique reste divisé par l’échelle connue à SA publication, puis multiplié par l’échelle courante. Les252dates/poids du contrôle restent identiques. Aucun normalisateur réajusté rétrospectivement.
Même11variables, mêmes contrats/ancres/disponibilités, mêmes séances, cible HOD/LOD Globex complète aux deux horaires indépendants18h/00h NY. Deux zones fixes±20, tick0,25, R>0 et H>=L. Aucun GC/Kestrel, aucune activation. Test désigné2025+ fermé.
La sélection2021–2023 porte explicitement sur le conjoint DE PRIX complet, pas sur le strict anticipé ; égalité contrôle prioritaire, gel avant agrégation2024 déjà consulté. Les anticipations strictes et contacts futurs restent séparés, sans crédit prédictif pour un extrême déjà réalisé.

## Diagnostic préalable — aucune sélection de séances

Sur749cibles connues prévues2021–2023 à18h, C/D MAE passe de0,247 à0,407 entre quartiles extrêmes de RV connue (187/188séances, ratio1,65). LogR ratio0,90 ; àminuit C/D ratio1,10. Les relations sont modestes et hétérogènes. Tous les variables/cohortes/effectifs figurent dans diagnostic.json ; bins rétrospectifs, adaptatifs sur le développement réutilisé, jamais des sous-groupes de succès sélectionnés.
Déduplication : EXP023hourly/v13 et034rectangle/v26, residual/v23(EXP031), future_transport/v34(EXP042),047biais conditionnel et051transport local LOO ont été consultés, registre jusqu’à056. N05 ajoute une échelle préquentielle historiquement archivée aux mêmes centres et résidus N04 ; il ne revendique pas d’inventer le transport. Caps/cohortes du laboratoire différents, pas de comparaison brute.

## Résultats2024 — toutes les259séances

| Heure | Variante | Joint prix, IC95 | Joint anticipé | H / L capturés | Prévisions | Contacts niveau H / L futurs |
|---|---|---:|---:|---:|---:|---:|
| 18:00 | hgb_residual_control | 9/259 (3.47% ; 1.60%–5.28%) | 9/259 (3.47%) | 43 / 40 | 259/259 | 161 / 136 |
| 18:00 | conditional_scale (retenu) | 3/259 (1.16% ; 0.00%–2.35%) | 3/259 (1.16%) | 36 / 29 | 259/259 | 158 / 124 |
| 00:00 | hgb_residual_control (retenu) | 11/259 (4.25% ; 1.92%–6.82%) | 5/259 (1.93%) | 59 / 63 | 258/259 | 133 / 141 |
| 00:00 | conditional_scale | 18/259 (6.95% ; 4.62%–9.20%) | 10/259 (3.86%) | 61 / 67 | 258/259 | 137 / 147 |

2024 contient247cibles connues et12inconnues ; inconnues et abstentions échouent au taux global. Les contacts sont compatibles avec les OHLC5min strictement après la bougie frontière, pas un chemin exact de transactions.

## Géométrie, fréquence et distribution

| Heure / variante | Validation prix /775 | Conditionnel prix / strict | Fréquence | Repli identité / activation | C MAE / médiane | R MAE / médiane | Energy score |
|---|---:|---:|---:|---:|---:|---:|---:|
| 18:00/hgb_residual_control | 30/775 | 3.47% / 3.47% | 100.00% | 0 / 0 | 99.36 / 68.50 | 130.65 / 87.00 | 0.382632 (n=247) |
| 18:00/conditional_scale | 31/775 | 1.16% / 1.16% | 100.00% | 0 / 259 | 101.38 / 67.75 | 119.72 / 83.75 | 0.384594 (n=247) |
| 00:00/hgb_residual_control | 46/775 | 4.26% / 1.94% | 99.61% | 0 / 0 | 91.31 / 76.50 | 114.44 / 83.75 | 0.351303 (n=247) |
| 00:00/conditional_scale | 38/775 | 6.98% / 3.88% | 99.61% | 1 / 258 | 86.21 / 70.00 | 115.22 / 86.75 | 0.352318 (n=247) |

C/R en points sur les cibles connues avec prévision ; energy score sans dimension sur (C/D,logR) après projection physique, plus bas préférable. Un meilleur score de distribution ne remplace pas une meilleure couverture des zones fixes. Aucune concentration interne n’est présentée comme une probabilité calibrée.

## Contrastes appariés2024

- 18:00/conditional_minus_N04, price : -6cas/259, -2.32pp, IC95[-4.17;-0.42].
- 18:00/conditional_minus_N04, strict : -6cas/259, -2.32pp, IC95[-4.17;-0.42].
- 18:00/conditional_minus_N04, energy : delta+0.001962, IC95[-0.001725;+0.005080], n=247cibles connues communes.
- 18:00/conditional_minus_N03path, price : -8cas/259, -3.09pp, IC95[-5.77;-0.40].
- 18:00/conditional_minus_N03path, strict : -8cas/259, -3.09pp, IC95[-5.77;-0.40].
- 00:00/conditional_minus_N04, price : +7cas/259, +2.70pp, IC95[+0.00;+5.38].
- 00:00/conditional_minus_N04, strict : +5cas/259, +1.93pp, IC95[-0.39;+4.15].
- 00:00/conditional_minus_N04, energy : delta+0.001015, IC95[-0.001708;+0.004026], n=247cibles connues communes.
- 00:00/conditional_minus_N03path, price : +10cas/259, +3.86pp, IC95[+1.52;+6.25].
- 00:00/conditional_minus_N03path, strict : +6cas/259, +2.32pp, IC95[+0.00;+4.53].

IC descriptifs circulaires4semaines,2000réplicats,seed26011, sans correction de multiplicité ou réutilisation. Aucun retrait des séances difficiles.

## Audit indépendant et limites

Toutes les lignes du contrôle reproduisent N04, prévisions brutes et supports appariés identiques. Reconstruction indépendante des échelles par moindres carrés augmentés (et non les équations normales du modèle) : erreur maximale1.06e-14. Les erreurs standardisées archivées sont exactement erreur/échelle historique. Les horodatages des deux étages précèdent leur publication ; labels des supports clôturés avant utilisation.
Le repli copie N04 tant qu’une échelle historique manque dans le support252courant. Il conserve fréquence et dénominateur ; il n’est pas un gain nouveau. Les effectifs par cohorte, activations des gardes fixes0,05/2, et repli figurent dans les agrégats et journaux privés.
1977cibles connues sur2065séances prévues.70exceptions calendaires non certifiées,19séances à slots manquants, trois barres pré18h atypiques, réception réelle non mesurée, périmètre d’intégrité du holdout à préciser. Aucun prix2025+ décodé. La dispersion n’ajoute aucune information nouvelle et suppose une forme standardisée relativement stable ; dépendance/asymétrie conditionnelle complète non modélisée. Les résidus signés ne sont pas recentrés : leurs échelles peuvent donc aussi modifier la moyenne des scénarios si leur biais est non nul. Le centre brut N04 reste fixe ; ce contraste n’isole pas uniquement une variance à moyenne de distribution imposée constante.
28tests N01–N05/C01 passent ; contrôle projet reproductible. Les cinq écarts R15 historiques persistent. Empreintes R2/alertes identiques, aucune production. C01 reste un diagnostic non exploitable ; aucun nouveau seuil de confiance.

## Prochaine hypothèse à auditer

Si aucun gain robuste n’apparaît, dédupliquer puis geler une petite famille d’information sur plusieurs séances clôturées : D5/D20, amplitude précédente/D20, sommes des close-open de5 et20séances normalisées parD20. Chaque close-open doit appartenir à son propre contrat ; aucun prix soustrait à travers un rollover brut. Cette piste est distincte de la dispersion N05 et ne sera pas combinée rétrospectivement pour choisir le meilleur score. Aucun réglage supplémentaire de N05.

## Utilité temporelle et fidélité à la cible

[Clarification des métriques](NQ_METRIC_CLARIFICATION_2026-11-26.md) : N01–N04 ont sélectionné sur strict_joint, contrainte temporelle supplémentaire au cahier des charges. Leurs choix restent figés. N05 a gelé le prix complet comme primaire avant ses scores ; aucune re-sélection des lots antérieurs.

| Heure / règle | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans extrême passé |
|---|---:|---:|---:|---:|
| 18:00/hgb_residual_control | 9 | 9 | 0 | 0 |
| 18:00/conditional_scale | 3 | 3 | 0 | 0 |
| 00:00/hgb_residual_control | 11 | 5 | 6 | 0 |
| 00:00/conditional_scale | 18 | 10 | 8 | 0 |

Ces trois catégories temporelles décomposent exactement les succès de prix. Un extrême déjà formé n’est pas une anticipation de son prix. Les contacts ci-dessous concernent les niveaux diagnostiques disponibles, même si la prévision est en abstention.

| Heure / règle / côté | Niveau compatible avant publication | Avant ET retouche stricte après | Avant, sans retouche stricte observée | Dont aucune compatibilité ultérieure, frontière comprise, séance certifiable | Zone avant ET après |
|---|---:|---:|---:|---:|---:|
| 18:00/hgb_residual_control/H | 0 | 0 | 0 | 0 | 0 |
| 18:00/hgb_residual_control/L | 0 | 0 | 0 | 0 | 0 |
| 18:00/conditional_scale/H | 0 | 0 | 0 | 0 | 0 |
| 18:00/conditional_scale/L | 0 | 0 | 0 | 0 | 0 |
| 00:00/hgb_residual_control/H | 1 | 0 | 1 | 1 | 78 |
| 00:00/hgb_residual_control/L | 0 | 0 | 0 | 0 | 100 |
| 00:00/conditional_scale/H | 3 | 0 | 3 | 3 | 91 |
| 00:00/conditional_scale/L | 0 | 0 | 0 | 0 | 96 |

| Heure / règle | Zones déjà visitées H / L | Dont retouchées strictement après H / L | Sans compatibilité ultérieure, frontière comprise, séance certifiable H / L |
|---|---:|---:|---:|
| 18:00/hgb_residual_control | 0 / 0 | 0 / 0 | 0 / 0 |
| 18:00/conditional_scale | 0 / 0 | 0 / 0 | 0 / 0 |
| 00:00/hgb_residual_control | 97 / 135 | 78 / 100 | 18 / 31 |
| 00:00/conditional_scale | 111 / 127 | 91 / 96 | 19 / 29 |

OHLC5min compatibles seulement, pas de preuve de transaction au prix exact. La retouche stricte exclut la bougie de publication ; les cas dont seule cette bougie est compatible restent ambigus, détaillés dans timing_audit.json. Une absence de retouche n’est certifiée ici que sur une séance à cible connue et sans compatibilité dans la frontière. Les absences de contact sur données incomplètes ne deviennent pas des preuves de non-retour.

## Conclusion du contraste gelé

- 18:00 : nouvelle dispersion moins N04 = -6capture(s) de prix/259, -2.32pp, IC95[-4.17;-0.42] ; delta energy+0.001962. Choix pré2024 : conditional_scale.
- 00:00 : nouvelle dispersion moins N04 = +7capture(s) de prix/259, +2.70pp, IC95[+0.00;+5.38] ; delta energy+0.001015. Choix pré2024 : hgb_residual_control.

Le résultat favorable de18/259 àminuit est celui d’une variante NON retenue sur2021–2023 ; il ne remplace pas après coup le contrôle choisi. Son IC apparié de prix face à N04 touche zéro. À18h, la règle retenue perd6cas (IC descriptif entièrement négatif). Les energy scores moyens sont légèrement moins bons aux deux horaires, avec incertitude comprenant zéro. Aucune garde d’échelle0,05/2 n’est activée en2024 ; la dispersion est active pour toutes les prévisions émises (259à18h,258àminuit). Le seul mode identité2024 àminuit correspond à l’abstention héritée de N04, pas à une séance exclue. Le diagnostic d’hétéroscédasticité ne démontre donc pas une amélioration exploitable de cette transformation.

La cible50% conjointe complète n’est pas démontrée. Aucune masse de scénarios ou score C01 n’est promu en confiance live ; la calibration ancienne ne valide pas de nouveaux niveaux N05. Famille close sans retune, aucun indicateur activé.
