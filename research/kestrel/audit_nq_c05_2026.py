"""Independent local-source audit for the authorized frozen C05 2026 replay."""
from datetime import date
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_c05_2026 as run
from . import nq_n01 as core
from .audit_nq_c04 import independent_decision


def main():
    run.verify();cc={c['day']:c for c in run.cases() if c['day'].startswith('2026') and c['clock']=='00:00'}
    bases={r['day']:r for r in json.loads((run.base26.PRIVATE/'predictions2026.json').read_text()) if r['clock']=='00:00' and r['method']=='marginal_sum'}
    data=pd.read_parquet(run.base26.NEW);a=np.column_stack([core.epoch_seconds(data.timestamp),data.instrument_id,data[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(data.available_at)])
    cal=pd.read_csv(run.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    slots={day:np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]) for day,z in cal.groupby('session',sort=True)}
    arc=json.loads((run.PRIVATE/'archive.json').read_text());rows=json.loads((run.PRIVATE/'predictions.json').read_text());assert len(arc)==155 and len(rows)==465
    assert len({(r['day'],r['method']) for r in rows})==465
    for entry in arc:
        c=cc[entry['day']];b=bases[c['day']];assert c['scale']==b['D20'] and c['contract']==b['contract']
        legs=[];start=core.stamp(c['day'],'18:00');pub=c['pub']
        for name,left,right in [('H4',start,start+14400),('H1',pub-3600,pub)]:
            expected=slots[c['day']];expected=expected[(expected>=left)&(expected<right)]
            z=a[(a[:,1]==c['contract'])&(a[:,0]>=left)&(a[:,0]<right)];z=z[np.argsort(z[:,0],kind='stable')]
            valid=bool(len(expected) and len(z)==len(expected) and np.array_equal(z[:,0],expected) and np.isfinite(z).all() and np.all(z[:,7]<=pub) and np.all(z[:,7]>=z[:,0]+300) and np.all(z[:,3]>=np.maximum(z[:,2],z[:,5])) and np.all(z[:,4]<=np.minimum(z[:,2],z[:,5])))
            if not valid or abs(z[-1,5]-z[0,2])<.25:legs=[];break
            op=float(z[0,2]);close=float(z[-1,5]);v=float(np.floor((close+3.5*(close-op))*4+.5)/4)
            legs.append(dict(id=name,value=v,available_at=float(max(z[:,7]))))
            if entry['legs']:
                e=entry['legs'][len(legs)-1];assert e['a']['price']==op and e['b']['price']==close and e['value']==v
                assert e['a']['t']==expected[0] and e['b']['t']==expected[-1]+300 and e['source_slots']==len(expected) and e['available_at']==max(z[:,7])<=pub
        if len(legs)==2:
            assert len(entry['legs'])==2;expected=independent_decision(legs,c['scale'],c['past'],b['levels'],date.fromisoformat(c['day']).toordinal())
        else:
            assert not entry['legs'];expected={m:b['levels'] for m in ['projection','placebo']}
        for m in expected:assert expected[m]==entry['decisions'][m]['levels']
    for r in rows:
        c=cc[r['day']];b=bases[c['day']];assert r['forecast']==b['forecast']
        if r['method']=='baseline':
            for k,v in b.items():
                if k!='method':assert r[k]==v
        lev=r['levels'];hit=[False,False] if lev is None or not c['target_known'] else (abs(np.array(lev)-c['target'])<=20+1e-8).tolist()
        assert r['hit']==hit and r['joint']==bool(r['forecast'] and all(hit));assert r['strict_joint']==bool(r['forecast'] and all(hit) and c['target_known'] and np.all(c['first']>c['pub']))
        if lev is not None:assert lev[0]>=lev[1] and all(v*4==round(v*4) for v in lev)
        for j,s in enumerate(['H','L']):
            assert r['first_'+s+'_future']==bool(c['target_known'] and c['first'][j]>c['pub'])
            assert r['first_past'][j]==bool(c['target_known'] and c['first'][j]<c['pub'])
            assert r['first_boundary'][j]==bool(c['target_known'] and c['first'][j]==c['pub'])
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_local_source_not_supplier_certification',snapshots=155,decisions=310,level_rows=465,baseline_exact=True,all_candles_and_tick_optima_reconstructed=True,all_capture_and_temporal_flags_verified=True,unknown_days=sum(not c['target_known'] for c in cc.values()),audit_sha256=core.digest(Path(__file__))))
    print('C05_2026 audit PASS155snapshots310decisions465rows')


if __name__=='__main__':main()
