"""Hindsight support oracle only. Does not emit a predictive signal or fit."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as run
from . import nq_n01 as core
from . import nq_i01 as i01


def summarize(days,rows,near):
    counts={k:0 for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union','past_H','past_L','past_joint','past_union','boundary_H','boundary_L']};chosen=[]
    for day in days:
        qualified=[r for r in rows if r['day']==day['day'] and (not near or abs(r['current_close']-r['center'])<=20+1e-8)]
        sets={s:[] for s in ['H','L']}
        if day['target_known']:
            for r in qualified:
                j=0 if r['side']=='H' else 1
                if abs(r['center']-day['target'][j])<=20+1e-8:sets[r['side']].append(r)
        for prefix in ['', 'strict_', 'past_', 'boundary_']:
            hit=[]
            for j,side in enumerate(['H','L']):
                vv=sets[side]
                if prefix=='strict_':vv=[r for r in vv if day['first'][j]>r['time']]
                elif prefix=='past_':vv=[r for r in vv if day['first'][j]<r['time']]
                elif prefix=='boundary_':vv=[r for r in vv if day['first'][j]==r['time']]
                yes=bool(vv);hit.append(yes);counts[prefix+side]+=int(yes)
            if prefix!='boundary_':counts[prefix+'joint']+=int(all(hit));counts[prefix+'union']+=int(any(hit))
        for j,side in enumerate(['H','L']):
            if sets[side]:
                r=min(sets[side],key=lambda r:(r['time'],r['horizon'],r['event_id']));first=day['first'][j];past=first<r['time']
                chosen.append(dict(day=day['day'],side=side,time=r['time'],current_distance=abs(r['current_close']-r['center']),minutes_until_close=(day['end']-r['time'])/60,
                    strict_future=first>r['time'],past=past,boundary=first==r['time'],
                    recognition_delay_lower=None if not past else max(0,(r['time']-first-300)/60),recognition_delay_upper=None if not past else (r['time']-first)/60,
                    strict_lead_minutes=None if first<=r['time'] else (first-r['time'])/60))
    return dict(sessions=len(days),unknown_days=sum(not d['target_known'] for d in days),total_candidates=len(rows),candidates_within_current20=sum(abs(r['current_close']-r['center'])<=20+1e-8 for r in rows),counts=counts,
        first_oracle_choice_stats=dict(current_distance=i01.describe([r['current_distance'] for r in chosen]),minutes_until_close=i01.describe([r['minutes_until_close'] for r in chosen]),
            recognition_delay_lower=i01.describe([r['recognition_delay_lower'] for r in chosen if r['recognition_delay_lower'] is not None]),
            recognition_delay_upper=i01.describe([r['recognition_delay_upper'] for r in chosen if r['recognition_delay_upper'] is not None]),
            strict_lead=i01.describe([r['strict_lead_minutes'] for r in chosen if r['strict_lead_minutes'] is not None])))


def main():
    run.verify();i01.verify();days=json.loads((run.PRIVATE/'events2026.json').read_text());archive=json.loads((i01.PRIVATE/'events.json').read_text());assert len(days)==155
    protocol=core.ROOT/'docs/NQ_I02_REJECTION_FEASIBILITY_PROTOCOL.md'
    core.save(run.OUT/'feasibility_provenance.json',dict(status='post_results_descriptive_oracle_pilot_counts_already_known',script_sha256=core.digest(Path(__file__)),protocol_sha256=core.digest(protocol),I02_source_sha256=core.digest(run.PRIVATE/'events2026.json'),I01_source_sha256=core.digest(i01.PRIVATE/'events.json'),new_fits=0,new_predictive_methods=0))
    d=pd.read_parquet(run.source.base26.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    cal=pd.read_csv(run.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    slots={day:np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]) for day,z in cal.groupby('session',sort=True)}
    full={d['day']:d for d in archive};catalogue={('I02_deduplicated','wick'):[],('I02_deduplicated','running'):[],('I01_all_horizons','wick'):[],('I01_all_horizons','running'):[]}
    for day in days:
        for r in day['candidates']:
            e=r['event'];base=dict(day=day['day'],side=r['side'],time=r['emitted_at'],current_close=r['current_close'],horizon=e['horizon'],event_id=e['id'])
            catalogue[('I02_deduplicated','wick')].append({**base,'center':e['wick']});catalogue[('I02_deduplicated','running')].append({**base,'center':r['center']})
        b=a[(a[:,1]==day['contract'])&np.isin(a[:,0],slots[day['day']])];b=b[np.argsort(b[:,0],kind='stable')]
        valid=np.isfinite(b).all(axis=1)&(b[:,7]==b[:,0]+300)&(b[:,6]>=0)&(b[:,3]>=np.maximum(b[:,2],b[:,5]))&(b[:,4]<=np.minimum(b[:,2],b[:,5]));b=b[valid]
        for e in full[day['day']]['events']:
            if e['status']!='confirmed' or e['available_at']>day['end']-3600:continue
            pub=e['available_at'];prefix=b[b[:,7]<=pub];center=float(prefix[:,3].max() if e['side']=='H' else prefix[:,4].min())
            base=dict(day=day['day'],side=e['side'],time=pub,current_close=e['confirmation_close'],horizon=e['horizon'],event_id=e['id'])
            catalogue[('I01_all_horizons','wick')].append({**base,'center':e['wick']});catalogue[('I01_all_horizons','running')].append({**base,'center':center})
    result={}
    for (universe,center),rows in catalogue.items():
        result[universe+'/'+center]=dict(with_current_distance20=summarize(days,rows,True),without_current_distance_filter=summarize(days,rows,False))
    core.save(run.OUT/'rejection_feasibility.json',dict(status='hindsight_oracle_NOT_forecast_or_attainable_winrate',results=result))
    text='# Rejets : faisabilité rétrospective,aucune prévision\n\nDiagnostic demandé APRÈSI02et après recomptagespilote connus ;pas une confirmationindépendante. Toutes155dates2026,5inconnueséchec. Couvertureprix±20ETdistancecloseconfirmant–centre<=20,cutoffend−60inchangé. SélectionORACLE utilisant lefinal,donc PAS une performance réalisable.\n\n|Catalogue/centre|Candidats|Proches<=20|H|L|Joint|Union|Hstrict|Lstrict|Jointstrict|Unionstricte|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for k,v in result.items():
        r=v['with_current_distance20'];c=r['counts'];text+='|'+k+'|'+str(r['total_candidates'])+'|'+str(r['candidates_within_current20'])+'|'+'|'.join(str(c[m])+'/155' for m in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union'])+'|\n'
    text+='\nLe catalogueI02choisitH1avantH4au mêmeinstant ;I01complet garde lesdeuxhorizonsconfirmés. Featuresindisponibles gardées dans ce diagnostic,aucunfiltre devolumecorps. Événementsetcentresne sont pasélargis après résultat. Les existencesfuture/passée/frontière peuvent sechevaucherentreplusieurscandidats ;les délaisJSONportent surlepremier candidatORACLEqui capture chaque côté,pas sur un signal exante.\n\n'
    for k,v in result.items():text+=k+' :'+json.dumps(v,ensure_ascii=False)+'\n\n'
    text+='Le plafondjoint12/155avec mèche proche ne permet pas50%pourCEcataloguesousCEScontraintes,mêmeavecchoixfutur. Cela n’invalide pas tous lesévénementspossibles nilesprévisions sanscettecondition. La proximitéest unfiltreDIAGNOSTIQUEajoutéexplicitement ;lesmétriquesprimairesI01/I02restent inchangées. Aucun nouveau fit de sélection sur ce catalogue,nouvellelargeurou seuil de distance. Il faut examinerune extension causale de l’ENSEMBLEd’événements observables avant de changer encore d’algorithme.\n'
    with (core.ROOT/'docs/NQ_I02_REJECTION_FEASIBILITY_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({k:r['with_current_distance20']['counts'] for k,r in result.items()},flush=True)


if __name__=='__main__':main()
