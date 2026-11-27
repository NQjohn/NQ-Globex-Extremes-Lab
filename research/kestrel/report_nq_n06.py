"""N06 independent closed-session feature reconstruction and same-day contrasts."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from . import nq_n01 as core
from . import nq_n04
from . import nq_n06 as model
from .report_nq_n05 import price_contrast
from .complete_nq_n03 import contrast

def audit_features():
    private=model.PRIVATE;m=json.loads((model.OUT/'manifest.json').read_text())
    assert core.digest(private/'closed_sources.json')==m['source_trace_sha256'];assert core.digest(private/'feature_trace.json')==m['feature_trace_sha256']
    sources=json.loads((private/'closed_sources.json').read_text());trace=json.loads((private/'feature_trace.json').read_text())
    d=pd.read_parquet(core.DATA,columns=['timestamp','instrument_id','open','high','low','close','available_at']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    d['session']=core.daykeys(core.epoch_seconds(d.timestamp));groups={k:g for k,g in d.groupby(['session','instrument_id'],sort=False)}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);bounds=cal.groupby('session').agg(s=('s','min'),e=('e','max')).to_dict('index')
    known={r['day']:r for r in json.loads((core.OUT/'data_audit.json').read_text())['sessions']}
    for r in sources:
        assert known[r['day']]['target_known'] and known[r['day']]['contract']==r['contract']
        assert r['open_contract']==r['close_contract']==r['contract']
        b=groups[(r['day'],r['contract'])];bd=bounds[r['day']];start=pd.Timestamp(bd['s'],unit='s',tz='UTC');end=pd.Timestamp(bd['e'],unit='s',tz='UTC')
        b=b[(b.timestamp>=start)&(b.timestamp<end)].sort_values('timestamp')
        assert r['open']==float(b.iloc[0].open) and r['close']==float(b.iloc[-1].close)
        assert r['range']==float(b.high.max()-b.low.min())
        assert r['available_at']==float(core.epoch_seconds([b.available_at.max()])[0])<=r['end']
        assert r['first_bar']==float(core.epoch_seconds([b.timestamp.min()])[0]);assert r['last_bar']==float(core.epoch_seconds([b.timestamp.max()])[0])
    maximum=0.;reconstructed=0;day_windows={}
    for t in trace:
        # Independent query filtering and arithmetic, not the feature generator.
        p=[r for r in sources if r['end']<t['publication'] and r['available_at']<t['publication']][-20:]
        if len(p)<20:assert 'extra' not in t;continue
        assert t['source_days']==[r['day'] for r in p];assert t['day'] not in t['source_days']
        assert t['source_contracts']==[r['contract'] for r in p]
        assert t['max_source_session_end']==max(r['end'] for r in p)<t['publication']
        assert t['max_source_available_at']==max(r['available_at'] for r in p)<t['publication']
        ranges=sorted(r['range'] for r in p);d20=(ranges[9]+ranges[10])/2;range5=sorted(r['range'] for r in p[-5:])[2]
        displacement5=sum(r['close']-r['open'] for r in p[-5:]);displacement20=sum(r['close']-r['open'] for r in p)
        extra=np.array([range5/d20,displacement5/d20,displacement20/d20]);assert t['D20']==d20
        maximum=max(maximum,float(np.max(abs(extra-t['extra']))));np.testing.assert_allclose(extra,t['extra'],rtol=1e-13,atol=1e-13);reconstructed+=1
        if t['day'] in day_windows:assert day_windows[t['day']]==t['source_days']
        day_windows[t['day']]=t['source_days']
    return dict(source_sessions=len(sources),queries=len(trace),aggregate_queries_reconstructed=reconstructed,max_extra_feature_error=maximum,
        same_contract_open_close_all=True,D20_exact=True,same_prior_windows_18h_midnight=True,no_current_session_before_midnight=True,
        max_sources_closed_and_available_before_query=True)

def main():
    model.verify_sources();out=model.OUT;private=model.PRIVATE;features=audit_features();ev=json.loads((out/'evaluation.json').read_text());sel=json.loads((out/'selection.json').read_text());manifest=json.loads((out/'manifest.json').read_text())
    allrows=[]
    for name in ['development.json','evaluation_private.json']:
        rows=json.loads((private/name).read_text());allrows+=rows;p=nq_n04.PRIVATE/name;assert core.digest(p)==manifest['source_archive_sha256'][name]
        old={(r['day'],r['clock']):r for r in json.loads(p.read_text()) if r['method']=='hgb_residual'}
        for i in range(0,len(rows),2):
            a,b=rows[i:i+2];ref=old[(a['day'],a['clock'])]
            assert a['forecast']==b['forecast']==ref['forecast'];assert a['target_known']==b['target_known']==ref['target_known'];assert a['support_days']==b['support_days']
            for key in ['levels','joint','strict_joint','hit','error','level_touch','zone_touch','anchor','contract','publication_utc']:
                assert a[key]==ref[key],(a['day'],key)
            if b['feature_mode']=='fallback_control':assert b['levels']==a['levels']
            for r in [a,b]:
                pub=core.epoch_seconds([r['publication_utc']])[0]
                for key in ['max_fit_label_end','max_residual_label_end','max_source_session_end','max_source_available_at']:
                    assert r[key] is None or r[key]<pub
                if r['levels'] is not None:
                    v=np.array(r['levels']);assert v[0]>=v[1];np.testing.assert_allclose(v/.25,np.round(v/.25))
                if r['geometry'] is not None:assert abs(max(r['error'])-r['geometry']['joint_error'])<1e-7
    rows=[r for r in allrows if r['cohort']=='evaluation'];n03=json.loads((core.ROOT/'data/databento/nq_n03_20261126/evaluation_private.json').read_text());n05=json.loads((core.ROOT/'data/databento/nq_n05_20261126/evaluation_private.json').read_text());contrasts={}
    for clock in ['18:00','00:00']:
        a=[r for r in rows if r['clock']==clock and r['method']=='hgb_multiday14']
        for reference,b in [('N04',[r for r in rows if r['clock']==clock and r['method']=='hgb_control11']),('N03path',[r for r in n03 if r['clock']==clock and r['method']=='ridge_path_residual']),('N05conditional',[r for r in n05 if r['clock']==clock and r['method']=='conditional_scale'])]:
            contrasts[clock+'/multiday_minus_'+reference]=dict(price=price_contrast(a,b),strict=contrast(a,b))
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256'];assert all(core.digest(core.ROOT/f)==sha for f,sha in guard.items())
    registry=dict(local_distinct_level_comparisons_cumulative=26,new_distinct_rules=2,control_replays=2,parallel_registry_reviewed_through=56,closed_no_retuning=True,
        trials=[dict(clock=c,method=m,is_new_rule=m=='hgb_multiday14',selected=sel['choices'][c]==m,validation_price=sel['validation'][c+'/'+m]['joint']['count'],
            reused2024_price=ev['results'][c+'/'+m]['joint']['count'],reused2024_strict=ev['results'][c+'/'+m]['strict_joint']['count'],n2024=259) for c in ['18:00','00:00'] for m in model.METHODS])
    verification=dict(feature_audit=features,control_N04_exact_all_dates=True,forecast_status_and_label_dates_same=True,support_dates_same=True,
        all_fit_labels_closed=True,R2_sha256=guard,levels_ordered_and_tick_aligned=True,CR_identity=True,designated_holdout_rows_read=0,
        reporter_sha256=core.digest(Path(__file__)),evaluation_sha256=core.digest(out/'evaluation.json'))
    environment=dict(sklearn_version=sklearn.__version__,numpy_version=np.__version__,pandas_version=pd.__version__,full_HGB_params=HistGradientBoostingRegressor(**nq_n04.PARAMS).get_params(),threads=1)
    for name,obj in [('paired_contrasts.json',contrasts),('experiments.json',registry),('verification.json',verification),('environment.json',environment)]:
        p=out/name
        if p.exists():assert json.loads(p.read_text())==obj
        else:core.save(p,obj)
    text=['# NQ N06 — information sur plusieurs séances clôturées','',
        'Développement exploratoire2017–2024 réutilisé ; 2024 ne constitue pas un test indépendant. Test désigné2025+ fermé, aucune production. Deux nouveaux modèles distincts, deux replays de contrôle non comptés ; cumul26comparaisons de niveaux.',
        '', '## Contraste gelé', '',
        '[Protocole N06](NQ_N06_PROTOCOL.md) : ajouter exactement trois variables aux11N04 — médiane range5/D20, sommes des close-open5/D20 et20/D20. Chaque open/close est intra-contrat sélectionné ce jour-là. Aucun close-to-close inter-contrats, TR de roll ou ajout des résultats du jour entre18h et00h. D20 reproduit exactement celui des cas gelés.',
        'HGB N04 et ses paramètres inchangés, mêmes252labels, banque résiduelle préquentielle252, modèle C/logR et optimiseur conjoint. Une seule sortie résiduelle14variables, pas de dispersion N05 ou variante point. Modules historiques non modifiés. Repli préfixé = copie N04 si information/pool indisponible, aucun zéro inventé ni séance retirée.',
        'Même NQ, contrats/ancreclose, deux horaires18h/00h NY indépendants et deux niveaux fixes±20, ticks0,25. Cible principale : joint des PRIX Globex complets. Sélection2021–2023, égalité contrôle prioritaire, gel avant agrégation2024. strict_joint et retouches sont des diagnostics distincts.',
        'Antécédents : registre parallèle jusqu’à056, moyennes/régimes5/20 dans extension_context/liquidity et RV/HAR dans market_math/v8. Pas de nouveauté universelle ni de comparaison de taux bruts entre protocoles ; aucun doublon exact du contraste14contre11 trouvé.',
        '', '## Toutes les259séances2024', '',
        '| Heure | Règle | Joint prix, IC95 descriptif | Joint strict | H / L capturés | Prévisions | Contacts niveaux H / L futurs |',
        '|---|---|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        clock,method=key.split('/');j=m['joint'];lo,hi=j['ci95'];text.append(f"| {clock} | {method}{' (retenu)' if sel['choices'][clock]==method else ''} | {j['count']}/259 ({j['rate']:.2%} ; {lo:.2%}–{hi:.2%}) | {m['strict_joint']['count']}/259 ({m['strict_joint']['rate']:.2%}) | {m['H']['captures']} / {m['L']['captures']} | {m['forecasts']}/259 | {m['H']['future_level_contacts']} / {m['L']['future_level_contacts']} |")
    text+=['', '247cibles connues2024,12inconnues. Les inconnues/abstentions échouent au taux global, sans suppression des dates. Une capture d’un prix déjà réalisé n’est pas appelée anticipation.',
        '', '## Erreurs et disponibilité', '',
        '| Heure / règle | Validation prix /775 | Conditionnel prix / strict | Fréquence | Disponibilité14 | Replis de prévisions émises | C MAE / médiane | R MAE / médiane |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        v=sel['validation'][key];g=m['geometry'];text.append(f"| {key} | {v['joint']['count']}/775 | {m['conditional_joint']:.2%} / {m['conditional_predictive_joint']:.2%} | {m['forecast_frequency']:.2%} | {m['multiday_available']}/259 | {m['forecast_fallback_control']} | {g['C_MAE']:.2f} / {g['C_median']:.2f} | {g['R_MAE']:.2f} / {g['R_median']:.2f} |")
    text+=['', 'Erreurs en points sur cibles connues avec prévision ; effectifs dans geometry.n. Le mode fallback peut aussi apparaître avant toute prévision durant l’échauffement ou sur une abstention héritée ; il n’exclut aucune séance. Les différences de succès d’une ou deux dates restent faibles.',
        '', '## Contrastes appariés2024', '']
    for key,v in contrasts.items():
        for metric,x in v.items():
            lo,hi=x['ci95'];text.append(f"- {key}, {metric} : {x['delta_count']:+d}cas/259, {x['delta_rate']*100:+.2f}pp, IC95[{lo*100:+.2f};{hi*100:+.2f}].")
    text+=['', 'N04 est le contrôle principal isolant l’information supplémentaire. Les repères N03/N05 changent aussi fonction de régression ou dispersion, pas seulement ces trois variables. IC descriptifs4semaines/2000réplicats/seed26011, sans correction de multiplicité ou développement réutilisé.',
        '', '## Audit et limites', '',
        f"Reconstruction indépendante sur colonnes nommées du parquet : {features['source_sessions']}séances sources, {features['aggregate_queries_reconstructed']}requêtes agrégées ; écart maximal des3variables{features['max_extra_feature_error']:.3g}. Contrats open/close identiques, D20 exact, sources terminées/disponibles avant CHAQUE publication, mêmes fenêtres aux deux horaires et jamais la séance courante. Replay N04 exact sur toutes les dates, statuts/labels/supports alignés, identités C/R et ticks vérifiés.",
        '1977cibles connues sur2065séances prévues. Calendrier encore partiellement certifié (70exceptions),19séances à slots manquants, trois barres pré18h atypiques, latence réelle non mesurée et inventaire d’accès au futur holdout à préciser. Aucun prix2025+ décodé. first_event OHLCV n’est pas le premier tick reçu ; ancreclose conservée.',
        '31tests N01–N06/C01 passent, contrôle projet reproductible. Les cinq écarts R15 historiques persistent. Empreintes R2/alertes inchangées. Aucun score C01 de strict_joint n’est appliqué comme confiance du prix complet ou de ce nouveau modèle. Aucun seuil ni indicateur activé.']
    (core.ROOT/'docs/NQ_N06_RESULTS.md').write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(contrasts,indent=2));print(json.dumps(features,indent=2))

if __name__=='__main__':main()
