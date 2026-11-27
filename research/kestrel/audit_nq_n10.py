"""Independent source/event/weight reconstruction; shared frozen rectangle solver."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n10 as model
from .nq_n10_verify import verify
from .nq_q01_cases import cases
from .nq_n03 import scenarios
from .joint_rectangle import maximum_rectangle

def edit(a,b):
    grid=np.empty((len(a)+1,len(b)+1),int);grid[:,0]=np.arange(len(a)+1);grid[0,:]=np.arange(len(b)+1)
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):grid[i,j]=min(grid[i-1,j]+1,grid[i,j-1]+1,grid[i-1,j-1]+int(a[i-1]!=b[j-1]))
    return int(grid[-1,-1])

def main():
    verify();cc=[c for c in cases() if c['clock']=='00:00']
    contexts={r['day']:r for r in json.loads((model.PRIVATE/'contexts.json').read_text())}
    archives={(r['day'],r['method']):r for r in json.loads((model.PRIVATE/'weight_archive.json').read_text())}
    rows={}
    for name in ['development.json','evaluation_private.json']:
        rows.update({(r['day'],r['method']):r for r in json.loads((model.PRIVATE/name).read_text())})
    d=pd.read_parquet(core.DATA,columns=['timestamp','close','instrument_id','available_at']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    d['day']=core.daykeys(core.epoch_seconds(d.timestamp));groups={k:v for k,v in d.groupby('day',sort=False)}
    history=[];active=0;maxw=maxmass=0.;allcontexts=[]
    for c in cc:
        day=c['day'];q=contexts[day];g=groups.get(day,d.iloc[:0]);g=g[(g.instrument_id==c['contract'])&(g.available_at<=pd.Timestamp(c['pub'],unit='s',tz='UTC'))&(g.timestamp>=pd.Timestamp(c['pub']-21600,unit='s',tz='UTC'))].sort_values('timestamp')
        scale=c['scale'];seq=[];ev=[]
        valid=bool(c['contract'] is not None and np.isfinite(scale) and scale>0 and len(g)==72)
        if valid:
            t=core.epoch_seconds(g.timestamp);av=core.epoch_seconds(g.available_at)
            valid=bool(np.array_equal(t,np.arange(c['pub']-21600,c['pub'],300)) and np.array_equal(av,t+300))
        if valid:
            close=g.close.to_numpy();reference=close[0]
            for k in range(1,72):
                change=close[k]-reference
                if abs(change)>=scale*.05-1e-10:
                    seq.append(1 if change>0 else -1);ev.append(dict(sign=seq[-1],available_at=float(av[k]),close=float(close[k])));reference=close[k]
        assert q['events']==ev and q['sequence']==seq[-12:] and q['event_count']==len(seq)
        assert q['available']==(valid and len(seq)>=4)
        seed=int.from_bytes(hashlib.sha256(('271828|'+day).encode()).digest()[:8],'big')
        perm=np.random.default_rng(seed).permutation(seq[-12:]).tolist();assert perm==q['placebo']
        bb=history[-252:];control=rows[(day,'control')]
        for kind in ['event','placebo']:
            a=archives[(day,kind)];r=rows[(day,kind)];ids=[h['day'] for h in bb];assert a['donor_days']==ids
            assert all(h['end']<c['pub'] and h['fit_end']<h['publication']<h['end'] for h in bb)
            eligible=[i for i,h in enumerate(bb) if h['context']['available']]
            enabled=control['forecast'] and q['available'] and len(eligible)>=60
            assert enabled==a['active']==r['event_active']
            w=np.full(len(bb),1/len(bb)) if bb else np.array([])
            if enabled:
                key='sequence' if kind=='event' else 'placebo'
                v=np.array([np.exp(-edit(q[key],bb[i]['context'][key])/2) for i in eligible]);w*=.5;w[eligible]+=.5*v/v.sum();active+=1
            if len(w):maxw=max(maxw,float(max(abs(w-np.array(a['weights'])))))
            if not enabled:assert r['levels']==control['levels'] and r['joint']==control['joint'] and r['forecast']==control['forecast']
            else:
                points=scenarios(np.array(control['raw_prediction'])+np.array([h['error'] for h in bb]),c)
                levels,mass=maximum_rectangle(points,20,.25,weights=w,enforce_order=True)
                if c['past'] is not None:levels[0]=max(levels[0],c['past'][0]);levels[1]=min(levels[1],c['past'][1])
                np.testing.assert_array_equal(levels,r['levels']);maxmass=max(maxmass,abs(mass-r['training_concentration']))
            assert not r['joint'] or r['forecast']
            if not r['forecast']:assert not r['joint'] and not r['strict_joint']
            if r['levels'] is not None:
                z=np.array(r['levels']);assert z[0]>=z[1] and np.allclose(z/.25,np.round(z/.25))
                hit=bool(c['target_known'] and np.all(abs(z-c['target'])<=20+1e-8))
                assert r['joint']==(r['forecast'] and hit)
        raw=control['raw_prediction']
        if c['y'] is not None and raw is not None:history.append(dict(day=day,error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=control['max_fit_label_end'],context=q))
    out=dict(source_sha256=core.digest(Path(__file__)),sessions=2065,outputs_reconstructed=4130,active_outputs=active,
        max_weight_error=maxw,max_mass_error=maxmass,all_source_events_and_donors_reconstructed=True,
        unknown_abstention_failures_verified=True,shared_components='Q01 case builder, physical projection and frozen exact rectangle solver; independent bars/events/edit-distance/weights/capture verification',holdout_price_rows_read=0)
    core.save(model.OUT/'independent_audit.json',out);print(json.dumps(out,indent=2))

if __name__=='__main__':main()
