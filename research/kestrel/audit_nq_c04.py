"""Independent batch reconstruction of C04 prefix pivots, decisions and captures."""
import json
from itertools import combinations
import numpy as np
from . import nq_c04 as run
from . import nq_n01 as core
from .nq_q01_cases import cases


def independent_legs(a,pub):
    valid=np.isfinite(a).all(axis=1)&(a[:,7]<=pub)&(a[:,7]>=a[:,0]+300)
    valid &= (a[:,3]>=np.maximum(a[:,2],a[:,5]))&(a[:,4]<=np.minimum(a[:,2],a[:,5]))
    if not len(a) or not valid[-1]:return []
    # Only the final unbroken segment survives. Reconstruct pivots in batch.
    start=len(a)-1
    while start>0 and valid[start-1] and a[start,0]-a[start-1,0]==300 and a[start,1]==a[start-1,1]:start-=1
    a=a[start:];pivots=[]
    for j in range(2,len(a)-2):
        other=np.r_[j-2,j-1,j+1,j+2]
        ishigh=a[j,3]>max(a[other,3]);islow=a[j,4]<min(a[other,4])
        if ishigh==islow:continue
        pivots.append(dict(kind='H' if ishigh else 'L',t=float(a[j,0]),price=float(a[j,3] if ishigh else a[j,4]),confirmed=float(a[j-2:j+3,7].max()),contract=int(a[j,1])))
    legs=[];last=None
    for p in pivots:
        if last is not None and p['kind']!=last['kind']:
            v=p['price']+3.5*(p['price']-last['price'])
            legs.append(dict(id=f"{int(last['t'])}/{int(p['t'])}",a=last,b=p,available_at=p['confirmed'],value=float(np.floor(v*4+.5)/4)))
        last=p
    return legs[-3:]


def independent_decision(legs,scale,past,base,ordinal):
    fallback={m:base for m in ['projection','placebo']}
    if scale is None or not np.isfinite(scale) or scale<=0:return fallback
    p=np.array([l['value'] for l in legs]);shifted=np.floor((p+(1 if ordinal%2==0 else -1)*scale/2)*4+.5)/4
    if any(not np.isfinite(v) or v<=0 for v in list(p)+list(shifted)):return fallback
    result={}
    for method,v in [('projection',p),('placebo',shifted)]:
        if base is None or past is None:result[method]=base;continue
        feasible=[]
        for n in range(2,len(legs)+1):
            for ids in combinations(range(len(legs)),n):
                span=float(max(v[list(ids)])-min(v[list(ids)]))
                center=float(np.floor((max(v[list(ids)])+min(v[list(ids)]))*2+.5)/4)
                if span<=40 and max(abs(v[list(ids)]-center))<=20:feasible.append((set(ids),center,span))
        feasible=[r for r in feasible if not any(r[0]<z[0] for z in feasible)]
        level=list(base)
        for j in [0,1]:
            cand=[r for r in feasible if (r[1]>=past[0] if j==0 else r[1]<=past[1])]
            if cand:
                best=min(cand,key=lambda r:(-len(r[0]),r[2],-min(legs[i]['available_at'] for i in r[0]),r[1],sorted(legs[i]['id'] for i in r[0])))
                level[j]=best[1]
        result[method]=level if level[0]>=level[1] else base
    return result


def main():
    from datetime import date
    run.verify();cc={c['day']:c for c in cases() if c['clock']=='00:00'};baselines=run.baseline_rows();source=run.source()
    archive=json.loads((run.PRIVATE/'archive.json').read_text());rows=[r for name in ['development.json','evaluation_private.json'] for r in json.loads((run.PRIVATE/name).read_text())]
    assert len(archive)==2065 and len(rows)==6195
    assert len({(r['day'],r['method']) for r in rows})==len(rows)
    for r in archive:
        c=cc[r['day']];a=run.prefix_rows(c,source);legs=independent_legs(a,c['pub'])
        assert legs==r['legs'],r['day']
        assert all(l['available_at']<=c['pub'] and l['a']['contract']==l['b']['contract']==c['contract'] for l in legs)
        levels=independent_decision(legs,r['scale'],r['past'],baselines[r['day']]['levels'],date.fromisoformat(r['day']).toordinal())
        for method in levels:assert levels[method]==r['decisions'][method]['levels'],(r['day'],method)
    for r in rows:
        c=cc[r['day']];b=baselines[r['day']];assert r['forecast']==b['forecast']
        if r['method']=='baseline':
            for k in b:
                if k!='method':assert r[k]==b[k],(r['day'],k)
        lev=r['levels'];hit=[False,False] if lev is None or not c['target_known'] else (abs(np.array(lev)-c['target'])<=20+1e-8).tolist()
        assert hit==r['hit'];assert r['joint']==bool(r['forecast'] and all(hit))
        assert r['strict_joint']==bool(r['forecast'] and all(hit) and c['target_known'] and np.all(c['first']>c['pub']))
        if lev is not None:
            assert lev[0]>=lev[1] and all(x*4==round(x*4) for x in lev)
        for j,s in enumerate(['H','L']):
            assert r['first_'+s+'_future']==bool(c['target_known'] and c['first'][j]>c['pub'])
        if not r['forecast']:assert not r['joint']
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_batch_reconstruction_local_source_not_supplier_certification',prefix_snapshots=2065,decisions=4130,level_rows=6195,
        all_baselines_exact=True,all_pivots_and_selected_levels_reconstructed=True,all_capture_flags_checked=True,no2025plus_read=True,
        source_hash=core.digest(core.DATA),code_hash=core.digest(__import__('pathlib').Path(__file__))))
    print('C04 audit PASS2065snapshots4130decisions6195rows')


if __name__=='__main__':main()
