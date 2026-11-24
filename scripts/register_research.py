"""Record consulted primary sources and observed indicator evidence."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sources=[
 ('S001','E-mini Nasdaq-100 contract specifications','CME Group',None,'https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.contractSpecs.html','Page produit ; tableau dynamique non intégralement extrait.','Fixer contrat, tick et session avant étude.','Extraction dynamique incomplète ; ne pas utiliser une brochure ancienne comme calendrier courant.','Droits CME ; aucune redistribution de données.','Référence marché','Audit produit et calendrier'),
 ('S002','CME Group Holiday and Trading Hours','CME Group','2026','https://www.cmegroup.com/trading-hours.html','Horaires et jours fériés par produit et date ; horaires CT sauf indication.','Calendrier produit évite fausses séances et clôtures.','Tables dynamiques historiques non ingérées ; notes de trade-date peuvent traverser un jour férié.','Droits CME','Critique','Ingestion versionnée des segments OPEN'),
 ('S003','How to export chart data','TradingView',None,'https://www.tradingview.com/support/solutions/43000537255-how-to-export-chart-data/','CSV des données chargées du graphique et indicateurs.','Récupérer légalement OHLC et plots accessibles.','Dépend des données chargées et des sorties plot ; dessins et tables non garantis.','Conditions TradingView, données fournisseurs','Collecte','Exports 5m et 1h réalisés'),
 ('S004','Repainting','TradingView',None,'https://www.tradingview.com/pine-script-docs/concepts/repainting/','Différences historique et temps réel à auditer pour les séries Pine.','Décaler les données HTF et distinguer confirmation, dessin et disponibilité.','Une déclaration no repaint ne remplace pas une expérience live/reload.','Documentation TradingView','Audit indicateurs','Snapshots publication, reload, replay, HTF'),
 ('S005','Symbology','Databento',None,'https://databento.com/docs/conventions/symbology','Identifiants de contrats et symboles continus décrits par fournisseur.','Conserver mapping temporel des contrats et politique de roulage.','Symbole continu ne suffit pas à connaître un prix ajusté ni un contrat négociable.','Conditions Databento ; vérifier contrat de données','Provenance','Manifeste instrument/roll par date'),
 ('S006','Adaptive Conformal Inference Under Distribution Shift','Isaac Gibbs; Emmanuel Candès','2021-06-01','https://arxiv.org/abs/2106.00170','Adaptation en ligne du taux de couverture face aux changements de distribution.','Adapter une calibration temporelle après entraînement figé.','Couverture à long terme ne garantit ni couverture conditionnelle ni cap étroit de 50 points.','Licence arXiv spécifique non vérifiée ; aucun texte reproduit','Calibration','ACI avec cap strict et taux de refus publié'),
 ('S007','Conformalized Quantile Regression','Yaniv Romano; Evan Patterson; Emmanuel Candès','2019-05-08','https://arxiv.org/abs/1905.03222','Calibrer des intervalles issus de quantiles conditionnels.','Estimer asymétrie puis calibrer sur fenêtre séparée.','Garanties usuelles requièrent hypothèses ; séries financières non échangeables ; joint != marginal.','Licence arXiv spécifique non vérifiée','Quantiles','CQR chronologique et score conjoint'),
 ('S008','Conformal prediction for time series','Chen Xu; Yao Xie','2020-10-18','https://arxiv.org/abs/2010.09107','EnbPI construit des intervalles temporels avec résultats sous hypothèses supplémentaires.','Comparer calibration résiduelle séquentielle à distribution empirique.','Aucune garantie automatique sur NQ ou sous cap fixe.','Lien CC présent ; version exacte à vérifier','Calibration temporelle','EnbPI validation rolling'),
 ('S009','EnbPI official implementation','Chen Xu; Yao Xie',None,'https://github.com/hamrel-cxu/EnbPI','Code officiel de la méthode, branche journal distincte.','Reproduire avec version figée et adaptation documentée.','Pas de modèle NQ fourni ; ne pas réutiliser aveuglément les splits exemples.','MIT affichée dans dépôt','Reproductibilité','Pin commit avant adaptation'),
 ('S010','Prediction Intervals for Gradient Boosting Regression','scikit-learn contributors',None,'https://scikit-learn.org/stable/auto_examples/ensemble/plot_gradient_boosting_quantile.html','Exemple de perte quantile pour intervalles de régression.','Modèles de quantiles conditionnels simples avant bibliothèques complexes.','Exemple pédagogique sans preuve de couverture NQ.','Licence projet scikit-learn ; vérifier fichiers repris','Baseline ML','Quantiles 0.05..0.95, validation chronologique'),
 ('S011','A High-Low Model of Daily Stock Price Ranges','Bibliographie auteurs à compléter','2009','https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1336448','Notice de recherche : hauts/bas co-intégrés et VECM.','Tester dépendance jointe HOD/LOD au lieu de deux régressions isolées.','SSRN a renvoyé 403 ; notice seulement, texte intégral non lu ; actions != futures Globex.','Non vérifiée ; pas de copie','Hypothèse jointe','VECM versus distributions normalisées'),
 ('S012','Equity Index futures overview and hours','CME Group',None,'https://www.cmegroup.com/markets/equities/sp-500-and-nasdaq-100-futures.html','FAQ courante présente 17h–16h CT et pause quotidienne.','Utiliser documentation courante et exceptions produit.','Ne remplace pas calendrier historique ; anciennes brochures divergent.','Droits CME','Horaires','Confronter chaque régime historique au calendrier produit')
]
registry=[]
for sid,title,author,date,url,summary,hypothesis,limits,license_,interest,experiment in sources:
    registry.append(dict(id=sid,title=title,author=author,published_date=date,consulted_on='2026-11-24',url=url,
                         summary=summary,hypothesis=hypothesis,limits=limits,license=license_,project_interest=interest,
                         planned_experiments=experiment,results='non testé sauf export S003 ; voir registre des expériences'))
(ROOT/'research/sources/registry.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
body='# Sources consultées — 2026-11-24\n\nLes résumés ne sont pas des preuves de performance NQ. SSRN : notice seulement, accès intégral bloqué.\n'
for s in registry:
    body+=f"\n## {s['id']} — {s['title']}\n\n- URL : {s['url']}\n- Auteur : {s['author']} ; date : {s['published_date'] or 'non indiquée'} ; consultation : {s['consulted_on']}\n- Résumé : {s['summary']}\n- Hypothèse : {s['hypothesis']}\n- Limites : {s['limits']}\n- Licence : {s['license']}\n- Intérêt : {s['project_interest']}\n- Expériences : {s['planned_experiments']}\n- Résultats : {s['results']}\n"
(ROOT/'research/SOURCES.md').write_text(body,encoding='utf-8')

indicators={
'LIT_Sniper.md':'''# LIT Sniper — identité non résolue

Date : 2026-11-24. Recherche exacte dans TradingView intégré : aucun indicateur correspondant.
Recherche web exacte non concluante ; aucun résultat homonyme substitué.
Auteur, version, URL de publication, code, paramètres, timeframes, variables, niveaux et
dépendances : inconnus. Repainting/future leakage : non testés. Aucune sortie utilisée.
Récupération autorisée envisagée : lien exact, accès déjà licencié, paramètres UI,
plots CSV ou snapshots horodatés. Pas de contournement. Licence non établie.
Blocage : URL ou auteur exact nécessaire. Contribution/ablation : non mesurée.
''',
'Kestrel.md':'''# Kestrel — original distinct des reconstructions

Date : 2026-11-24. Dans la bibliothèque intégrée : Kestrel (rebuild), versions de
recherche R18/R19/R20 Gold, Rose RSI2m7 et variantes C1..C10. Aucune assimilée à l'original.
Source locale consultée : D:\\Projets\\Kestrel\\source\\kestrel.pine.
Son en-tête cite original Jo-trade08, identifiant PUB;b06ef93c0e274407a0ab9ca7937677c7,
v101 ; il s'agit d'une **provenance héritée**, non d'une version originale revérifiée ce jour.
URL publique originale non résolue ; chart initial https://www.tradingview.com/chart/XnoIZcf0/.

La reconstruction décrit GK/Yang-Zhang/HAR, ancres Berlin/NY, niveaux z-score, ajustement
VXN, zones de confluence et mise à jour 09:30. Paramètres : familles V1..V6, multiples TF.
Les coefficients hérités sont des hypothèses de reconstruction ; pas une découverte du labo.
Des dessins s'arrêtent/disparaissent aux contacts ou clôtures. Auditer séparément information
disponible, backpainting et état temps réel. Les docs locales reconnaissent une parité incomplète.
Code original non récupéré. Ne pas contourner protection ; pas de copie propriétaire poussée.
Licence du rebuild : en-tête MPL2.0 observé ; identité de l'original et licence séparées.
Contribution HOD/LOD à cap demandé et ablations : non mesurées.
''',
'Josh_HOD_LOD.md':'''# Josh_HOD_LOD — identité originale en attente

Date : 2026-11-24. Recherche intégrée Josh : My scripts montre Josh - Direct (logique du depot)
et Josh - Universel reclaim v0.8 corrige. Ce sont des reconstructions, pas une preuve d'identité.
Auteur/version/URL de l'original demandé : non certifiés. Code original non consulté.
Source personnelle locale : D:\\Projets\\ChatGPT\\josh_hod_lod\\src\\Josh_actif.pine,
en-tête Josh - Universel reclaim v0.8 (recherche), Candidate V36.
Moteur central 5m, EX provisoire, délai 5s, mèches .32, ADR14, seuil .65, pivots EQ
5/5, tolérance .25 ATR, mémoire 60, canal20, RSI14 : paramètres du candidat uniquement.
Les confirmations retardées ancrent une barre antérieure : elles étaient indisponibles
à cette origine. Un lookahead_on avec expression journalière [1] n'est pas à lui seul
une fuite ; vérifier alignement de session et disponibilité. EX live peut disparaître.
Dépendances : OHLCV/ADR/ATR/RSI du candidat ; fidélité originale non établie.
Licence originale et redistribution non établies ; sources héritées restent locales.
Sorties : labels/niveaux EQ ; pas des zones fixes de session prédites à 18h/minuit.
Contribution à notre objectif et ablations : non mesurées.
''',
'Quant_VWAP.md':'''# Quant_VWAP — candidat réellement inspecté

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
'''
}
for filename,body in indicators.items():
    (ROOT/'research/indicators'/filename).write_text(body,encoding='utf-8')
paths=[Path(r'D:\Projets\Kestrel\source\kestrel.pine'),Path(r'D:\Projets\ChatGPT\josh_hod_lod\src\Josh_actif.pine')]
hashes=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),role='personal_reconstruction_not_original',redistributed=False) for p in paths]
(ROOT/'research/indicators/local_source_manifest.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
print('12 sources and four indicator evidence cards registered.')
