"""Independent source labels and endpoint-posterior reconstruction for N12 r1."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm
from . import nq_n01 as core
from . import nq_n12_r1 as model
from .nq_q01_cases import cases
from .joint_rectangle import maximum_rectangle

def main():
    model.verify();cc=[c for c in cases() if c['clock']=='00:00'];trace=json.loads((model.PRIVATE/'source_archive.json').read_text());assert len(trace)==len(cc)==2065
    rows={}
    for name in ['development.json','evaluation_private.json']:rows.update({(r['day'],r['method']):r for r in json.loads((model.PRIVATE/name).read_text())})
    d=pd.read_parquet(core.DATA,columns=['timestamp','close','high','low','available_at','instrument_id']);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    d['day']=core.daykeys(core.epoch_seconds(d.timestamp));groups={k:g for k,g in d.groupby('day',sort=False)}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendar={day:g for day,g in cal.groupby('session')}
    history=[];active=0;maxw=maxmass=0.;outside=0;rejected=0;label_count=0
    for c,t in zip(cc,trace):
        assert c['day']==t['day'];day=c['day'];pub=c['pub'];z=calendar[day];g=groups.get(day,d.iloc[:0]);g=g[g.instrument_id==c['contract']].sort_values('timestamp')
        p=g[(g.timestamp>=pd.Timestamp(pub-21600,unit='s',tz='UTC'))&(g.timestamp<pd.Timestamp(pub,unit='s',tz='UTC'))&(g.available_at<=pd.Timestamp(pub,unit='s',tz='UTC'))]
        pt=core.epoch_seconds(p.timestamp);av=core.epoch_seconds(p.available_at)
        valid=bool(c['contract'] is not None and np.isfinite(c['scale']) and c['scale']>0 and len(p)==72 and np.array_equal(pt,np.arange(pub-21600,pub,300)) and np.array_equal(av,pt+300))
        if valid:
            ctx=dict(P0=float(p.close.iloc[0]),P=float(p.close.iloc[-1]),past=[float(p.high.max()),float(p.low.min())],prefix_steps=71,max_source_available_at=float(av.max()))
            assert ctx==t['context']
        else:assert t['context'] is None
        hh=history[-252:];assert [h['day'] for h in hh]==[h['day'] for h in t['donors']]
        for actual,saved in zip(hh,t['donors']):
            assert actual==saved;assert actual['end']<pub
        future=np.concatenate([np.arange(max(pub,r.s),r.e,300) for r in z.itertuples() if r.e>pub]);assert len(future)==t['future_steps']
        ready=valid and len(hh)>=60 and len(future)>0;assert ready==t['active']
        if ready:
            f=71/(71+len(future));sigma2=max(float(np.median([h['Q'] for h in hh[-20:]])),(.25/c['scale'])**2)
            assert f==t['f'] and sigma2==t['sigma2'];y=np.array([h['Y'] for h in hh]);delta=(ctx['P']-ctx['P0'])/c['scale']
            log=norm.logpdf(delta,loc=f*y,scale=np.sqrt(sigma2*f*(1-f)));weights=np.exp(np.maximum(log-log.max(),-700));weights/=weights.sum()
            maxw=max(maxw,float(max(abs(weights-np.array(t['posterior_weights'])))))
            seed=int.from_bytes(hashlib.sha256(('58012|'+day).encode()).digest()[:8],'big');rng=np.random.default_rng(seed)
            count=len(future);W=np.cumsum(rng.standard_normal((len(y),count))/np.sqrt(count),axis=1);u=np.arange(1,count+1)/count
            noise=W-u*W[:,-1,None];endpoint=ctx['P0']+c['scale']*y
            paths=ctx['P']+u*(endpoint[:,None]-ctx['P'])+c['scale']*np.sqrt(sigma2*(1-f))*noise
            np.testing.assert_allclose(paths[:,-1],endpoint,rtol=0,atol=1e-9)
            points=np.column_stack([np.maximum(paths.max(axis=1),ctx['past'][0]),np.minimum(paths.min(axis=1),ctx['past'][1])])
        for method in model.METHODS[1:]:
            r=rows[(day,method)];assert r['bridge_active']==ready
            if ready:
                w=np.full(len(hh),1/len(hh)) if method=='bridge_prior' else weights
                levels,mass=maximum_rectangle(points,20,.25,weights=w,enforce_order=True)
                levels[0]=max(levels[0],ctx['past'][0]);levels[1]=min(levels[1],ctx['past'][1])
                np.testing.assert_array_equal(levels,r['levels']);maxmass=max(maxmass,abs(mass-r['training_concentration']));active+=1
            else:
                base=rows[(day,'control')];assert r['levels']==base['levels'] and r['forecast']==base['forecast']
            hit=bool(c['target_known'] and r['levels'] is not None and np.all(abs(np.array(r['levels'])-c['target'])<=20+1e-8))
            assert r['joint']==bool(r['forecast'] and hit)
            if not r['forecast']:assert not r['joint'] and not r['strict_joint']
        if c['target_known'] and valid:
            expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]);full=g[np.isin(core.epoch_seconds(g.timestamp),expected)]
            ts=core.epoch_seconds(full.timestamp);fa=core.epoch_seconds(full.available_at)
            good=len(full)==len(expected) and np.array_equal(ts,expected) and np.array_equal(fa,expected+300)
            outside+=len(g[(g.timestamp>=pd.Timestamp(z.s.min(),unit='s',tz='UTC'))&(g.timestamp<pd.Timestamp(c['end'],unit='s',tz='UTC'))])-len(full)
            if good:
                assert ts[-1]==c['end']-300 and fa[-1]==c['end'];px=full.close.to_numpy();adj=np.diff(ts)==300
                q=float(np.sum(np.diff(px)[adj]**2)/c['scale']**2);end=float(px[-1]);Y=float((end-ctx['P0'])/c['scale'])
                history.append(dict(day=day,end=c['end'],contract=c['contract'],Y=Y,Q=q,D20=c['scale'],P0=ctx['P0'],close=end));label_count+=1
                assert t['terminal_label_status']=='admitted_complete_active_grid'
            else:rejected+=1;assert t['terminal_label_status']=='rejected_terminal_grid'
    core.save(model.OUT/'independent_audit.json',dict(source_sha256=core.digest(Path(__file__)),contexts=2065,outputs=4130,
        active_outputs=active,terminal_labels=label_count,rejected_terminal_grids=rejected,outside_active_bars_excluded=outside,
        max_posterior_weight_error=maxw,max_mass_error=maxmass,all_sources_donors_paths_levels_captures_reconstructed=True,
        shared_components='Q01 cases/calendar and exact rectangle solver; independent source grid, Y/Q, posterior via scipy logpdf and bridge reconstruction',holdout_price_rows_read=0))
    print('N12 independent audit PASS',label_count,rejected,outside,maxw,maxmass)

if __name__=='__main__':main()
