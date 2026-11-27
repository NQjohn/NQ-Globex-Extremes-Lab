"""NQ only, fixed18h/00h joint forecasts. Fenced2017-2024 data; no signal inputs."""
from pathlib import Path
import argparse
import json
import math
import numpy as np
import pandas as pd
from .extremes_joint import ROOT,stamp,daykeys,digest
from .joint_rectangle import maximum_rectangle

LAB=Path('D:/Projets/nq_globex_extreme_lab')
DATA=LAB/'data/processed/databento_5m_all_contracts_2017_2024.parquet'
CAL=LAB/'configs/cme_nq_calendar_2017_2024_v2.csv'
OUT=ROOT/'research/kestrel/nq_n01_20261126';PRIVATE=ROOT/'data/databento/nq_n01_20261126'
METHODS=['median','joint_global','joint_context','joint_kernel']

def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2,allow_nan=False)

def grouped(a):
    k=daykeys(a[:,0]);cuts=np.r_[0,np.flatnonzero(k[1:]!=k[:-1])+1,len(a)]
    return {k[i]:a[i:j] for i,j in zip(cuts[:-1],cuts[1:])}

def contract_plan(groups,days=None):
    out={};previous=None;observed=iter(sorted(groups));nextday=next(observed,None)
    for day in (sorted(groups) if days is None else sorted(days)):
        while nextday is not None and nextday<day:
            previous=groups[nextday];nextday=next(observed,None)
        out[day]=None if previous is None else max(np.unique(previous[:,1]),key=lambda c:(previous[previous[:,1]==c,6].sum(),-c))
    return out

def prefix(a,freeze):return a[a[:,7]<=freeze]

def epoch_seconds(values):
    # pandas3 may infer microseconds for ISO strings without fractional seconds.
    return pd.DatetimeIndex(pd.to_datetime(values,utc=True)).as_unit('ns').asi8/1e9

def cohort(day):return 'initial' if day<'2021-01-01' else 'validation' if day<'2024-01-01' else 'evaluation'

def predict(pool,x,scale,anchor,past,method):
    pool=pool[-252:];weights=np.ones(len(pool))
    if method in ['joint_context','joint_kernel']:
        xx=np.array([r['x'] for r in pool]);sd=xx.std(axis=0);sd[sd<1e-9]=1
        distance=np.sum(((xx-x)/sd)**2,axis=1);ii=np.argsort(distance,kind='stable')[:75]
        pool=[pool[i] for i in ii];weights=np.ones(len(ii))
        if method=='joint_kernel':
            positive=distance[ii][distance[ii]>1e-12];h=float(np.median(positive)) if len(positive) else 1.
            weights=np.exp(-.5*distance[ii]/max(h,1e-9))
    future=anchor+np.array([r['y'] for r in pool])*scale
    full=future.copy()
    if past is not None:full[:,0]=np.maximum(full[:,0],past[0]);full[:,1]=np.minimum(full[:,1],past[1])
    if method=='median':
        levels=np.round(np.median(full,axis=0)/.25)*.25
        mass=float(np.mean(np.all(abs(full-levels)<=20+1e-8,axis=1)))
    else:
        levels,mass=maximum_rectangle(full,20,.25,weights,enforce_order=True)
        if past is not None:
            levels[0]=max(levels[0],past[0]);levels[1]=min(levels[1],past[1])
            mass=float(np.sum(weights*np.all(abs(full-levels)<=20+1e-8,axis=1))/weights.sum())
    return levels,mass

