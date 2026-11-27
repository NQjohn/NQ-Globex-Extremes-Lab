"""One bounded chronological TIME/PATH close-target classifier experiment."""
import argparse
import hashlib
import json
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits
from .features import candidates,closed_pool,weighted_quantile

ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;PRIVATE=OUT/'.private'
LEGACY=Path('D:/Projets/Kestrel/source/data/databento')
CACHE=LEGACY/'nq_i05_2026/selected_contract_1min_2020_2025.parquet'
META=LEGACY/'nq_i02_2026/development_events.json';NORMS=LEGACY/'nq_i05_2026/normalizers.json'
CAL=ROOT/'research/kestrel/nq_n14_2026_authorized/calendar.csv'
PROTOCOL=ROOT/'docs/PARALLEL_SELECTIVE_DETECTION_20261127.md'
PARAMS=dict(loss='log_loss',learning_rate=.05,max_iter=80,max_leaf_nodes=7,min_samples_leaf=100,l2_regularization=10,max_bins=64,early_stopping=False,random_state=271127)


def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()


def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2,allow_nan=False)


def epoch(x):return pd.DatetimeIndex(pd.to_datetime(x,utc=True)).as_unit('ns').asi8/1e9


def register():
    PRIVATE.mkdir(exist_ok=True,parents=True)
    paths=[Path(__file__),OUT/'features.py',OUT/'test_selective.py',PROTOCOL,CACHE,META,NORMS,CAL]
    save(OUT/'freeze.json',dict(status='before_first_classifier_fit_or_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):digest(p) for p in paths},params=HistGradientBoostingClassifier(**PARAMS).get_params(),sklearn=sklearn.__version__,q=.99,threshold_freeze='monthly_before_first_session_open',methods=['TIME','PATH'],new_methods=2,no2026=True))


def verify():
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert digest(p)==h,p


def build():
    verify();original=[d for d in json.loads(META.read_text()) if '2020-01-01'<=d['day']<'2024-01-01'];norm={d['day']:d for d in json.loads(NORMS.read_text())};assert [d['day'] for d in original]==sorted(set(d['day'] for d in original))
    df=pd.read_parquet(CACHE,filters=[('timestamp','<',pd.Timestamp('2024-01-01',tz='UTC'))],columns=['timestamp','instrument_id','open','high','low','close','volume','available_at']);df['t']=epoch(df.timestamp);df['av']=epoch(df.available_at);groups={cid:z.set_index('t') for cid,z in df.groupby('instrument_id',sort=False)};del df
    cal=pd.read_csv(CAL);cal['s']=epoch(cal.start);cal['e']=epoch(cal.end);calendar={d:z for d,z in cal.groupby('session',sort=True)}
    days=[];records=[];begin=0
    for d in original:
        n=norm[d['day']];assert n['D20_max_end'] is None or n['D20_max_end']<d['start'];assert n['volume_max_end'] is None or n['volume_max_end']<d['start']
        expected=np.concatenate([np.arange(r.s,r.e,60) for r in calendar[d['day']].itertuples()]);b=groups[d['contract']].reindex(expected);a=np.column_stack([expected,b[['open','high','low','close','volume','av']].to_numpy(float)])
        rr,quality=candidates(a,expected,d['start'],d['end'],n['D20'],n['hour_values'])
        # All current truth is attached after feature enumeration.
        valid=np.isfinite(a).all(axis=1)&(a[:,6]==expected+60)&(a[:,5]>=0)&(a[:,2]>=np.maximum(a[:,1],a[:,4]))&(a[:,3]<=np.minimum(a[:,1],a[:,4]))&(a[:,2]>=a[:,3]);first1m=None
        if d['target_known'] and valid.all():
            target=[float(a[:,2].max()),float(a[:,3].min())];ff=[float(expected[np.flatnonzero(a[:,2]==target[0])[0]]),float(expected[np.flatnonzero(a[:,3]==target[1])[0]])]
            if np.array_equal(target,d['target']) and np.array_equal(np.floor(np.array(ff)/300)*300,d['first']):first1m=ff
        for r in rr:r['y']=int(abs(r['center']-d['target'][r['side']])<=10+1e-8) if d['target_known'] else -1
        records.extend(rr);stop=begin+len(rr);days.append(dict(day=d['day'],start=d['start'],end=d['end'],contract=d['contract'],known=d['target_known'],target=d['target'],first5m=d['first'],first1m=first1m,begin=begin,stop=stop,quality=quality));begin=stop
        if len(days)%200==0:print('SD build',len(days),d['day'],begin,flush=True)
    arrays={k:np.asarray([r[k] for r in records],dtype=float if k in ['pub','center','scale','x'] else np.int8) for k in ['x','side','pub','center','scale','y']}
    with (PRIVATE/'features.npz').open('xb') as f:np.savez_compressed(f,**arrays)
    save(PRIVATE/'days.json',days);save(OUT/'build_manifest.json',dict(days=len(days),validation_days=sum(d['day']>='2021-01-01' for d in days),candidates=len(records),features_sha256=digest(PRIVATE/'features.npz'),days_sha256=digest(PRIVATE/'days.json'),no2026_prices_read=True))
    print('SD feature build complete',len(days),len(records),flush=True)


def day_view(d,arrays):
    r=dict(d);sl=slice(d['begin'],d['stop']);r.update({k:v[sl] for k,v in arrays.items()});return r


def transform(x,method):
    if method=='PATH':return x
    z=np.zeros_like(x);z[:,:3]=x[:,:3];return z


def fit(days,cutoff,side,method):
    pool=closed_pool(days,cutoff,side);meta=dict(cutoff=cutoff,days=[d['day'] for d in pool],latest_end=max((d['end'] for d in pool),default=None),ready=False)
    positive=sum(np.any(d['y'][d['side']==side]==1) for d in pool);negative=sum(np.any(d['y'][d['side']==side]==0) for d in pool);meta.update(positive_days=int(positive),negative_days=int(negative))
    if len(pool)<120 or positive<20 or negative<20:return None,meta
    xx=[];yy=[];ww=[]
    for d in pool:
        take=d['side']==side;xx.append(d['x'][take]);yy.append(d['y'][take]);ww.append(np.full(int(take.sum()),1/take.sum()))
    x=np.concatenate(xx);y=np.concatenate(yy);weights=np.concatenate(ww);assert abs(weights.sum()-len(pool))<1e-8
    with threadpool_limits(limits=1):model=HistGradientBoostingClassifier(**PARAMS).fit(transform(x,method),y,sample_weight=weights)
    meta.update(ready=True,rows=len(y),weight_sum=float(weights.sum()));return model,meta


def threshold(bank,cutoff,side,method):
    pool=[d for d in bank if d['end']<cutoff and len(d['scores'].get((method,side),[]))][-252:]
    meta=dict(days=[d['day'] for d in pool],latest_end=max((d['end'] for d in pool),default=None),ready=len(pool)>=60)
    if len(pool)<60:return None,meta
    scores=[d['scores'][(method,side)] for d in pool];weights=[np.full(len(s),1/len(s)) for s in scores];return weighted_quantile(np.concatenate(scores),np.concatenate(weights)),meta


def summarize(rows):
    weeks=sorted(set(str(pd.Timestamp(r['day']).to_period('W-SUN')) for r in rows));result={};weekly={}
    for method in ['TIME','PATH']:
        rr=[r for r in rows if r['method']==method];flat=[s for d in rr for s in d['signals']];n=len(flat);known=[s for s in flat if s['error'] is not None];ww={w:dict(signals=0,correct=0) for w in weeks}
        for d in rr:
            w=str(pd.Timestamp(d['day']).to_period('W-SUN'));ww[w]['signals']+=len(d['signals']);ww[w]['correct']+=sum(s['hit10'] for s in d['signals'])
        counts={}
        for half in [10,20]:
            H=L=J=U=SH=SL=SJ=SU=0
            for d in rr:
                hh={s['side']:s['hit'+str(half)] for s in d['signals']};ff={s['side']:s['hit'+str(half)] and s['timing']=='anticipation' for s in d['signals']};h=bool(hh.get(0));l=bool(hh.get(1));sh=bool(ff.get(0));sl=bool(ff.get(1));H+=h;L+=l;J+=h and l;U+=h or l;SH+=sh;SL+=sl;SJ+=sh and sl;SU+=sh or sl
            correct=H+L;p=correct/n if n else None;ci=None
            if n:
                z=1.95996398454;den=1+z*z/n;mid=(p+z*z/2/n)/den;span=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/den;ci=[mid-span,mid+span]
            counts[str(half)]=dict(correct=correct,false_or_unverified=n-correct,precision=p,Wilson95=ci,correct_per_week=correct/len(weeks),H=H,L=L,joint=J,union=U,strict_H=SH,strict_L=SL,strict_joint=SJ,strict_union=SU)
        stat=lambda x:dict(n=len(x),mean=float(np.mean(x)) if x else None,median=float(np.median(x)) if x else None)
        result[method]=dict(n_days=len(rr),signals=n,no_signal_days=sum(not d['signals'] for d in rr),weeks=len(weeks),weeks_without_signal=sum(d['signals']==0 for d in ww.values()),counts=counts,signal_timing={t:sum(s['timing']==t for s in flat) for t in ['anticipation','near_formation','late_confirmation','uncertified']},correct_signal_timing={t:sum(s['timing']==t and s['hit10'] for s in flat) for t in ['anticipation','near_formation','late_confirmation','uncertified']},median_minutes_to_close=stat([s['minutes_to_close'] for s in flat]),error_points=stat([abs(s['error']) for s in known]),error_ticks=stat([abs(s['error'])/.25 for s in known]),error_bps=stat([abs(s['error'])/s['center']*10000 for s in known]),error_D20=stat([abs(s['error'])/s['scale'] for s in known]),missing_error_targets=n-len(known),weekly=ww)
        weekly[method]=ww
    rng=np.random.default_rng(271127);diff=[]
    for draw in rng.integers(0,len(weeks),size=(2000,len(weeks))):
        totals={m:(sum(weekly[m][weeks[i]]['correct'] for i in draw),sum(weekly[m][weeks[i]]['signals'] for i in draw)) for m in weekly}
        if all(v[1] for v in totals.values()):diff.append(totals['PATH'][0]/totals['PATH'][1]-totals['TIME'][0]/totals['TIME'][1])
    ci=np.quantile(diff,[.025,.975]).tolist() if len(diff)>=100 else None;p=result['PATH']['counts']['10'];passed=p['correct']>=25 and p['Wilson95'] is not None and p['Wilson95'][0]>.5 and ci is not None and ci[0]>0
    return dict(results=result,precision_delta_CI95=ci,bootstrap_defined=len(diff),gate_passed=passed,no2026_evaluation=True,development_reused=True)


def prepare():
    verify();manifest=json.loads((OUT/'build_manifest.json').read_text());assert manifest['features_sha256']==digest(PRIVATE/'features.npz') and manifest['days_sha256']==digest(PRIVATE/'days.json')
    arrays=dict(np.load(PRIVATE/'features.npz'));meta_days=json.loads((PRIVATE/'days.json').read_text());days=[day_view(d,arrays) for d in meta_days];assert [d['day'] for d in days]==sorted(set(d['day'] for d in days))
    month=None;models={};limits={};archive=[];bank=[];rows=[];raw=np.full((len(arrays['y']),2),np.nan)
    for d in days:
        if month!=d['day'][:7]:
            month=d['day'][:7];record=dict(month=month,cutoff=d['start'],models={},thresholds={});models={};limits={}
            for method in ['TIME','PATH']:
                for side in [0,1]:
                    key=(method,side);models[key],fm=fit(days,d['start'],side,method);limits[key],tm=threshold(bank,d['start'],side,method);assert fm['latest_end'] is None or fm['latest_end']<d['start'];assert tm['latest_end'] is None or tm['latest_end']<d['start'];record['models'][str(key)]=fm;record['thresholds'][str(key)]=dict(value=limits[key],**tm)
            archive.append(record);print('SD month',month,'ready',sum(v is not None for v in models.values()),'thresholds',sum(v is not None for v in limits.values()),flush=True)
        scored=dict(day=d['day'],end=d['end'],scores={})
        for method_index,method in enumerate(['TIME','PATH']):
            signals=[];diagnostic=[]
            for side in [0,1]:
                key=(method,side);take=d['side']==side;ids=np.flatnonzero(take);model=models.get(key);limit=limits.get(key)
                if model is None or not len(ids):continue
                with threadpool_limits(limits=1):scores=model.predict_proba(transform(d['x'][take],method))[:,1]
                scored['scores'][key]=scores;raw[d['begin']+ids,method_index]=scores
                diagnostic.append(dict(side=side,raw_min=float(scores.min()),raw_max=float(scores.max()),threshold=limit,rows=len(scores)))
                if limit is None:continue
                selected=np.flatnonzero(scores>limit)
                if not len(selected):continue
                i=int(ids[selected[0]]);center=float(d['center'][i]);pub=float(d['pub'][i]);known=d['known'];error=center-d['target'][side] if known else None;first=d['first1m'];delay=None if first is None else (pub-first[side])/60;timing='uncertified' if delay is None else 'anticipation' if delay<0 else 'near_formation' if delay<=5 else 'late_confirmation'
                signals.append(dict(side=side,center=center,current_close=center,emitted_at=pub,score=float(scores[selected[0]]),threshold=limit,error=error,scale=float(d['scale'][i]),hit10=bool(known and abs(error)<=10+1e-8),hit20=bool(known and abs(error)<=20+1e-8),timing=timing,delay_minutes=delay,minutes_to_close=(d['end']-pub)/60,refit_month=month))
            assert len(signals)<=2 and len({s['side'] for s in signals})==len(signals)
            rows.append(dict(day=d['day'],method=method,signals=signals,score_range=diagnostic,known_target=d['known']))
        bank.append(scored)
    save(PRIVATE/'signals_pre2026.json',rows)
    with (PRIVATE/'raw_scores.npz').open('xb') as f:np.savez_compressed(f,scores=raw)
    save(OUT/'monthly_audit.json',archive);validation=[r for r in rows if r['day']>='2021-01-01'];assert len(validation)==1550;result=summarize(validation);result.update(signals_sha256=digest(PRIVATE/'signals_pre2026.json'),raw_scores_sha256=digest(PRIVATE/'raw_scores.npz'));save(OUT/'evaluation_pre2026.json',result);print(json.dumps(result),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','build','prepare']);a=p.parse_args();globals()[a.action]()
