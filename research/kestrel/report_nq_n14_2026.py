"""Fixed 2026 all-session metrics, temporal utility and independent decision replay."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n14_2026 as run
from . import nq_n01 as core
from . import nq_q01_control as q
from .nq_n03 import placement,scenarios,record
from .nq_n14_sum import optimize
from .complete_nq_n03 import contrast
from .report_nq_n14_timing import contact

def flags(r):
    hit=[bool(r['forecast'] and x) for x in r['hit']]
    future=[hit[i] and r['first_'+s+'_future'] for i,s in enumerate(['H','L'])]
    past=r.get('first_past',[False,False])
    return dict(H=hit[0],L=hit[1],joint=all(hit),union=any(hit),future_union=any(future),future_H=future[0],future_L=future[1],past_only=any(hit) and all(not hit[i] or past[i] for i in range(2)),mixed=any(future) and any(hit[i] and past[i] for i in range(2)),strict_joint=r['strict_joint'])

def score(rows,metric):
    return core.metrics([{**r,'strict_joint':flags(r)[metric]} for r in rows])['strict_joint']

def paired(a,b,metric):
    return contrast([{**r,'strict_joint':flags(r)[metric]} for r in a],[{**r,'strict_joint':flags(r)[metric]} for r in b])

def main():
    freeze=run.verify();from_cases=__import__('research.kestrel.nq_n14_2026_cases',fromlist=['cases']);cc=from_cases.cases()
    rows=json.loads((run.PRIVATE/'predictions2026.json').read_text());rawlogs=json.loads((run.PRIVATE/'causal_initialization_and_predictions.json').read_text());logs={(r['day'],r['clock']):r for r in rawlogs}
    old={}
    for name in ['development.json','evaluation_private.json']:old.update({(r['day'],r['clock']):r for r in json.loads((q.PRIVATE/name).read_text())})
    actual={(r['day'],r['clock'],r['method']):r for r in rows};banks={k:[] for k in ['18:00','00:00']};history={k:[] for k in banks};checked=0;fitchecks=0;timing=[]
    # Independently reconstruct banks from archived raw forecasts and closed labels.
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            key=(c['day'],c['clock']);clock=c['clock'];b=banks[clock][-252:];h=history[clock][-252:]
            log=old[key] if c['day']<'2025-01-01' else logs[key]
            raw=log['raw_prediction'] if c['day']<'2025-01-01' else log['raw'];raw=None if raw is None else np.array(raw)
            fit_end=log['max_fit_label_end'] if c['day']<'2025-01-01' else log['fit_end']
            assert all(x['end']<c['pub'] for x in h) and all(x['fit_end']<x['publication']<x['end']<c['pub'] for x in b)
            if c['day']>='2025-01-01':
                assert log['donor_days']==[x['day'] for x in b] and log['fit_label_days']==[x['day'] for x in h]
                assert (raw is not None)==(c['features'] is not None and len(h)>=60)
            if c['day'].startswith('2026'):
                if c['day'] in ['2026-01-02','2026-04-06','2026-08-06'] and raw is not None:
                    np.testing.assert_array_equal(q.nonlinear(h,c['features']),raw);fitchecks+=1
                for method in (['control','marginal_sum'] if clock=='00:00' else ['control']):
                    r=actual[(c['day'],clock,method)];ready=raw is not None and len(b)>=60;assert ready==r['forecast']
                    r['first_past']=[bool(c['target_known'] and c['first'][i]<c['pub']) for i in range(2)]
                    r['first_boundary']=[bool(c['target_known'] and c['first'][i]==c['pub']) for i in range(2)]
                    if ready:
                        levels=placement(raw,c,b)[0] if method=='control' else optimize(scenarios(raw+np.array([x['error'] for x in b]),c),past=c['past'])[0]
                        np.testing.assert_array_equal(levels,r['levels']);assert levels[0]>=levels[1] and np.allclose(levels/.25,np.round(levels/.25))
                    else:levels=None if r['levels'] is None else np.array(r['levels'])
                    rr=record(c,method,ready,levels,None,fit_end,b[-1]['end'] if b else None)
                    for field in ['hit','joint','strict_joint','first_H_future','first_L_future','boundary','level_touch','zone_touch','target_known']:assert rr[field]==r[field],(key,field)
                    # Past versus future visits: no bar-order invention, boundary separate.
                    # Source case post has only future bars. Reconstruct prefix separately below.
                    checked+=1
            if c['y'] is not None:
                pending.append((clock,dict(day=c['day'],x=c['features'],y=c['y'],end=c['end']),None if raw is None else dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=fit_end)))
        for clock,h,b in pending:
            history[clock].append(h)
            if b is not None:banks[clock].append(b)
    # Audit pre/post contacts directly against new source, not final targets as features.
    d=pd.read_parquet(run.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.high,d.low,d.instrument_id,core.epoch_seconds(d.available_at)])
    a=a[np.argsort(a[:,0],kind='stable')];keys=core.daykeys(a[:,0]);groups={day:a[keys==day] for day in set(keys)}
    cal=pd.read_csv(run.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);bounds=cal.groupby('session').agg(s=('s','min'),e=('e','max')).to_dict('index')
    for r in rows:
        pub=pd.Timestamp(r['publication_utc']).timestamp();b=groups[r['day']];span=bounds[r['day']];b=b[(b[:,3]==r['contract'])&(b[:,0]>=span['s'])&(b[:,0]<span['e'])]
        for i,side in enumerate(['H','L']):
            level=None if r['levels'] is None else r['levels'][i];z=dict(day=r['day'],clock=r['clock'],method=r['method'],side=side)
            for kind,eps in [('level',0),('zone',20)]:
                pre=False if level is None else contact(b[b[:,4]<=pub],level,eps);post=False if level is None else contact(b[b[:,0]>pub],level,eps);edge=False if level is None else contact(b[b[:,0]==pub],level,eps)
                assert post==r[kind+'_touch'][i]
                z[kind]=dict(pre=pre,post=post,boundary=edge,revisited=pre and post,pre_without_post=pre and not post,certified_pre_without_later=bool(r['target_known'] and pre and not post and not edge))
            timing.append(z)
    results={};contrasts={}
    for clock,method in [('18:00','control'),('00:00','control'),('00:00','marginal_sum')]:
        rr=[r for r in rows if r['clock']==clock and r['method']==method];assert [r['day'] for r in rr]==freeze['test_dates']
        m=core.metrics(rr);m['captures']={key:score(rr,key) for key in ['H','L','joint','union','future_union','future_H','future_L','past_only','mixed','strict_joint']}
        known=[r for r in rr if r['forecast'] and r['target_known']];m['errors']={side:dict(n=len(known),MAE=float(np.mean([r['error'][i] for r in known])),signed_mean=float(np.mean([r['levels'][i]-r['target'][i] for r in known]))) for i,side in enumerate(['H','L'])}
        m['contacts']={side:{kind:{k:sum(z[kind][k] for z in timing if z['clock']==clock and z['method']==method and z['side']==side) for k in ['pre','post','boundary','revisited','pre_without_post','certified_pre_without_later']} for kind in ['level','zone']} for side in ['H','L']}
        m['boundary_capture_days']=sum(r['forecast'] and any(r['hit'][i] and r['first_boundary'][i] for i in range(2)) for r in rr)
        results[clock+'/'+method]=m
    aa=[r for r in rows if r['clock']=='00:00' and r['method']=='marginal_sum'];bb=[r for r in rows if r['clock']=='00:00' and r['method']=='control']
    contrasts={k:paired(aa,bb,k) for k in ['H','L','joint','union','future_union','strict_joint']}
    oldrows=json.loads((q.PRIVATE/'evaluation_private.json').read_text());vol={}
    for name,rr in [('2024',oldrows),('2026',bb)]:
        if name=='2024':
            cases24=__import__('research.kestrel.nq_q01_cases',fromlist=['cases']).cases();ss=[c for c in cases24 if c['day'].startswith('2024') and c['clock']=='00:00'];ranges=[float(c['target'][0]-c['target'][1]) for c in ss if c['target_known']];scales=[c['scale'] for c in ss if np.isfinite(c['scale'])]
        else:ranges=[r['target'][0]-r['target'][1] for r in rr if r['target_known']];scales=[r['D20'] for r in rr if r['D20'] is not None]
        vol[name]=dict(known_ranges_n=len(ranges),range_median=float(np.median(ranges)),range_mean=float(np.mean(ranges)),D20_n=len(scales),D20_median=float(np.median(scales)))
    audit=json.loads(run.AUDIT.read_text())['sessions'];audit26=[r for r in audit if r['day'].startswith('2026')]
    output=dict(status='authorized_historical_test_not_certified_independent',period=['2026-01-02','2026-08-06'],sessions=155,results=results,paired_midnight=contrasts,volatility_descriptive=vol,unknown_sessions=[r for r in audit26 if not r['target_known']],freeze_sha256=core.digest(run.OUT/'freeze.json'))
    core.save(run.OUT/'evaluation.json',output);core.save(run.PRIVATE/'contact_audit.json',timing)
    core.save(run.OUT/'independent_audit.json',dict(decisions_reconstructed=checked,independent_model_refits=fitchecks,all_banks_and_fit_dates_reconstructed=True,no2025_capture_aggregation=True,forecast_false_is_failure=True,price_sha256=core.digest(run.NEW),script_sha256=core.digest(Path(__file__))))
    text='# N14 figé : test historique 2026 autorisé\n\nPériode : **2 janvier–6 août 2026**, 155 séances. Zones ±20 points par côté, ticks 0,25. Aucun réglage sur ces scores. 2025 lu uniquement pour initialiser chronologiquement les modèles et résidus ; plus une réserve jamais lue. Test historique autorisé, indépendance antérieure non certifiée.\n\n'
    text+='| Heure / décision | HOD | LOD | Deux | Au moins un | Au moins un dont première occurrence future |\n|---|---:|---:|---:|---:|---:|\n'
    for k,m in results.items():
        cells=[f"{m['captures'][s]['count']}/155 ({100*m['captures'][s]['rate']:.2f} %)" for s in ['H','L','joint','union','future_union']];text+='| '+k+' | '+' | '.join(cells)+' |\n'
    text+='\nLes captures complètes peuvent reconnaître un extrême déjà formé. La colonne future exige que la première bougie de cet extrême commence strictement après publication ; la bougie frontière ne suffit pas. Un contact de prix ne constitue pas une capture d’extrême.\n\n'
    for k,v in contrasts.items():text+=f"- Minuit marginal moins contrôle, {k} : {v['delta_count']:+d}/155, {v['delta_rate']*100:+.2f} pp, IC descriptif [{v['ci95'][0]*100:+.2f} ; {v['ci95'][1]*100:+.2f}] pp.\n"
    text+='\nIC circulaires par blocs de quatre semaines, 2000 tirages, seed26011 ; faible échantillon et dépendance/adaptativité limitent leur portée. Aucun assemblage des meilleurs côtés ni choix du meilleur horaire a posteriori.\n\n'
    for k,m in results.items():
        text+=f"{k} : publications {m['forecasts']}/155, cibles inconnues {m['unknown_targets']}. Captures seulement passées (hors frontière) {m['captures']['past_only']['count']}, mixtes {m['captures']['mixed']['count']}, jours capturés avec frontière {m['boundary_capture_days']}. "
        for side in ['H','L']:text+=f"{side} MAE {m['errors'][side]['MAE']:.2f} pts, biais {m['errors'][side]['signed_mean']:+.2f}, n={m['errors'][side]['n']}. "
        text+='\n\n'
    text+='Volatilité descriptive (séances certifiées uniquement) :\n\n'+json.dumps(vol,indent=2)+'\n\n'
    text+='Inconnues maintenues au dénominateur : '+', '.join(r['day'] for r in output['unknown_sessions'])+'. Voir data_audit.json : exceptions calendaires non certifiées et éventuels trous distincts ; aucune imputation. Le préfixe du 7 août est hors fenêtre préenregistrée complète. Les calendriers/règles historiques restent intacts.\n\n'
    text+=f'Audit : {checked} décisions reconstruites, {fitchecks} refits indépendants, banques et horodatages contrôlés. Résultats détaillés/IC/contacts avant-après dans research/kestrel/nq_n14_2026_authorized/evaluation.json. Sources privées jamais commitées. Aucun indicateur activé, aucune garantie de prévision ni 50 % conjoint présumé.\n'
    with (core.ROOT/'docs/NQ_N14_2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(json.dumps({k:v['captures'] for k,v in results.items()},indent=2),flush=True)

if __name__=='__main__':main()