def prepare():
    d=pd.read_parquet(DATA)
    assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC'),'Final-test fence'
    assert np.all(d.available_at>=d.bar_end) and np.all(d.bar_end>=d.timestamp+pd.Timedelta(minutes=5))
    a=np.column_stack([epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),epoch_seconds(d.available_at)])
    a=a[np.argsort(a[:,0],kind='stable')];g=grouped(a)
    bycontract={cid:a[a[:,1]==cid] for cid in np.unique(a[:,1])}
    calendar=pd.read_csv(CAL);calendar['start_epoch']=epoch_seconds(calendar.start);calendar['end_epoch']=epoch_seconds(calendar.end)
    plan=contract_plan(g,calendar.session.unique())
    histories={c:[] for c in ['18:00','00:00']};ranges=[];ledger=[];audit=[]
    for day,cc in calendar.groupby('session',sort=True):
        start=float(cc.start_epoch.min());end=float(cc.end_epoch.max());cid=plan.get(day)
        b=g.get(day,a[:0]);b=b[b[:,1]==cid] if cid is not None else a[:0]
        b=b[(b[:,0]>=start)&(b[:,0]<end)]
        expected=np.concatenate([np.arange(z.start_epoch,z.end_epoch,300) for z in cc.itertuples()])
        missing=len(np.setdiff1d(expected,b[:,0]));extra=len(np.setdiff1d(b[:,0],expected))
        known=bool(cc.verified.all() and len(b) and missing==0 and len(np.unique(b[:,0]))==len(b)
            and np.isfinite(b).all() and np.all(b[:,3]>=np.maximum(b[:,2],b[:,5])) and np.all(b[:,4]<=np.minimum(b[:,2],b[:,5])))
        target=np.array([b[:,3].max(),b[:,4].min()]) if known else None
        first=np.array([b[np.flatnonzero(b[:,col]==target[i])[0],0] for i,col in enumerate([3,4])]) if known else None
        scale=float(np.median(ranges[-20:])) if len(ranges)>=20 else np.nan
        record=dict(day=day,calendar_verified=bool(cc.verified.all()),target_known=known,missing_slots=int(missing),extra_slots=int(extra),contract=None if cid is None else int(cid))
        audit.append(record);pending={}
        for clock in histories:
            freeze=stamp(day,clock);contract_bars=bycontract.get(cid,a[:0])
            recent=contract_bars[(contract_bars[:,7]<=freeze)&(contract_bars[:,7]>=freeze-4*86400)]
            current=prefix(b,freeze)
            # All identities and prices here are known at freeze, including on target-unknown days.
            anchor=float(recent[-1,5]) if len(recent) else None
            age=None if not len(recent) else float(freeze-recent[-1,7])
            prior=recent[recent[:,7]<=start]
            prior_window=None
            if len(prior):
                lastday=daykeys([prior[-1,0]])[0];prior_window=prior[daykeys(prior[:,0])==lastday]
            window=prior_window if clock=='18:00' else current
            features_ok=bool(anchor is not None and len(window) if window is not None else False)
            features_ok=bool(features_ok and prior_window is not None and len(prior_window) and np.isfinite(scale) and scale>0 and (clock=='18:00' or age<=300))
            x=None;past=None
            if clock=='00:00' and len(current):past=np.array([current[:,3].max(),current[:,4].min()])
            if features_ok:
                old=recent[recent[:,7]<=recent[-1,7]-3600];speed=(anchor-old[-1,5])/scale if len(old) else 0.
                x=np.array([(anchor-window[0,2])/scale,(window[:,3].max()-window[:,4].min())/scale,(anchor-window[:,4].min())/scale,
                    speed,math.log(scale/anchor),(anchor-prior_window[:,3].max())/scale,(anchor-prior_window[:,4].min())/scale])
            future_b=b[b[:,0]>=freeze]
            future_target=np.array([future_b[:,3].max(),future_b[:,4].min()]) if known and len(future_b) else None
            if features_ok and future_target is not None:pending[clock]=dict(x=x,y=(future_target-anchor)/scale)
            for method in METHODS:
                ready=features_ok and len(histories[clock])>=60
                levels=mass=None
                if ready:levels,mass=predict(histories[clock],x,scale,anchor,past,method)
                elif anchor is not None and np.isfinite(scale):levels=np.round((anchor+np.array([.5,-.5])*scale)/.25)*.25
                error=None if levels is None or not known else abs(levels-target)
                future_error=None if levels is None or future_target is None else abs(levels-future_target)
                hit=[False,False] if error is None else (error<=20+1e-8).tolist()
                both_future=bool(known and np.all(first>freeze));boundary=bool(known and np.any(first==freeze))
                # Exclude the boundary5m bar from future contacts; OHLC contact, not exact trade-path proof.
                post=future_b[future_b[:,0]>freeze]
                level_touch=[];zone_touch=[]
                for i in range(2):
                    level_touch.append(bool(levels is not None and len(post) and np.any((post[:,4]<=levels[i]+1e-8)&(post[:,3]>=levels[i]-1e-8))))
                    zone_touch.append(bool(levels is not None and len(post) and np.any((post[:,4]<=levels[i]+20+1e-8)&(post[:,3]>=levels[i]-20-1e-8))))
                ledger.append(dict(day=day,cohort=cohort(day),clock=clock,method=method,contract=None if cid is None else int(cid),
                    levels=None if levels is None else levels.tolist(),publication_utc=pd.Timestamp(freeze,unit='s',tz='UTC').isoformat(),
                    anchor=anchor,anchor_age_seconds=age,training_concentration=mass,confidence='unverified',forecast=bool(ready),
                    fallback_or_abstention=not ready,target_known=known,calendar_verified=record['calendar_verified'],
                    error=None if error is None else error.tolist(),hit=hit,diagnostic_joint=bool(all(hit)),
                    joint=bool(ready and all(hit)),strict_joint=bool(ready and all(hit) and both_future),
                    first_H_future=bool(known and first[0]>freeze),first_L_future=bool(known and first[1]>freeze),
                    both_future=both_future,boundary=boundary,future_joint=bool(ready and future_error is not None and np.all(future_error<=20+1e-8)),
                    level_touch=level_touch,zone_touch=zone_touch))
        for clock,r in pending.items():histories[clock].append(r)
        if known:ranges.append(float(target[0]-target[1]))
    assert sum(r['target_known'] for r in audit)>1000,'Stop: source/calendar alignment requires audit, not a zero-target backtest'
    dev=[r for r in ledger if r['cohort']!='evaluation'];ev=[r for r in ledger if r['cohort']=='evaluation']
    save(PRIVATE/'development.json',dev);save(PRIVATE/'evaluation_private.json',ev)
    save(OUT/'data_audit.json',dict(price_path=str(DATA),price_sha256=digest(DATA),calendar_path=str(CAL),calendar_sha256=digest(CAL),
        rows=len(a),period=[str(d.timestamp.min()),str(d.timestamp.max())],eligible_sessions=len(audit),
        known_targets=sum(r['target_known'] for r in audit),unverified_calendar_sessions=sum(not r['calendar_verified'] for r in audit),
        missing_slot_sessions=sum(r['missing_slots']>0 for r in audit),extra_slot_sessions=sum(r['extra_slots']>0 for r in audit),
        duplicate_time_instrument=int(d.duplicated(['timestamp','instrument_id']).sum()),availability_equals_bar_end=bool(np.all(d.available_at==d.bar_end)),
        source_sha256=digest(Path(__file__)),optimizer_sha256=digest(Path(__file__).with_name('joint_rectangle.py')),
        protocol_sha256=digest(ROOT/'docs/NQ_N01_PROTOCOL.md'),designated_NQ2025_holdout_price_rows_read=0,
        all_2025plus_globally_unseen=False,known_exposure_note='Preexisting Kestrel fixtures expose November2026; final holdout must be scoped before future use',
        sessions=audit))
    print(json.dumps(dict(eligible_sessions=len(audit),known_targets=sum(r['target_known'] for r in audit),development_rows=len(dev),sealed_evaluation_rows=len(ev)),indent=2))

