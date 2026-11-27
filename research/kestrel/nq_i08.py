"""One new joint-modal action on exactly I07 donors; no feature/hour grid."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i07 as source
from . import nq_n01 as core
from .nq_n13_tree import modal
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_i08_joint_modal_pre2026';PRIVATE=core.ROOT/'data/databento/nq_i08_joint_modal_pre2026'
PROTOCOL=core.ROOT/'docs/NQ_I08_JOINT_MODAL_LOSS_PROTOCOL.md'


def fit_action(days,cutoff):
    pool=[d for d in days if d['end']<cutoff and d['y'] is not None and d['snapshot'].get('features') is not None][-252:]
    meta=dict(cutoff=cutoff,fit_days=[d['day'] for d in pool],latest_end=max((d['end'] for d in pool),default=None),ready=len(pool)>=120)
    if len(pool)<120:return None,meta
    scales=np.array([d['scale'] for d in pool]);extensions=np.array([[d['target'][0]-d['snapshot']['high'],d['snapshot']['low']-d['target'][1]] for d in pool]);assert np.all(extensions>=0) and np.all(scales>0)
    point,mass=modal(extensions/scales[:,None],20/scales);assert int(np.all(abs(scales[:,None]*point-extensions)<=20+1e-8,axis=1).sum())==mass
    meta.update(training_count=mass,training_mass=mass/len(pool));return point.tolist(),meta


def project(point,high,low,scale):
    if point is None or scale is None or not np.isfinite(scale) or scale<=0:return None
    point=np.asarray(point,float)
    if point.shape!=(2,) or not np.isfinite(point).all() or np.any(point<0):return None
    with np.errstate(over='ignore',invalid='ignore'):raw=np.array([high+scale*point[0],low-scale*point[1]])
    if not np.isfinite(raw).all() or np.any(raw<=0):return None
    tick=np.rint(raw/.25)*.25;tick[0]=max(tick[0],high);tick[1]=min(tick[1],low)
    if not np.isfinite(tick).all() or np.any(tick<=0):return None
    return tick.tolist()


def forecast(snap,scale,point,Uprice):
    # No target, first or final-quality inputs.
    if not snap['published']:return {'R':None,'U':None,'M':None},'missing_snapshot'
    ref=[snap['high'],snap['low']];m=project(point,ref[0],ref[1],scale)
    if m is None or Uprice is None:return {k:ref.copy() for k in ['R','U','M']},'common_reference'
    return dict(R=ref,U=deepcopy(Uprice),M=m),'learned'


def register():
    source.verify();OUT.mkdir(exist_ok=True,parents=True);PRIVATE.mkdir(exist_ok=True,parents=True)
    paths=[Path(__file__),Path(__file__).with_name('test_nq_i08.py'),Path(__file__).with_name('nq_n13_tree.py'),Path(__file__).with_name('joint_rectangle.py'),Path(source.__file__),PROTOCOL,source.OUT/'freeze.json',source.OUT/'evaluation_pre2026.json',source.PRIVATE/'cases2020_2023.json',source.PRIVATE/'predictions2020_2023.json']
    core.save(OUT/'freeze.json',dict(status='before_joint_modal_market_action',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},new_policies=1,replays=['U','R'],no2026=True))


def verify():
    source.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def prepare():
    verify();days=json.loads((source.PRIVATE/'cases2020_2023.json').read_text());original=json.loads((source.PRIVATE/'predictions2020_2023.json').read_text());old={(r['day'],r['method']):r for r in original};assert [d['day'] for d in days]==sorted(set(d['day'] for d in days)) and days[-1]['day']<'2024-01-01'
    month=None;point=None;archive=[];rows=[];version=core.digest(OUT/'freeze.json');changed=0
    for day in days:
        if day['day'][:7]!=month:
            month=day['day'][:7];point,meta=fit_action(days,day['start']);archive.append(dict(month=month,point=point,meta=meta))
        assert meta['cutoff']<=day['pub'] and (meta['latest_end'] is None or meta['latest_end']<meta['cutoff'])
        prices,status=forecast(day['snapshot'],day['scale'],point,old[(day['day'],'U')]['prices']);changed+=int(prices['U']!=old[(day['day'],'U')]['prices']);assert prices['R']==old[(day['day'],'R')]['prices']
        for method,price in prices.items():
            payload,sha=source.emission_payload(day['day'],method,day['pub'],day['contract'],price,day['snapshot'],version)
            rows.append(dict(day=day['day'],method=method,prices=price,status=status,emission_payload=payload,emission_payload_sha256=sha,metrics5m=source.metric(day,price,5),metrics1m=source.metric(day,price,1)))
    core.save(PRIVATE/'actions.json',archive);core.save(PRIVATE/'predictions2020_2023.json',rows)
    # No silent change to the archived comparator. A changed common guard stops
    # scoring here and requires an explicitly documented data/decision revision.
    assert changed==0,f'Common guard changed archived U on {changed}dates'
    result={};val=[r for r in rows if r['day']>='2021-01-01']
    for method in ['R','U','M']:
        rr=[r for r in val if r['method']==method];assert len(rr)==775
        result[method]=dict(n=775,emission_days=sum(r['prices'] is not None for r in rr),counts5m={k:sum(r['metrics5m'][k] for r in rr) for k in rr[0]['metrics5m']},counts1m={k:sum(r['metrics1m'][k] for r in rr) for k in rr[0]['metrics1m']},common_reference_days=sum(r['prices'] is not None and r['status']=='common_reference' for r in rr))
    paired=contrast([{**r,'strict_joint':r['metrics5m']['joint']} for r in val if r['method']=='M'],[{**r,'strict_joint':r['metrics5m']['joint']} for r in val if r['method']=='U']);strict=contrast([{**r,'strict_joint':r['metrics1m']['strict_joint']} for r in val if r['method']=='M'],[{**r,'strict_joint':r['metrics1m']['strict_joint']} for r in val if r['method']=='U']);passed=paired['delta_rate']>=.03 and paired['ci95'][0]>0 and strict['delta_count']>=0
    core.save(OUT/'evaluation_pre2026.json',dict(status='single_new_modal_rule_pre2026_only',results=result,paired_joint_full=paired,paired_joint_strict1m=strict,gate_passed=passed,archived_U_R_replayed_exactly=True,no2026_model_score=True,freeze_sha256=core.digest(OUT/'freeze.json')))
    text='# I08 : moyenne log versus action modale conjointe\n\n775dates2021–23, mêmes snapshots09:25/donneurs/échelles, UNEaction nouvelle M, contrôles U/R exactement rejoués.\n\n|Méthode|Joursémis|Jointcomplet|Unioncomplète|Jointfutur1m|Unionfuture1m|\n|---|---:|---:|---:|---:|---:|\n'
    for m,r in result.items():text+=f"|{m}|{r['emission_days']}/775|{r['counts5m']['joint']}/775|{r['counts5m']['union']}/775|{r['counts1m']['strict_joint']}/775|{r['counts1m']['strict_union']}/775|\n"
    text+='\nM−U jointcomplet : '+json.dumps(paired)+' ; jointstrict1m : '+json.dumps(strict)+'. Gate passé : '+str(passed)+'.\n\nMasse d’apprentissage non calibrée, optimum continu puis tick réel. Reconnaissance du passé séparée de l’anticipation ; un gain uniquement passé n’est pas une prévisionfuture. Aucun prix2026 ni offset/heure/largeur réglé.\n'
    with (core.ROOT/'docs/NQ_I08_PRE2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(result,'joint',paired,'strict',strict,'gate',passed,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare']);a=p.parse_args();globals()[a.action]()
