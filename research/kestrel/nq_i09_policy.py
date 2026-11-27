"""Causal side clocks and independent immutable side publications."""
from copy import deepcopy
import hashlib
import json
import numpy as np
from .nq_n13_tree import modal


def clocks(history,cutoff):
    pool=[d for d in history if d['end']<cutoff and d['target_known'] and d.get('first') is not None][-252:]
    meta=dict(cutoff=cutoff,days=[d['day'] for d in pool],latest_end=max((d['end'] for d in pool),default=None),ready=len(pool)>=120)
    if not meta['ready']:return None,meta
    delays=np.asarray([np.asarray(d['first'])-d['start'] for d in pool],float)
    q=np.quantile(delays,.25,axis=0,method='lower')
    offsets=np.maximum(60,np.floor(q/60)*60-60)
    return offsets.tolist(),meta


def publication(expected,start,end,offset):
    if offset is None:return None
    ends=np.asarray(expected)+60
    allowed=ends[ends<=min(start+offset,end-1800)]
    return None if not len(allowed) else float(allowed[-1])


def fit_actions(days,cutoff):
    pool=[d for d in days if d['end']<cutoff and d['target_known'] and d['scale'] is not None and np.isfinite(d['scale']) and d['scale']>0 and all(s['published'] for s in d['snapshots'])][-252:]
    meta=dict(cutoff=cutoff,days=[d['day'] for d in pool],latest_end=max((d['end'] for d in pool),default=None),pool_total=len(pool),future_reward_donors=0,ready=len(pool)>=120)
    if not meta['ready']:return dict(C=None,F=None),meta
    scales=np.asarray([d['scale'] for d in pool]);ext=np.asarray([[d['target'][0]-d['snapshots'][0]['high'],d['snapshots'][1]['low']-d['target'][1]] for d in pool])
    assert np.all(ext>=0)
    eligible=np.asarray([d['first1m'] is not None and all(d['first1m'][j]>d['pubs'][j] for j in range(2)) for d in pool])
    meta['future_reward_donors']=int(eligible.sum())
    c,count=modal(ext/scales[:,None],20/scales)
    if not eligible.any():
        meta.update(reason='no_verified_future_reward_common_reference',C_count=count,F_count=0)
        return dict(C=None,F=None),meta
    f,fc=modal(ext[eligible]/scales[eligible,None],20/scales[eligible])
    meta.update(C_count=count,F_count=fc,C_mass=count/len(pool),F_mass=fc/len(pool),reason='learned')
    return dict(C=c.tolist(),F=f.tolist()),meta


def emit_side(day,side,pub,contract,snap,scale,actions,version):
    """Only this side's prefix. No later snapshot, truth, first or quality inputs."""
    if pub is None or not snap['published']:return {m:None for m in ['C','F']},'missing_side_snapshot'
    record=snap['high'] if side==0 else snap['low'];prices={}
    for method in ['C','F']:
        point=actions.get(method)
        if point is None or scale is None or not np.isfinite(scale) or scale<=0:break
        if len(point)!=2 or not np.isfinite(point[side]) or point[side]<0:break
        with np.errstate(over='ignore',invalid='ignore'):
            raw=record+(1 if side==0 else -1)*scale*point[side]
        if not np.isfinite(raw) or raw<=0:break
        tick=float(np.rint(raw/.25)*.25)
        if not np.isfinite(tick) or tick<=0:break
        prices[method]=tick
    status='learned' if len(prices)==2 else 'common_side_reference'
    if len(prices)!=2:prices={m:float(record) for m in ['C','F']}
    payloads={}
    for method,center in prices.items():
        payload=dict(day=day,method=method,side='H' if side==0 else 'L',publication=pub,contract=contract,center=center,zone=[center-20,center+20],current_close=snap.get('current_close'),source_last_available=snap.get('source_last_available'),version=version,status=status)
        payloads[method]=dict(payload=deepcopy(payload),sha256=hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest())
    return payloads,status
