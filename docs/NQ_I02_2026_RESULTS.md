# I02 — sélection temporelle,modèles figés avant2026

155séancesJan2–Aug6,5inconnues en échec. CapunHOD/unLOD,total2irrévocables ;cutoffend−60min. Cibleapprise=persistance dans±20de l’extrêmeobservé,pas une garantie d’anticipation.

Seuil choisiuniquementsur2021–2023 :0.5,jointsdes3essais{'0.5': 198, '0.65': 112, '0.8': 19},témoinmidi322. Dépassementducontrôleenvalidation :False. Coefficients/standardisations/calibrateurs gelés au1janvier202600NY,pasdelabel2026pourfit.

|Politique2026|Signaux|H|L|Joint|Union|Hstrict|Lstrict|Jointstrict|Unionstricte|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|temporal|251|85/155|88/155|43/155|130/155|4/155|6/155|0/155|10/155|
|clock12|308|98/155|111/155|62/155|147/155|7/155|6/155|0/155|13/155|

temporal:{"sessions": 155, "signals": 251, "emitted": {"H": 117, "L": 134}, "both_emitted": 104, "unknown_days": 5, "captures": {"H": 85, "L": 88, "joint": 43, "union": 130, "strict_H": 4, "strict_L": 6, "strict_joint": 0, "strict_union": 10}, "rates": {"H": 0.5483870967741935, "L": 0.567741935483871, "joint": 0.27741935483870966, "union": 0.8387096774193549, "strict_H": 0.025806451612903226, "strict_L": 0.03870967741935484, "strict_joint": 0.0, "strict_union": 0.06451612903225806}, "conditional": {"H": 0.7264957264957265, "L": 0.6567164179104478, "joint": 0.41346153846153844}, "recognized_past": 163, "boundary_captures": 0, "distance_current": {"n": 251, "quantiles0_25_50_75_90_100": [21.75, 136.5, 200.25, 283.5, 399.75, 860.75], "mean": 230.74900398406373}, "minutes_until_close": {"n": 251, "quantiles0_25_50_75_90_100": [65.0, 252.5, 420.0, 587.5, 835.0, 1240.0], "mean": 451.65338645418325}, "recognition_delay_lower": {"n": 163, "quantiles0_25_50_75_90_100": [5.0, 207.5, 370.0, 655.0, 862.0000000000002, 1250.0], "mean": 441.319018404908}, "recognition_delay_upper": {"n": 163, "quantiles0_25_50_75_90_100": [10.0, 212.5, 375.0, 660.0, 867.0000000000002, 1255.0], "mean": 446.319018404908}, "strict_lead": {"n": 10, "quantiles0_25_50_75_90_100": [25.0, 77.5, 125.0, 202.5, 258.99999999999994, 430.0], "mean": 155.0}, "errors": {"H": {"n": 117, "quantiles0_25_50_75_90_100": [0.0, 0.0, 0.0, 42.75, 138.30000000000004, 585.0], "mean": 41.7991452991453}, "L": {"n": 134, "quantiles0_25_50_75_90_100": [0.0, 0.0, 0.0, 80.5625, 300.4250000000002, 1075.75], "mean": 81.2705223880597}}}

clock12:{"sessions": 155, "signals": 308, "emitted": {"H": 154, "L": 154}, "both_emitted": 154, "unknown_days": 5, "captures": {"H": 98, "L": 111, "joint": 62, "union": 147, "strict_H": 7, "strict_L": 6, "strict_joint": 0, "strict_union": 13}, "rates": {"H": 0.632258064516129, "L": 0.7161290322580646, "joint": 0.4, "union": 0.9483870967741935, "strict_H": 0.04516129032258064, "strict_L": 0.03870967741935484, "strict_joint": 0.0, "strict_union": 0.08387096774193549}, "conditional": {"H": 0.6363636363636364, "L": 0.7207792207792207, "joint": 0.4025974025974026}, "recognized_past": 195, "boundary_captures": 1, "distance_current": {"n": 308, "quantiles0_25_50_75_90_100": [0.75, 72.0625, 189.125, 350.9375, 527.95, 1153.0], "mean": 240.70454545454547}, "minutes_until_close": {"n": 308, "quantiles0_25_50_75_90_100": [300.0, 300.0, 300.0, 300.0, 300.0, 300.0], "mean": 300.0}, "recognition_delay_lower": {"n": 195, "quantiles0_25_50_75_90_100": [5.0, 130.0, 460.0, 952.5, 1075.0, 1075.0], "mean": 519.3076923076923}, "recognition_delay_upper": {"n": 195, "quantiles0_25_50_75_90_100": [10.0, 135.0, 465.0, 957.5, 1080.0, 1080.0], "mean": 524.3076923076923}, "strict_lead": {"n": 13, "quantiles0_25_50_75_90_100": [5.0, 10.0, 95.0, 215.0, 276.00000000000006, 290.0], "mean": 121.53846153846153}, "errors": {"H": {"n": 149, "quantiles0_25_50_75_90_100": [0.0, 0.0, 0.0, 47.25, 128.4000000000001, 494.75], "mean": 38.91610738255034}, "L": {"n": 149, "quantiles0_25_50_75_90_100": [0.0, 0.0, 0.0, 28.5, 159.65000000000015, 833.25], "mean": 43.33724832214765}}}

Calibration,histoirescertifiablesseulement etpoidségalparjour :{"H": {"known_days": 150, "event_rows": 3128, "day_weighted_Brier_logloss": {"Brier": 0.1742870951137138, "baseline_Brier": 0.23717679645949785, "logloss": 0.5269751996382346, "baseline_logloss": 0.6672769016959518}}, "L": {"known_days": 150, "event_rows": 2987, "day_weighted_Brier_logloss": {"Brier": 0.17989705888648844, "baseline_Brier": 0.24641751373247392, "logloss": 0.5334328420676662, "baseline_logloss": 0.6859716595845592}}}

Temporelmoinsmidi/joint:-19/155,-12.26pp,IC[-19.35;-5.66].

Temporelmoinsmidi/union:-17/155,-10.97pp,IC[-14.19;-7.55].

Temporelmoinsmidi/strict_joint:+0/155,+0.00pp,IC[+0.00;+0.00].

Temporelmoinsmidi/strict_union:-3/155,-1.94pp,IC[-6.25;+2.67].

Lescapturescomplètespeuventêtrepassées ;lesretards/distanceetstrictes sont obligatoires. Pasdeprobabilitévalidéeparsonnom,ni50%jointannoncé. Trois seuils de développement,unseulchoisiavant2026etuncontrôlemidi autonome ;aucunseuildifférentcôté/année,pasderetuning2026. Les49variantesfixeset3politiquesI01restentarchivesdistinctes. Pasdefluxlivecertifié,deproductionoutrades.