def metrics(rows):
    n=len(rows);weeks={};ids=[]
    for r in rows:
        iso=pd.Timestamp(r['day']).isocalendar();key=(iso.year,iso.week)
        if key not in weeks:weeks[key]=len(weeks)
        ids.append(weeks[key])
    ids=np.array(ids);nw=len(weeks);rng=np.random.default_rng(26011)
    boot=((rng.integers(nw,size=(2000,(nw+3)//4))[:,:,None]+np.arange(4))%nw).reshape(2000,-1)[:,:nw]
    denominator=np.bincount(ids,minlength=nw)
    out=dict(sessions=n,forecasts=sum(r['forecast'] for r in rows),abstentions=sum(not r['forecast'] for r in rows),
        diagnostic_pairs=sum(r['levels'] is not None for r in rows),unknown_targets=sum(not r['target_known'] for r in rows),weeks=nw)
    for key in ['joint','strict_joint','diagnostic_joint','future_joint','both_future','first_H_future','first_L_future','boundary']:
        values=np.array([r[key] for r in rows],float);weekly=np.bincount(ids,weights=values,minlength=nw)
        ratio=weekly[boot].sum(axis=1)/denominator[boot].sum(axis=1)
        out[key]=dict(count=int(values.sum()),rate=float(values.mean()),ci95=np.quantile(ratio,[.025,.975]).tolist())
        if key=='strict_joint':out['weekly_predictive_joint_counts']=weekly.astype(int).tolist()
    nf=out['forecasts'];out['forecast_frequency']=nf/n;out['conditional_joint']=out['joint']['count']/nf if nf else None
    out['conditional_predictive_joint']=out['strict_joint']['count']/nf if nf else None
    for i,side in enumerate(['H','L']):
        out[side]=dict(captures=sum(r['forecast'] and r['hit'][i] for r in rows),
            price_capture_rate=sum(r['forecast'] and r['hit'][i] for r in rows)/n,
            anticipated_captures=sum(r['forecast'] and r['hit'][i] and r['first_'+side+'_future'] for r in rows),
            future_level_contacts=sum(r['level_touch'][i] for r in rows),future_zone_contacts=sum(r['zone_touch'][i] for r in rows))
        errors=[r['error'][i] for r in rows if r['forecast'] and r['error'] is not None]
        out[side]['error_n']=len(errors);out[side]['error_quantiles']=np.quantile(errors,[0,.25,.5,.75,.9,1]).tolist() if errors else []
    return out

def summarize_rows(rows):
    return {clock+'/'+method:metrics([r for r in rows if r['clock']==clock and r['method']==method]) for clock in ['18:00','00:00'] for method in METHODS}

def select():
    rows=json.loads((PRIVATE/'development.json').read_text(encoding='utf-8'));rows=[r for r in rows if r['cohort']=='validation']
    results=summarize_rows(rows);choice={}
    for clock in ['18:00','00:00']:
        choice[clock]=max(METHODS,key=lambda m:(results[clock+'/'+m]['strict_joint']['rate'],-METHODS.index(m)))
    save(OUT/'selection.json',dict(status='frozen_before2024_metrics',validation=results,choices=choice,source_sha256=digest(Path(__file__)),optimizer_sha256=digest(Path(__file__).with_name('joint_rectangle.py'))))
    print(json.dumps(dict(choices=choice,validation={k:dict(joint=v['joint']['rate'],predictive=v['strict_joint']['rate']) for k,v in results.items()}),indent=2))

def evaluate():
    selection=json.loads((OUT/'selection.json').read_text(encoding='utf-8'))
    assert selection['source_sha256']==digest(Path(__file__)) and selection['optimizer_sha256']==digest(Path(__file__).with_name('joint_rectangle.py'))
    rows=json.loads((PRIVATE/'evaluation_private.json').read_text(encoding='utf-8'));results=summarize_rows(rows)
    save(OUT/'evaluation.json',dict(status='reused2024_development_not_independent_final_test',results=results,selection_sha256=digest(OUT/'selection.json'),designated_holdout_rows_read=0))
    print(json.dumps({k:dict(joint=v['joint']['rate'],predictive=v['strict_joint']['rate'],H=v['H']['price_capture_rate'],L=v['L']['price_capture_rate'],n=v['sessions']) for k,v in results.items()},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();a=p.add_mutually_exclusive_group(required=True);a.add_argument('--prepare',action='store_true');a.add_argument('--select',action='store_true');a.add_argument('--evaluate',action='store_true');args=p.parse_args()
    if args.prepare:prepare()
    if args.select:select()
    if args.evaluate:evaluate()
