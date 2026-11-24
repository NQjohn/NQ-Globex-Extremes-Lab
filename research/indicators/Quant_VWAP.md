# Quant_VWAP — candidat réellement inspecté

Audit v4 : paramètres actifs relus dans 🧊 ; port des moments HLC3 et des sweeps
sur vraies barres1m, snapshots strictement fermés à18h/minuit. Aucune bougie
d'ouverture terminée utilisée à18h. Les ablations ne certifient pas une parité
numérique complète Pine/B-ADJ. Voir LAYOUT_AUDIT_V4.md.

Date : 2026-11-24. Script personnel visible : **quant-vwap**, version UI **3 · Nov 15, 01:28**
(année/fuseau de cet horodatage non explicités dans UI). Titre Pine : **Session Levels + VWAP Sweeps**,
shorttitle **quant vwap**, Pine6. Auteur non indiqué dans code lu ; propriétaire connecté
ne prouve pas auteur. Pas d'URL publique de script ; graphique initial :
https://www.tradingview.com/chart/XnoIZcf0/ . Correspondance au Quant_VWAP demandé non certifiée.

Code intégral consulté dans éditeur par contrôle Source code, sélection/copie UI légitime.
263 lignes dans l'éditeur ; aucune protection contournée. Licence non affichée : code non poussé.
Variables : somme volume, hlc3*volume, hlc3²*volume ; VWAP=sPV/sV et SD pondérée.
Reset calculé par minutes depuis 18h NY ; trou >6h réinitialise aussi le jour (risque de faux reset).
Plots : VWAP D, SD +/-1/2/3 et points de sweep. Lignes de référence : clôture à heure
paramétrée (ce n'est pas nécessairement le settlement officiel CME), open18h/minuit/08:30/09:30,
hebdomadaire/mensuel. Dépendances : OHLCV du graphique ; aucun request.security dans le code lu.
Runtime refuse TF>15m ; préconisé 1..15m. À 1h, ne pas attendre de sorties valides.

Paramètres UI observés : VWAP et +/-2SD cochés ; +/-1/3 décochés ; previous VWAP décoché ;
références/présettlement/opens décochés ; settlement17:00/custom08:30 ; fenêtres02–05/07–10/08:30–11 ;
zones volume décochées ; impulsion1.5 ATR, ATR14, lookback5, max6 ; sweeps cochés, bande2,
skip10 bougies après reset, offset labels4. Défauts du code et réglages actifs peuvent différer.

Audit statique : VWAP/SD suivent la barre live ; dots et nouvelles zones demandent
barstate.isconfirmed. Les zones sont dessinées sur l'ancienne bougie opposée après confirmation
de l'impulsion : **backpainting visuel** à ne pas traiter comme disponibilité antérieure.
Elles sont supprimées quand invalidées ; historique de dessins survivants biaisé.
Arrows/labels bougent explicitement avec prix live. Aucun futur explicite trouvé dans ce code,
mais pas de validation prospective/reload effectuée. Claim no repaint du commentaire insuffisant.
Récupération : plots CSV lorsque script visible et TF<=15m ; dessins nécessitent journal point-in-time.
Contribution : non mesurée. Implémenter VWAP Python sur seuls OHLCV confirmés pour baseline séparée.

Mise à jour GitHub : source de référence retrouvée et lue à
https://github.com/NQjohn/indicators_TV/blob/main/quant_vwap,
blob00c9d1e9714456ea2cfe9ece42039bd227864834. Titre/formules cohérents avec la copie
inspectée ; comparaison binaire intégrale des versions UI/GitHub non effectuée.
L'utilisateur a désigné les copies du template 🧊 comme références du projet.
