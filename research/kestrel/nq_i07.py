"""Small direct remaining-price projection test, pre2026 only unless gate passes."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from . import nq_i05 as parent
from . import nq_i02 as labels
from . import nq_n01 as core
from .nq_i07_snapshot import snapshot,levels
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_i07_remaining_pre2026';PRIVATE=core.ROOT/'data/databento/nq_i07_remaining_pre2026'
PROTOCOL=core.ROOT/'docs/NQ_I07_REMAINING_PROJECTION_PROTOCOL.md'
PARAMS=dict(loss='squared_error',learning_rate=.05,max_iter=80,max_leaf_nodes=7,min_samples_leaf=25,l2_regularization=10,max_bins=64,early_stopping=False,random_state=26026)


def prefix_snapshot(rows,expected,pub,end,scale):
    prefix=expected[expected+60<=pub];rows=rows[np.isin(rows[:,0],prefix)];assert len(np.unique(rows[:,0]))==len(rows)
    lookup={float(r[0]):r for r in rows};values=np.array([lookup.get(float(t),np.full(7,np.nan)) for t in prefix]) if len(prefix) else np.empty((0,7))
    return snapshot(values,prefix,pub,end,scale)


def fit_models(days,cutoff):
    pool=[d for d in days if d['end']<cutoff and d['y'] is not None and d['snapshot'].get('features') is not None][-252:]
    meta=dict(cutoff=cutoff,fit_days=[d['day'] for d in pool],latest_end=max((d['end'] for d in pool),default=None),ready=len(pool)>=120)
    if len(pool)<120:return None,meta
    x=np.array([d['snapshot']['features'] for d in pool]);y=np.array([d['y'] for d in pool]);models={}
    with threadpool_limits(limits=1):
        for method in ['U','P']:
            xx=np.zeros_like(x) if method=='U' else x;models[method]=[]
            for j in range(2):models[method].append(HistGradientBoostingRegressor(**PARAMS).fit(xx,y[:,j]))
    return models,meta


def forecast(snap,pub,end,scale,models):
    # This predictive interface accepts no final target, first, y or quality.
    if not snap['published']:return {m:None for m in ['R','U','P']},snap['reason']
    reference=[snap['high'],snap['low']];predictions={m:None for m in ['U','P']}
    if models is not None and snap.get('features') is not None:
        with threadpool_limits(limits=1):
            for m in ['U','P']:
                x=np.zeros((1,5)) if m=='U' else np.array([snap['features']]);predictions[m]=[float(model.predict(x)[0]) for model in models[m]]
    projection,status=levels(predictions,reference[0],reference[1],scale)
    return {'R':reference,**projection},status


def emission_payload(day,method,pub,contract,price,snap,version):
    payload=dict(day=day,method=method,version=version,contract=contract,published=price is not None,scheduled_publication=pub,publication=pub if price is not None else None,centers=deepcopy(price),zones=None if price is None else [[v-20,v+20] for v in price],current_close=snap.get('current_close'),source_last_available=snap.get('source_last_available'))
    return payload,hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()


def register():
    parent.verify();OUT.mkdir(exist_ok=True,parents=True);PRIVATE.mkdir(exist_ok=True,parents=True)
    paths=[Path(__file__),Path(__file__).with_name('nq_i07_snapshot.py'),Path(__file__).with_name('test_nq_i07.py'),PROTOCOL,core.ROOT/'docs/NQ_I07_MECHANISM_COMPARISON.md',parent.source.cache.CACHE,parent.PRIVATE/'normalizers.json',labels.PRIVATE/'development_events.json',labels.source.base26.CAL]
    core.save(OUT/'freeze.json',dict(status='before_pre2026_projection_fit',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},sklearn=sklearn.__version__,params=HistGradientBoostingRegressor(**PARAMS).get_params(),policies=['R','U','P'],snapshot_NY='09:25',pre2026_only=True))


def verify():
    parent.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def build():
    verify();original=[d for d in json.loads((labels.PRIVATE/'development_events.json').read_text()) if '2020-01-01'<=d['day']<'2024-01-01'];norm={d['day']:d for d in json.loads((parent.PRIVATE/'normalizers.json').read_text()) if d['day']<'2024-01-01'}
    df=pd.read_parquet(parent.source.cache.CACHE,filters=[('timestamp','<',pd.Timestamp('2024-01-01',tz='UTC'))]);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at);a=np.column_stack([df.t,df.instrument_id,df[['open','high','low','close','volume']].to_numpy(),df.av]);del df
    cal=pd.read_csv(labels.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendars={d:z for d,z in cal.groupby('session',sort=True)};days=[]
    for d in original:
        pub=core.stamp(d['day'],'09:25');z=calendars[d['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=a[(a[:,1]==d['contract'])&np.isin(a[:,0],expected)];b=b[np.argsort(b[:,0],kind='stable')];rows=b[:,[0,2,3,4,5,6,7]];scale=norm[d['day']]['D20']
        snap=prefix_snapshot(rows,expected,pub,d['end'],scale)
        # No current label/quality is read above this line for feature construction.
        target_y=None;first1=None
        if d['target_known'] and snap['published'] and snap['features'] is not None:
            extension=np.array([d['target'][0]-snap['high'],snap['low']-d['target'][1]]);assert np.all(extension>=0),'minute prefix exceeds frozen full target';target_y=np.log1p(extension/scale).tolist()
        lookup={float(r[0]):r for r in rows};v=np.array([lookup.get(float(t),np.full(7,np.nan)) for t in expected]);valid=np.isfinite(v).all(axis=1)&(v[:,6]==expected+60)&(v[:,5]>=0)&(v[:,2]>=np.maximum(v[:,1],v[:,4]))&(v[:,3]<=np.minimum(v[:,1],v[:,4]))&(v[:,2]>=v[:,3])
        if d['target_known'] and valid.all():
            extrema=[float(v[:,2].max()),float(v[:,3].min())];ff=[float(expected[np.flatnonzero(v[:,2]==extrema[0])[0]]),float(expected[np.flatnonzero(v[:,3]==extrema[1])[0]])]
            if np.array_equal(extrema,d['target']) and np.array_equal(np.floor(np.asarray(ff)/300)*300,d['first']):first1=ff
        days.append(dict(day=d['day'],start=d['start'],end=d['end'],pub=pub,contract=d['contract'],scale=scale,snapshot=snap,target_known=d['target_known'],target=d['target'],first=d['first'],first1m=first1,y=target_y))
    assert len([d for d in days if d['day']>='2021-01-01'])==775
    core.save(PRIVATE/'cases2020_2023.json',days);core.save(OUT/'source_manifest.json',dict(days=len(days),validation_days=775,first=days[0]['day'],last=days[-1]['day'],snapshots_available=sum(d['snapshot']['published'] for d in days),unknown_targets=sum(not d['target_known'] for d in days),case_sha256=core.digest(PRIVATE/'cases2020_2023.json'),no2026_prices_decoded=True,no_fit=True));print('I07 snapshots',len(days),sum(d['snapshot']['published'] for d in days),flush=True)


def metric(day,price,clock):
    hit=[bool(price is not None and day['target_known'] and abs(price[j]-day['target'][j])<=20+1e-8) for j in range(2)];first=day['first'] if clock==5 else day['first1m'];future=[bool(hit[j] and first is not None and first[j]>day['pub']) for j in range(2)]
    return dict(H=int(hit[0]),L=int(hit[1]),joint=int(all(hit)),union=int(any(hit)),strict_H=int(future[0]),strict_L=int(future[1]),strict_joint=int(all(future)),strict_union=int(any(future)))


def prepare():
    verify();assert json.loads((OUT/'source_manifest.json').read_text())['case_sha256']==core.digest(PRIVATE/'cases2020_2023.json');days=json.loads((PRIVATE/'cases2020_2023.json').read_text());assert [d['day'] for d in days]==sorted(set(d['day'] for d in days));assert days[-1]['day']<'2024-01-01'
    month=None;models=None;meta=None;archive=[];rows=[];version=core.digest(OUT/'freeze.json')
    for day in days:
        if day['day'][:7]!=month:
            month=day['day'][:7];models,meta=fit_models(days,day['start']);archive.append(dict(month=month,meta=meta,models=models));print('I07 fit',month,meta['ready'],flush=True)
        assert meta['cutoff']<=day['pub'] and (meta['latest_end'] is None or meta['latest_end']<meta['cutoff'])
        prices,status=forecast(day['snapshot'],day['pub'],day['end'],day['scale'],models)
        for method,price in prices.items():
            payload,sha=emission_payload(day['day'],method,day['pub'],day['contract'],price,day['snapshot'],version)
            rows.append(dict(day=day['day'],method=method,pub=day['pub'],prices=deepcopy(price),emission_payload=payload,emission_payload_sha256=sha,status='reference' if method=='R' and price is not None else status,fit_cutoff=meta['cutoff'],fit_latest_end=meta['latest_end'],metrics5m=metric(day,price,5),metrics1m=metric(day,price,1)))
    with (PRIVATE/'monthly_models.pickle').open('xb') as f:pickle.dump(archive,f)
    core.save(PRIVATE/'predictions2020_2023.json',rows);val=[r for r in rows if r['day']>='2021-01-01'];result={}
    for method in ['R','U','P']:
        rr=[r for r in val if r['method']==method];assert len(rr)==775
        result[method]=dict(n=775,emission_days=sum(r['prices'] is not None for r in rr),signals=2*sum(r['prices'] is not None for r in rr),fallback_days=sum(r['prices'] is not None and r['status']!='learned' for r in rr) if method!='R' else None,counts5m={k:sum(r['metrics5m'][k] for r in rr) for k in rr[0]['metrics5m']},counts1m={k:sum(r['metrics1m'][k] for r in rr) for k in rr[0]['metrics1m']})
    paired={}
    for control in ['U','R']:paired[control]=contrast([{**r,'strict_joint':r['metrics1m']['strict_union']} for r in val if r['method']=='P'],[{**r,'strict_joint':r['metrics1m']['strict_union']} for r in val if r['method']==control])
    passed=paired['U']['delta_rate']>=.03 and paired['U']['ci95'][0]>0 and paired['R']['delta_count']>0
    core.save(OUT/'evaluation_pre2026.json',dict(status='pre2026_reused_gate_no_hour_or_model_selection',results=result,paired_strict1m_union=paired,gate_passed=passed,no2026_model_score=True,freeze_sha256=core.digest(OUT/'freeze.json'),predictions_sha256=core.digest(PRIVATE/'predictions2020_2023.json'),monthly_models_sha256=core.digest(PRIVATE/'monthly_models.pickle')))
    text='# I07 : projection09:25, résultat avant2026\n\n775dates2021–23 réutilisées ; P préchoisi, aucune recherche d’heure.\n\n|Méthode|Joursémis|Jointcomplet|Unioncomplète|Unionfuture5m|Unionfuture1m certifiée|\n|---|---:|---:|---:|---:|---:|\n'
    for method,r in result.items():text+=f"|{method}|{r['emission_days']}/775|{r['counts5m']['joint']}/775|{r['counts5m']['union']}/775|{r['counts5m']['strict_union']}/775|{r['counts1m']['strict_union']}/775|\n"
    text+='\nP−U/R unionstricte1m : '+json.dumps(paired)+'\n\nGate passé : '+str(passed)+'. Aucun résultat2026 calculé. Un échec ne réfute que cette baseline log-MSE, ce contexte/horaire et cette règle ; pas toutes les lois d’excursion. Le gate3points est une porte intermédiaire, jamais un remplacement de50 %joint.\n'
    with (core.ROOT/'docs/NQ_I07_PRE2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(result,'gate',passed,'paired',paired,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','build','prepare']);a=p.parse_args();globals()[a.action]()
