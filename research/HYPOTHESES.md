# Hypothèses préenregistrées

H001 : une distribution des distances normalisées ATR surpasse la projection .5 ATR.
H002 : les six premières heures augmentent la couverture conjointe à cap identique.
H003 : le maximum de masse marginale surpasse la médiane à largeur fixée.
H004 : optimisation conjointe des zones > optimisation marginale ; à tester hors développement.
H005 : Kestrel/Josh/LIT/VWAP ajoutent une information au-delà de prix+ATR ; ablations appariées.
H006 : couverture 80% sous cap étroit peut être inaccessible ; établir Pareto sans gonfler production.
H007 : régimes et quantiles réduisent l'erreur conditionnelle ; calibration temporelle nécessaire.
H008 : ICT/liquidité sont des variables testables, aucune preuve marketing acceptée.

État initial : non testées dans ce laboratoire, sauf résultats explicitement consignés.
# Mathématiques / calendrier v8 — 25 novembre2026

- H-v8-vol : les mesuresσ20/MAD/EWMA/Parkinson/RV/GJR/HAR ajoutent de l'information.
  013 : effets petits et incertains ; pas de saut de couverture.
- H-v8-dev : écarts aux VWAP, ouverture connue et projections d'une jambe60min
  aident à prévoir les extensions. Àminuit W1 :17,99%, +0,90pp avec IC englobant0.
  Hypothèse partiellement soutenue en score ponctuel, pas confirmée statistiquement.
- H-v8-clock : un profil de variance NY apprend le temps restant et les rythmes:00/:30.
  18h W1 :11,41%contre11,09% ; le groupe ne prouve pas un effet propre des horloges.
- H-v8-cal : jours civils, semaine d'expiration standard et dates préannoncées.
  Apport limité ; années macro inconnues maintenues manquantes, pas de proxyNFP fictif.
- H-v8-scale : normaliser les cibles avec la volatilité plutôt que modifier la largeur.
  GJR à18h :11,86%meilleur observé ; aucune preuve de gain robuste ; les autres
  échelles et le modèle de minuit restent en retrait.
- H-v8-law : diffusion brownienne / mélange t4 comme distributions prédictives.
  Ne battent pas les anciens meilleurs ; hypothèses sans jumps/gaps trop restrictives.
  Le diagnosticα caractéristique n'est pas un ajustement complet de loi stable.
