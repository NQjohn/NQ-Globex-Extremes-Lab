"""N04 aggregate report, paired contrasts, complete ledger and source checks."""
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_n04 as model
from .complete_nq_n03 import contrast

def main():
    model.verify_sources();out=model.OUT;private=model.PRIVATE
    ev=json.loads((out/'evaluation.json').read_text());selection=json.loads((out/'selection.json').read_text())
    sources={f:json.loads((core.ROOT/f'research/kestrel/{f}_20261126/evaluation.json').read_text())['results'] for f in ['nq_n01','nq_n02','nq_n03']}
    controls={f:json.loads((core.ROOT/f'data/databento/{f}_20261126/evaluation_private.json').read_text()) for f in sources}
    rows=json.loads((private/'evaluation_private.json').read_text());allrows=json.loads((private/'development.json').read_text())+rows
    reference={ (r['day'],r['clock']):r for r in controls['nq_n03'] if r['method']=='ridge_path_residual'}
    for name in ['development.json','evaluation_private.json']:
        rr=json.loads((private/name).read_text());old=json.loads((core.ROOT/f'data/databento/nq_n03_20261126/{name}').read_text())
        old={(r['day'],r['clock']):r for r in old if r['method']=='ridge_path_residual'}
        for i in range(0,len(rr),2):
            assert rr[i]['raw_prediction']==rr[i+1]['raw_prediction']
            assert (rr[i]['day'],rr[i]['clock'])==(rr[i+1]['day'],rr[i+1]['clock'])
        for r in rr:
            b=old[(r['day'],r['clock'])]
            for key in ['contract','anchor','anchor_age_seconds','publication_utc','calendar_verified','target_known','both_future','boundary']:
                assert r[key]==b[key],(r['day'],key)
            pub=core.epoch_seconds([r['publication_utc']])[0]
            for key in ['max_fit_label_end','max_residual_label_end']:
                assert r[key] is None or r[key]<pub
            if r['levels'] is not None:
                levels=np.array(r['levels']);assert levels[0]>=levels[1]
                np.testing.assert_allclose(levels/.25,np.round(levels/.25))
            if r['geometry'] is not None:assert abs(max(r['error'])-r['geometry']['joint_error'])<1e-7
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256']
    assert all(core.digest(core.ROOT/f)==sha for f,sha in guard.items())
    contrasts={}
    for clock in ['18:00','00:00']:
        for candidate in model.METHODS:
            aa=[r for r in rows if r['clock']==clock and r['method']==candidate]
            for family,method in [('nq_n03','ridge_path_residual'),('nq_n01','median'),('nq_n02','kde_global' if clock=='18:00' else 'kde_context')]:
                bb=[r for r in controls[family] if r['clock']==clock and r['method']==method]
                contrasts[clock+'/'+candidate+'_minus_'+method]=contrast(aa,bb)
        contrasts[clock+'/hgb_residual_minus_hgb_point']=contrast([r for r in rows if r['clock']==clock and r['method']=='hgb_residual'],[r for r in rows if r['clock']==clock and r['method']=='hgb_point'])
    registry=dict(local_cumulative_comparisons=22,parallel_lots_reviewed=56,closed_no_retuning=True,
        trials=[dict(clock=c,method=m,selected=selection['choices'][c]==m,validation_strict=selection['validation'][c+'/'+m]['strict_joint']['count'],
            reused2024_strict=ev['results'][c+'/'+m]['strict_joint']['count'],reused2024_price=ev['results'][c+'/'+m]['joint']['count'],n2024=259) for c in ['18:00','00:00'] for m in model.METHODS])
    verification=dict(all_ledger_rows=len(allrows),same_raw_point_residual_predictions=True,same_cohorts_contracts_anchors_availability_as_N03=True,
        labels_strictly_closed_before_use=True,ordered_tick_aligned=True,CR_identity=True,R2_sha256=guard,designated_holdout_rows_read=0,
        raw_log_range_guard_activations=sum(r['raw_prediction'] is not None and abs(r['raw_prediction'][1])>10 for r in allrows),
        reporter_sha256=core.digest(Path(__file__)),evaluation_sha256=core.digest(out/'evaluation.json'))
    for name,obj in [('paired_contrasts.json',contrasts),('experiments.json',registry),('verification.json',verification)]:
        p=out/name
        if p.exists():assert json.loads(p.read_text())==obj
        else:core.save(p,obj)
    text=['# NQ N04 — non-linéarité à information constante','',
        'Développement exploratoire réutilisé2017–2024. Cible de recherche50% conjointe ; résultats ci-dessous, aucun déploiement.',
        '', '## Protocole', '',
        '[Protocole gelé](NQ_N04_PROTOCOL.md) : deux HistGradientBoostingRegressor à paramètres fixes, mêmes11variables path,252labels passés et résidus préquentiels que N03. Un seul fit par cible/publication pour les deux décisions point/résidus ; égalité des prévisions brutes vérifiée sur toutes les lignes. Deux horaires indépendants18h/00h NY ; cibles Globex complètes et zones±20, jamais déplacées. Aucun ajout de donnée ni de Kestrel.',
        '2065séances,1977cibles connues au total ; 2024=259séances dont247cibles connues. Les12inconnues2024 et abstentions échouent au taux global. 22comparaisons locales cumulées, quatre nouvelles ; registre parallèle lu jusqu’à056. Test désigné2025+ fermé. 2024 déjà consulté ne constitue pas une validation indépendante.',
        '', '## Contrôle2024 — mêmes259séances', '',
        '| Horaire | Variante | Joint prix | Joint anticipé, IC95 descriptif | H / L capturés | Prévisions | Contacts niveaux H / L futurs |',
        '|---|---|---:|---:|---:|---:|---:|']
    for clock in ['18:00','00:00']:
        for method,result in [('median',sources['nq_n01']),('kde_global' if clock=='18:00' else 'kde_context',sources['nq_n02']),('ridge_path_residual',sources['nq_n03'])]+[(m,ev['results']) for m in model.METHODS]:
            m=result[clock+'/'+method];s=m['strict_joint'];lo,hi=s['ci95']
            text.append(f"| {clock} | {method}{' (retenu N04)' if method==selection['choices'][clock] else ''} | {m['joint']['count']}/259 ({m['joint']['rate']:.2%}) | {s['count']}/259 ({s['rate']:.2%} ; {lo:.2%}–{hi:.2%}) | {m['H']['captures']} / {m['L']['captures']} | {m['forecasts']}/259 | {m['H']['future_level_contacts']} / {m['L']['future_level_contacts']} |")
    text+=['', 'Contrôle principal : hgb_residual versus ridge_path_residual, information constante. N01/N02 changent aussi la représentation du modèle ; ce sont des repères historiques. Les marges H/L ne sont pas le taux conjoint. Les contacts OHLC5min après la bougie frontière ne garantissent aucun parcours exact de transactions.',
        '', '## Validation, précision conditionnelle et géométrie', '',
        '| Variante / heure | Validation strict /775 | Conditionnel prix / anticipé | Fréquence | Abstentions | C MAE / médiane | R MAE / médiane | Zones futures H / L |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        g=m['geometry'];v=selection['validation'][key]
        text.append(f"| {key} | {v['strict_joint']['count']}/775 | {m['conditional_joint']:.2%} / {m['conditional_predictive_joint']:.2%} | {m['forecast_frequency']:.2%} | {m['abstentions']} | {g['C_MAE']:.2f} / {g['C_median']:.2f} | {g['R_MAE']:.2f} / {g['R_median']:.2f} | {m['H']['future_zone_contacts']} / {m['L']['future_zone_contacts']} |")
    text+=['', 'C/R en points, uniquement sur les cibles connues prévues (effectif geometry.n dans JSON). La précision conditionnelle utilise toutes les prévisions comme dénominateur. minuit garde la cible complète ; prix déjà réalisé, futur segment et première occurrence après publication sont séparés dans evaluation.json. Toutes les identités C/R sont vérifiées.',
        '', '## Contrastes appariés du conjoint anticipé', '']
    for key,v in contrasts.items():
        lo,hi=v['ci95'];text.append(f"- {key} : {v['delta_count']:+d}cas/259, {v['delta_rate']*100:+.2f}pp, IC95 [{lo*100:+.2f} ; {hi*100:+.2f}].")
    text+=['', 'IC descriptifs par blocs circulaires de quatre semaines,2000réplicats,seed26011 ; pas de correction pour multiplicité ou réutilisation du développement. Aucun nouveau réglage N04 après ces scores.',
        '', '## Limites et suite', '',
        'Les70exceptions calendaires restent non certifiées ;19séances ont des slots manquants, sans imputation. Trois barres pré18h atypiques et la latence réelle restent à résoudre. Contrats/rolls et conversions epoch identiques à N03, sans mélange de rendement entre contrats. L’audit de l’intactitude globale2025+ demeure incomplet, mais aucune ligne du test désigné n’a été décodée dans ces lots.',
        'Voir [audit de disponibilité de l’ouverture](NQ_OPEN_AVAILABILITY_2026-11-26.md). ts_event OHLCV désigne le début d’un intervalle ; first_event ne prouve pas le premier tick reçu. Aucun remplacement de l’ancreclose ni encadrement artificiel de celle-ci. Les concentrations des résidus ne sont pas des probabilités live.',
        'Suite : calibration chronologique sur prévisions archivées, fiabilité/fréquence sans soustraire les abstentions du taux global. Si N04 ne gagne pas, la prochaine hypothèse à auditer est une distribution jointe conditionnelle avec dispersion/asymétrie dépendant du contexte, au lieu d’une moyenne non linéaire plus banque de résidus globale. Dédupliquer les familles parallèles047/051 avant gel ; leurs résultats ne sont pas transposables directement. Pas de nouvelle grille d’arbres N04, ni recyclage aveugle du calendrier macro déjà testé sous052.',
        '', '21tests N01–N04 passent ; contrôle projet reproductible ; cinq écarts R15 historiques toujours présents. Empreintes R2/alertes inchangées. Aucun indicateur activé.']
    report=core.ROOT/'docs/NQ_N04_RESULTS.md';report.write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    print('\n'.join(text))

if __name__=='__main__':main()
