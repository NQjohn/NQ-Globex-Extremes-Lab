# Sequential future-block transitions — v49

26 novembre 2026. 3 méthodes figées avant scores, 6 évaluations, gel e3c9869a4e050ce2994ef9b01645f0a3c357208a.
Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.
W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.
Même validation déjà consultée : résultats exploratoires, aucune activation en production.

| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |
|---|---|---:|---:|---:|---:|---|---|
| path_baseline__fixed_path_context | W1 | 1545/1551 | 38.17 | 45.91 | 18.76 | [15.54; 22.11] | +0.77 [-0.58; +2.26] |
| path_baseline__fixed_path_context | W2 | 1545/1551 | 21.86 | 32.24 | 4.90 | [3.80; 6.06] | -0.26 [-1.61; +1.16] |
| path_independent__fixed_path_context | W1 | 1545/1551 | 33.59 | 41.78 | 15.22 | [12.25; 18.18] | -2.77 [-4.77; -0.77] |
| path_independent__fixed_path_context | W2 | 1545/1551 | 20.63 | 29.34 | 4.45 | [3.42; 5.48] | -0.71 [-2.00; +0.58] |
| path_markov__fixed_path_context | W1 | 1545/1551 | 35.14 | 43.65 | 16.70 | [13.67; 19.80] | -1.29 [-3.16; +0.58] |
| path_markov__fixed_path_context | W2 | 1545/1551 | 21.02 | 30.30 | 4.45 | [3.35; 5.67] | -0.71 [-2.00; +0.58] |

## Comparaison aux références précédentes

| Méthode | Cap | Référence | Δ joint pp | IC95 pp |
|---|---|---|---:|---|
| path_baseline__fixed_path_context | W1 | EXP-20261125-022/smooth_scott__deviations | +0.00 | [+0.00; +0.00] |
| path_baseline__fixed_path_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.29 | [-2.71; +0.13] |
| path_independent__fixed_path_context | W1 | EXP-20261125-022/smooth_scott__deviations | -3.55 | [-5.74; -1.48] |
| path_independent__fixed_path_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.74 | [-3.09; -0.32] |
| path_markov__fixed_path_context | W1 | EXP-20261125-022/smooth_scott__deviations | -2.06 | [-4.00; -0.19] |
| path_markov__fixed_path_context | W2 | EXP-20261126-054/residual_curve_values__fixed_curve_context | -1.74 | [-3.29; -0.26] |

## W1 — path_baseline__fixed_path_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 50.78 |
| 2020 | 259 | 19.69 |
| 2021 | 259 | 15.83 |
| 2022 | 258 | 4.65 |
| 2023 | 258 | 15.12 |
| 2024 | 259 | 6.56 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 50.00 %.
- État 1 : 353 séances, joint 24.36 %.
- État 2 : 240 séances, joint 16.25 %.
- État 3 : 929 séances, joint 17.55 %.

Extrêmes futurs seuls : 10.57 % (diagnostic distinct).

## W2 — path_baseline__fixed_path_context (choix exploratoire global)

| Année | Séances | Joint % |
|---|---:|---:|
| 2019 | 258 | 9.69 |
| 2020 | 259 | 5.02 |
| 2021 | 259 | 3.09 |
| 2022 | 258 | 1.16 |
| 2023 | 258 | 6.98 |
| 2024 | 259 | 3.47 |

États réalisés, diagnostic après clôture :
- État 0 : 6 séances, joint 16.67 %.
- État 1 : 353 séances, joint 7.65 %.
- État 2 : 240 séances, joint 5.83 %.
- État 3 : 929 séances, joint 3.66 %.

Extrêmes futurs seuls : 2.19 % (diagnostic distinct).

## Décision et limites

30 % observés : non.
Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.
Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.
Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.
Audit : 9306 lignes et 9270 prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.

## Matched dependence comparison

The primary contrast is Markov minus independent transitions from the same closed donor library.
Each empirical block keeps opening jump, signed body, upper and lower excursions paired. No price is interpolated during a calendar pause.
Conditional state is the previous block body and range. Signature pairs retain both clocks, durations and reopening gaps.
The fixed512 scenarios are model predictions, never additional observed sessions. Common uniforms, canonical donor order and exact boundary ties constrain simulation artifacts.
The source window is last504closed sessions before quality checks, without backfilling rejected dates. This differs from baseline022 training admission.
Current future completeness never gates a forecast. Unsupported calendars, missing initial context or numerical failures copy the original022 publication.
If numerical fallback counts differ between methods, the contrast includes that fallback effect; it is not evidence solely about fully active Markov paths.
All1551sessions remain, including original missing forecasts and unknown targets as failures. W1 priority does not suppress W2.

| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |
|---|---|---:|---:|---:|---|
| independent vs baseline | W1 | 93 / 148 | 1313 | -3.5461 | [-5.7382; -1.4829] |
| markov vs independent | W1 | 80 / 57 | 1255 | +1.4829 | [+0.1289; +2.9658] |
| markov vs baseline | W1 | 83 / 115 | 1237 | -2.0632 | [-3.9974; -0.1934] |
| independent vs baseline | W2 | 57 / 64 | 1441 | -0.4513 | [-1.8698; +0.8382] |
| markov vs independent | W2 | 42 / 42 | 1385 | +0.0000 | [-1.0961; +1.0961] |
| markov vs baseline | W2 | 49 / 56 | 1427 | -0.4513 | [-1.6779; +0.8382] |

## Causal fallback diagnostics

```json
[
  {
    "method": "independent",
    "width_model": "W1",
    "published": 1545,
    "active": 1464,
    "reasons": {
      "insufficient_transition_support": 81
    }
  },
  {
    "method": "markov",
    "width_model": "W1",
    "published": 1545,
    "active": 1464,
    "reasons": {
      "insufficient_transition_support": 81
    }
  },
  {
    "method": "independent",
    "width_model": "W2",
    "published": 1545,
    "active": 1464,
    "reasons": {
      "insufficient_transition_support": 81
    }
  },
  {
    "method": "markov",
    "width_model": "W2",
    "published": 1545,
    "active": 1464,
    "reasons": {
      "insufficient_transition_support": 81
    }
  }
]
```

## Annual coverage on all eligible sessions

| Cap | Year | Method | Sessions | Joint % |
|---|---|---|---:|---:|
| W1 | 2019 | baseline | 258 | 50.7752 |
| W1 | 2019 | independent | 258 | 41.0853 |
| W1 | 2019 | markov | 258 | 47.2868 |
| W1 | 2020 | baseline | 259 | 19.6911 |
| W1 | 2020 | independent | 259 | 18.9189 |
| W1 | 2020 | markov | 259 | 20.4633 |
| W1 | 2021 | baseline | 259 | 15.8301 |
| W1 | 2021 | independent | 259 | 9.2664 |
| W1 | 2021 | markov | 259 | 9.6525 |
| W1 | 2022 | baseline | 258 | 4.6512 |
| W1 | 2022 | independent | 258 | 6.2016 |
| W1 | 2022 | markov | 258 | 6.2016 |
| W1 | 2023 | baseline | 258 | 15.1163 |
| W1 | 2023 | independent | 258 | 10.4651 |
| W1 | 2023 | markov | 258 | 11.6279 |
| W1 | 2024 | baseline | 259 | 6.5637 |
| W1 | 2024 | independent | 259 | 5.4054 |
| W1 | 2024 | markov | 259 | 5.0193 |
| W2 | 2019 | baseline | 258 | 9.6899 |
| W2 | 2019 | independent | 258 | 9.3023 |
| W2 | 2019 | markov | 258 | 10.4651 |
| W2 | 2020 | baseline | 259 | 5.0193 |
| W2 | 2020 | independent | 259 | 5.4054 |
| W2 | 2020 | markov | 259 | 3.4749 |
| W2 | 2021 | baseline | 259 | 3.0888 |
| W2 | 2021 | independent | 259 | 2.7027 |
| W2 | 2021 | markov | 259 | 2.7027 |
| W2 | 2022 | baseline | 258 | 1.1628 |
| W2 | 2022 | independent | 258 | 2.7132 |
| W2 | 2022 | markov | 258 | 2.3256 |
| W2 | 2023 | baseline | 258 | 6.9767 |
| W2 | 2023 | independent | 258 | 2.7132 |
| W2 | 2023 | markov | 258 | 4.6512 |
| W2 | 2024 | baseline | 259 | 3.4749 |
| W2 | 2024 | independent | 259 | 3.8610 |
| W2 | 2024 | markov | 259 | 3.0888 |

## Limits

The two-coordinate Markov state can omit persistent regimes and accumulate errors through artificial recombination.
Finite512 simulation and Scott smoothing remain approximations. Scenario masses are not calibrated success probabilities.
Blocks from a session are dependent, not independent days. Exact signature counts refer to distinct donor sessions.
Repeated validation and unadjusted intervals do not provide independent confirmation. Calendar, ATR, vintage and receipt limitations remain.
No state, K, seed, path-budget, signature, kernel or cap grid follows a negative result in this branch.
FinalNQ2025+closed, W1/W2 unchanged, no production activation.
