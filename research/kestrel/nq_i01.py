"""First two irreversible intraday signals, closed-bar replay, no fitting."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14_2026 as base26
from .nq_n14_2026_cases import cases
from .nq_c03_source import ReferenceIndex
from .nq_c03_events import EventBook
from .nq_i01_policy import PolicyState,METHODS,hour_normalizers
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_i01_2026';PRIVATE=core.ROOT/'data/databento/nq_i01_2026'
PROTOCOL=core.ROOT/'docs/NQ_I01_INTRADAY_PROTOCOL.md'


def register():
    base26.verify();paths=[Path(__file__),Path(__file__).with_name('nq_i01_policy.py'),Path(__file__).with_name('test_nq_i01.py'),Path(__file__).with_name('nq_c03_events.py'),Path(__file__).with_name('nq_c03_source.py'),PROTOCOL,base26.NEW,base26.CAL,base26.AUDIT]
    core.save(OUT/'freeze.json',dict(status='before_first_I01_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},intraday_policies=3,fixed_variants_unchanged=49,new_fits=0,end_buffer_minutes=60))


def verify():
    base26.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def evaluate_signal(r,c,daybars):
    j=0 if r['side']=='H' else 1;t=r['emitted_at'];known=c['target_known'];first=None if not known else float(c['first'][j]);error=None if not known else r['center']-float(c['target'][j])
    hit=bool(known and abs(error)<=20+1e-8);future=bool(known and first>t);past=bool(known and first<t)
    post=daybars[daybars[:,0]>t]
    return {**r,'target_known':known,'error':error,'hit':hit,'strict_hit':hit and future,'first_bar_start':first,'first_future':future,'first_past':past,'boundary':bool(known and first==t),
        'distance_current_to_center':abs(r['current_close']-r['center']),'minutes_until_close':(c['end']-t)/60,
        'recognition_delay_minutes_interval':None if not(hit and past) else [max(0,(t-first-300)/60),(t-first)/60],
        'future_lead_bar_minutes':None if not(hit and future) else (first-t)/60,
        'future_level_contact':bool(len(post) and np.any((post[:,4]<=r['center'])&(post[:,3]>=r['center']))),
        'future_zone_contact':bool(len(post) and np.any((post[:,4]<=r['center']+20)&(post[:,3]>=r['center']-20)))}


def prepare():
    verify();cc={c['day']:c for c in cases() if c['clock']=='00:00' and c['day']>='2025-01-01'}
    d=pd.read_parquet(base26.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)]);a=a[np.argsort(a[:,0],kind='stable')]
    cal=pd.read_csv(base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);refs=ReferenceIndex(a,cal)
    history=[];ledger=[];event_archive=[];normalizers=[]
    for day,z in cal.groupby('session',sort=True):
        if day not in cc:continue
        c=cc[day];start=float(z.s.min());end=float(z.e.max());expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()])
        b=refs.bycontract.get(c['contract'],np.empty((0,8)));b=b[(b[:,0]>=start)&(b[:,0]<end)];b=b[np.isin(b[:,0],expected)]
        lookup={float(r[0]):r for r in b};past=history[-20:];assert all(r['end']<start for r in past)
        norm,counts=hour_normalizers(history,start)
        if day.startswith('2026'):
            normalizers.append(dict(day=day,source_days=[r['day'] for r in past],max_source_end=max((r['end'] for r in past),default=None),values=norm,counts=counts))
            book=EventBook(core.stamp(day,'00:00'),c['scale']);state=PolicyState(end);high=low=None
            for t in expected:
                raw=lookup.get(float(t));valid=bool(raw is not None and np.isfinite(raw).all() and raw[7]<=t+300 and raw[7]>=t+300 and raw[6]>=0 and raw[3]>=max(raw[2],raw[5]) and raw[4]<=min(raw[2],raw[5]))
                bar=raw[[2,3,4,5]] if valid else None
                if valid:
                    high=float(raw[3]) if high is None else max(high,float(raw[3]));low=float(raw[4]) if low is None else min(low,float(raw[4]))
                n=len(book.events);book.step(float(t),bar,{h:refs.get(h,float(t),c['contract']) for h in [1,4]})
                for e in book.events[n:]:
                    hour=pd.Timestamp(t,unit='s',tz='UTC').tz_convert('America/New_York').hour;v=norm[hour]
                    e.update(sweep_volume=float(raw[6]),hour_NY=hour,normalizer=v,normalizer_n=counts[hour],effort_ratio=None if v is None else float(raw[6]/v),body_fraction=float(abs(raw[5]-raw[2])/(raw[3]-raw[4])) if raw[3]>raw[4] else 1.,normalizer_max_source_end=max((r['end'] for r in past),default=None))
                confirmed=[e for e in book.events if e.get('available_at')==t+300 and e['status']=='confirmed']
                if valid:state.step(confirmed,float(t+300),float(raw[5]),high,low)
            for method in METHODS:
                signals={s:evaluate_signal(r,c,b) for s,r in state.signals[method].items()};assert len(signals)<=2
                ledger.append(dict(day=day,method=method,target_known=c['target_known'],session_end=end,signals=signals))
            event_archive.append(dict(day=day,contract=c['contract'],session_start=start,session_end=end,events=book.events))
            if len(event_archive)%25==0:print('I01 sessions',len(event_archive),flush=True)
        # Label/source certification enters only after this day has ended.
        if c['target_known']:
            valid=b[np.isfinite(b).all(axis=1)&(b[:,6]>=0)&(b[:,7]<=end)]
            hours=pd.to_datetime(valid[:,0],unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy()
            volumes={int(h):float(np.median(valid[hours==h,6])) for h in np.unique(hours)}
            history.append(dict(day=day,end=end,contract=c['contract'],volumes=volumes))
    assert len(ledger)==465
    core.save(PRIVATE/'signals.json',ledger);core.save(PRIVATE/'events.json',event_archive);core.save(PRIVATE/'normalizers.json',normalizers)
    core.save(OUT/'run.json',dict(sessions=155,policies=3,unknown_days=sum(not c['target_known'] for d,c in cc.items() if d.startswith('2026')),max_signals_per_policy_day=max(len(r['signals']) for r in ledger),freeze_sha256=core.digest(OUT/'freeze.json'),new_fits=0))
    print('I01 prepared155sessions, state cap2')


def value(r,key):
    ss=r['signals'];hit={s:bool(ss.get(s,{}).get('hit',False)) for s in ['H','L']};future={s:bool(ss.get(s,{}).get('strict_hit',False)) for s in ['H','L']}
    return dict(H=hit['H'],L=hit['L'],joint=all(hit.values()),union=any(hit.values()),strict_H=future['H'],strict_L=future['L'],strict_joint=all(future.values()),strict_union=any(future.values()))[key]


def describe(values):
    return dict(n=len(values),quantiles0_25_50_75_90_100=np.quantile(values,[0,.25,.5,.75,.9,1]).tolist(),mean=float(np.mean(values))) if values else dict(n=0)


def report():
    verify();rows=json.loads((PRIVATE/'signals.json').read_text());result={};paired={}
    for method in METHODS:
        rr=[r for r in rows if r['method']==method];ss=[s for r in rr for s in r['signals'].values()];both=sum(len(r['signals'])==2 for r in rr)
        captures={k:sum(value(r,k) for r in rr) for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union']}
        emitted={side:sum(side in r['signals'] for r in rr) for side in ['H','L']}
        result[method]=dict(sessions=len(rr),signals=len(ss),emitted=emitted,both_emitted=both,any_emitted=sum(bool(r['signals']) for r in rr),unknown_days=sum(not r['target_known'] for r in rr),captures=captures,
            rates={k:v/len(rr) for k,v in captures.items()},conditional={**{s:captures[s]/emitted[s] if emitted[s] else None for s in ['H','L']},'joint':captures['joint']/both if both else None},
            errors={s:describe([abs(r['signals'][s]['error']) for r in rr if s in r['signals'] and r['target_known']]) for s in ['H','L']},
            distance_current=describe([r['distance_current_to_center'] for r in ss]),minutes_until_close=describe([r['minutes_until_close'] for r in ss]),
            recognized_past=sum(r['hit'] and r['first_past'] for r in ss),boundary_captures=sum(r['hit'] and r['boundary'] for r in ss),
            recognition_delay_lower=describe([r['recognition_delay_minutes_interval'][0] for r in ss if r['recognition_delay_minutes_interval'] is not None]),
            recognition_delay_upper=describe([r['recognition_delay_minutes_interval'][1] for r in ss if r['recognition_delay_minutes_interval'] is not None]),
            strict_lead=describe([r['future_lead_bar_minutes'] for r in ss if r['future_lead_bar_minutes'] is not None]),
            future_contacts=sum(r['future_level_contact'] for r in ss),future_zone_contacts=sum(r['future_zone_contact'] for r in ss))
    for ref in ['first_rejection','matched_running_extreme']:
        for k in ['joint','union','strict_joint','strict_union']:
            paired[ref+'/'+k]=contrast([{**r,'strict_joint':value(r,k)} for r in rows if r['method']=='effort_rejection'],[{**r,'strict_joint':value(r,k)} for r in rows if r['method']==ref])
    core.save(OUT/'evaluation.json',dict(status='intraday2026_development_first_frozen_attempt_not_live',results=result,paired=paired))
    text='# I01 — deux signaux intraday maximum,2026réutilisé\n\n155séances2janvier–6août,5ciblesinconnues en échec. PremierdéclenchementH/Lirrévocable,confirmation5min,aucuneémission aprèsend−60min. Volume total agrégé,pas deltaagresseur. Trois politiques,aucun fit ou réglage après score.\n\n|Politique|Signaux|JoursH/L/deux|H|L|Joint|Union|Hstrict|Lstrict|Jointstrict|Unionstricte|\n|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for m,z in result.items():text+='|'+m+'|'+str(z['signals'])+'|'+str(z['emitted']['H'])+'/'+str(z['emitted']['L'])+'/'+str(z['both_emitted'])+'|'+'|'.join(str(z['captures'][k])+'/155' for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union'])+'|\n'
    for m,z in result.items():text+='\n'+m+' :'+json.dumps({k:z[k] for k in ['conditional','recognized_past','boundary_captures','distance_current','minutes_until_close','recognition_delay_lower','recognition_delay_upper','strict_lead','errors','future_contacts','future_zone_contacts']},ensure_ascii=False)+'\n'
    for k,x in paired.items():text+=f"\nEffort moins{k}:{x['delta_count']:+d}/155,{100*x['delta_rate']:+.2f}pp,IC95%[{100*x['ci95'][0]:+.2f};{100*x['ci95'][1]:+.2f}].\n"
    text+='\nLe témoin extrême courant reprend les mêmes instants et côtés ;il teste le prix,pas une politiqueautonome de timing. Premierrejet est autonome. La capturecomplète peut reconnaître un extrême déjàpassé ;strict exige premièrebougie finale APRÈS émission,frontière exclue. Les délais sont des bornes5min,pas des ticks. Les distancescourantes ettempsrestants empêchent de présenter une annonce tardive comme anticipation. Sourcesetméthodesdiffèrent du protocolefixeN14/C05 ;pas de confirmationindépendante,de50%garanti,d’alertes ou deproduction.\n'
    with (core.ROOT/'docs/NQ_I01_2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:{'signals':z['signals'],**z['captures']} for m,z in result.items()},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','report']);a=p.parse_args();globals()[a.action]()
