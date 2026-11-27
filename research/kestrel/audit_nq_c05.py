"""Independent closed-candle reconstruction and exhaustive two-point decisions."""
from datetime import date
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_c05 as run
from . import nq_n01 as core
from .nq_q01_cases import cases
from .audit_nq_c04 import independent_decision


def main():
    run.verify();cc={c['day']:c for c in cases() if c['clock']=='00:00'};source=run.source();base=run.baseline_rows()
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    slots={day:np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]) for day,z in cal.groupby('session',sort=True)}
    arc=json.loads((run.PRIVATE/'archive.json').read_text());rows=[r for n in ['development.json','evaluation_private.json'] for r in json.loads((run.PRIVATE/n).read_text())]
    assert len(arc)==2065 and len(rows)==6195 and len({(r['day'],r['method']) for r in rows})==6195
    candle_count=0;invalid=0
    for r in arc:
        c=cc[r['day']];b=base[c['day']];a=source.get(c['contract'],np.empty((0,8)));pub=c['pub'];legs=[]
        start=core.stamp(c['day'],'18:00')
        definitions=[('H4',start,start+14400),('H1',pub-3600,pub)]
        for (name,left,right),logged in zip(definitions,r['intervals']):
            ts=slots[c['day']];ts=ts[(ts>=left)&(ts<right)]
            assert logged==dict(name=name,expected=ts.tolist(),left=left,right=right)
            z=a[(a[:,0]>=left)&(a[:,0]<right)]
            valid=(len(ts)>0 and len(z)==len(ts) and np.array_equal(z[:,0],ts) and np.isfinite(z).all() and np.all(z[:,1]==c['contract']) and np.all(z[:,7]<=pub) and np.all(z[:,7]>=z[:,0]+300) and np.all(z[:,3]>=np.maximum(z[:,2],z[:,5])) and np.all(z[:,4]<=np.minimum(z[:,2],z[:,5])))
            if not valid or abs(z[-1,5]-z[0,2])<.25:
                legs=[];invalid+=1;break
            op=float(z[0,2]);close=float(z[-1,5]);value=close+3.5*(close-op)
            legs.append(dict(id=name,value=float(np.floor(value*4+.5)/4),available_at=float(max(z[:,7]))))
            candle_count+=1
            if r['legs']:
                l=r['legs'][len(legs)-1]
                assert l['a']==dict(t=float(ts[0]),price=op,contract=int(c['contract']))
                assert l['b']==dict(t=float(ts[-1]+300),price=close,contract=int(c['contract']))
                assert l['value']==legs[-1]['value'] and l['source_slots']==len(ts)
                assert l['available_at']==max(z[:,7])<=pub
        if len(legs)!=2:
            expected={m:b['levels'] for m in ['projection','placebo']};assert not r['legs']
        else:
            assert len(r['legs'])==2
            expected=independent_decision(legs,r['scale'],r['past'],b['levels'],date.fromisoformat(c['day']).toordinal())
        for m in expected:assert expected[m]==r['decisions'][m]['levels'],(c['day'],m)
    for r in rows:
        c=cc[r['day']];b=base[c['day']];lev=r['levels'];assert r['forecast']==b['forecast']
        if r['method']=='baseline':
            for k,v in b.items():
                if k!='method':assert r[k]==v
        hit=[False,False] if lev is None or not c['target_known'] else (abs(np.array(lev)-c['target'])<=20+1e-8).tolist()
        assert r['hit']==hit and r['joint']==bool(r['forecast'] and all(hit))
        assert r['strict_joint']==bool(r['forecast'] and all(hit) and c['target_known'] and np.all(c['first']>c['pub']))
        if lev is not None:assert lev[0]>=lev[1] and all(v*4==round(v*4) for v in lev)
        for j,s in enumerate(['H','L']):
            assert r['first_'+s+'_future']==bool(c['target_known'] and c['first'][j]>c['pub'])
            post=c['post'];touch=bool(lev is not None and len(post) and np.any((post[:,2]<=lev[j]+1e-8)&(post[:,1]>=lev[j]-1e-8)))
            zone=bool(lev is not None and len(post) and np.any((post[:,2]<=lev[j]+20+1e-8)&(post[:,1]>=lev[j]-20-1e-8)))
            assert r['level_touch'][j]==touch and r['zone_touch'][j]==zone
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_local_source_arithmetic_not_supplier_certification',snapshots=2065,decisions=4130,rows=6195,source_candles_checked=candle_count,source_invalid_snapshots=invalid,
        source_contract_calendar_and_boundaries_verified=True,independent_subset_optima_verified=True,all_N14_rows_exact=True,all_captures_and_contacts_verified=True,no2025plus_read=True,audit_sha256=core.digest(Path(__file__))))
    print('C05 audit PASS2065snapshots4130decisions6195rows')


if __name__=='__main__':main()
