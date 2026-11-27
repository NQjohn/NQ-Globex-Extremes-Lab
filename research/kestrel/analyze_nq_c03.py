"""Promised descriptive postprocessing only: years, displacements, snapshots."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from . import nq_c03 as model

def distribution(values):
    v=np.array([x for x in values if x is not None],float)
    return dict(n=len(v),mean=float(v.mean()) if len(v) else None,quantiles=np.quantile(v,[0,.25,.5,.75,.9,1]).tolist() if len(v) else [])

def main():
    model.verify();core=model.core;cases=json.loads((model.PRIVATE/'extreme_windows.json').read_text());events=json.loads((model.PRIVATE/'events.json').read_text());lookup={(r['day'],r['id']):r for r in events};opps=pd.read_parquet(model.PRIVATE/'opportunities.parquet');annual={};timing={};descriptions={}
    for year in range(2017,2025):
        for side in ['H','L']:
            rr=[r for r in cases if r['day'].startswith(str(year)) and r['side']==side];z=opps[(opps.day.astype(str).str.startswith(str(year)))&(opps.side==side)];tab={f'{a}/{b}':int(((z.C==a)&(z.near_extreme==b)).sum()) for a in [1,0,-1] for b in [1,0,-1]};statuses=[r['status']['C'] if r['status'] else -1 for r in rr]
            annual[f'{year}/{side}']=dict(sessions=len(rr),known_targets=sum(r['target_known'] for r in rr),C_presence=statuses.count(1),C_absence=statuses.count(0),indeterminate=statuses.count(-1),opportunity_table_C=tab,within20_first_sweep=sum(r['price_errors'] is not None and abs(r['price_errors']['sweep_wick'])<=20+1e-8 for r in rr))
    for cohort in ['initial','validation','evaluation']:
        for side in ['H','L']:
            key=cohort+'/'+side;rr=[r for r in cases if r['cohort']==cohort and r['side']==side];counts=Counter();running_errors=[]
            for r in rr:
                if r['status'] is None or r['status']['first_event_id']<0:continue
                event=lookup[(r['day'],r['status']['first_event_id'])];t=event['available_at'];begin=r['anchor']-300
                category='strictly_before_extreme_bar' if t<begin else 'at_extreme_bar_start_boundary' if t==begin else 'within_extreme_bar' if t<=r['anchor'] else 'after_extreme_bar';counts[category]+=1
                target=event['wick']-r['price_errors']['sweep_wick'];running_errors.append(event['running_extreme']-target)
            timing[key]=dict(counts=counts,running_extreme_error=distribution(running_errors),running_extreme_within20=sum(abs(x)<=20+1e-8 for x in running_errors),note='running extremum known at confirmation; initial wick remains primary; neither selected by target price')
            ee=[r for r in events if core.cohort(r['day'])==cohort and r['side']==side];descriptions[key]={status:{field:distribution([r.get(field) for r in ee if r['status']==status]) for field in ['depth_points','depth_D20','open_displacement','delay_seconds','minutes_since_open00_available','prior_consecutive_side_closes']} for status in ['confirmed','expired','censored']}
    snaps=json.loads((model.PRIVATE/'publication_snapshots.json').read_text());snapshot_summary={}
    for clock in ['18:00','00:00']:
        rr=[r for r in snaps if r['clock']==clock];assert all(r['latest_confirmation'] is None or r['latest_confirmation']<=r['cutoff'] for r in rr);assert not any(r['O00_bar_known'] or r['C_using_true_midnight_open_available'] for r in rr)
        snapshot_summary[clock]=dict(sessions=len(rr),days_with_current_prefix_A1=sum(r['current_day_A1_confirmed']>0 for r in rr),days_with_current_prefix_A4=sum(r['current_day_A4_confirmed']>0 for r in rr),C_available_at_fixed_publication=0,notes='source-prefix event counts, not a predictive fitted feature')
    output=dict(annual=annual,strict_temporal_decomposition=timing,event_distributions=descriptions,publication_snapshots=snapshot_summary,analysis_sha256=core.digest(Path(__file__)),event_definition_unchanged=True,no_STDV_or_N18_fit=True)
    core.save(model.OUT/'analysis_supplement.json',output)
    with (core.ROOT/'docs/NQ_C03_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Prix et moment de confirmation\n\n|2024|Confluence dans±30min|Mèche initiale à±20pts|Clôture de confirmation à±20pts|\n|---|---:|---:|---:|\n')
        for side in ['H','L']:
            rr=[r for r in cases if r['cohort']=='evaluation' and r['side']==side];present=sum(r['status'] is not None and r['status']['C']==1 for r in rr);wick=sum(r['price_errors'] is not None and abs(r['price_errors']['sweep_wick'])<=20+1e-8 for r in rr);close=sum(r['price_errors'] is not None and abs(r['price_errors']['confirmation_close'])<=20+1e-8 for r in rr);f.write(f'|{side}|{present}/259|{wick}/259|{close}/259|\n')
        f.write('\nCes fenêtres sont ancrées après coup sur le vrai extrême : les fractions de prix ne sont pas des performances de publication. La majorité temporelle ne donne pas une majorité de captures de prix ni une précision événementielle élevée.\n\n')
        for side in ['H','L']:f.write('2024/'+side+' : '+json.dumps(timing['evaluation/'+side],ensure_ascii=False)+'.\n\n')
        f.write('Le champ initial timing=before_extreme_bar incluait l’égalité avec le début de la bougie. La décomposition stricte ci-dessus sépare cette borne ; aucune règle événementielle ou comptage C n’est changée. Les décompositions annuelles, spécificités, déplacements/délais avec n et snapshots18/00figurent dans les JSON. Les métriques sur valeurs connues ne remplacent pas les taux globaux avec inconnues. Aucun historique de source/rapport n’est une preuve d’indépendance confirmatoire.\n')
    print('C03 supplementary annual/price/timing/snapshot analysis saved',snapshot_summary,flush=True)

if __name__=='__main__':main()
