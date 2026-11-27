"""Raw5m reconstruction of direct references and future support oracle."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n11 as model

def main():
    q=json.loads((model.OUT/'diagnostic.json').read_text());assert q['source_sha256']==core.digest(Path(model.__file__))
    trace=json.loads((model.PRIVATE/'reference_lineage.json').read_text())
    data=pd.read_parquet(core.DATA,columns=['timestamp','instrument_id','high','low','available_at']);assert data.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    data=data[data.timestamp<pd.Timestamp('2024-01-01',tz='UTC')].copy();data['day']=core.daykeys(core.epoch_seconds(data.timestamp));groups={k:g for k,g in data.groupby('day',sort=False)}
    cal=pd.read_csv(core.CAL);bounds={day:(pd.to_datetime(g.start,utc=True).min(),pd.to_datetime(g.end,utc=True).max()) for day,g in cal.groupby('session')}
    audit={r['day']:r for r in json.loads((core.OUT/'data_audit.json').read_text())['sessions']};bad={r['day'] for r in json.loads((core.ROOT/'research/kestrel/nq_q01_20261126/audit.json').read_text())['sessions']}
    certified={};sourcechecks=0
    for day,a in audit.items():
        if day>='2024-01-01' or not a['target_known'] or day in bad:continue
        g=groups[day];start,end=bounds[day];b=g[(g.instrument_id==a['contract'])&(g.timestamp>=start)&(g.timestamp<end)]
        certified[day]=dict(contract=a['contract'],end=end.timestamp(),target=[float(b.high.max()),float(b.low.min())])
    for r in trace:
        pub=r['publication'];cid=r['contract'];prior=[(day,z) for day,z in certified.items() if z['contract']==cid and z['end']<pub];prior.sort()
        h=[];l=[]
        for ref in r['references']:
            if ref['window']=='prefix':
                g=groups[r['day']];start,end=bounds[r['day']];b=g[(g.instrument_id==cid)&(g.timestamp>=start)&(g.available_at<=pd.Timestamp(pub,unit='s',tz='UTC'))]
                value=float(b.high.max() if ref['side']=='H' else b.low.min());assert ref['source_ends']==[pub]
            else:
                n=ref['window'];selected=prior[-n:];assert len(selected)==n
                assert ref['source_days']==[d for d,z in selected] and ref['source_ends']==[z['end'] for d,z in selected]
                value=float(max(z['target'][0] for d,z in selected) if ref['side']=='H' else min(z['target'][1] for d,z in selected))
            assert ref['price']==value and ref['contract']==cid
            (h if ref['side']=='H' else l).append(value);sourcechecks+=1
        pairs=sorted((x,y) for x in set(h) for y in set(l) if x>=y)
        assert pairs==[tuple(p) for p in r['pairs']]
        target=certified.get(r['day']);known=target is not None;assert known==r['target_known']
        hit=known and any(abs(x-target['target'][0])<=20+1e-8 and abs(y-target['target'][1])<=20+1e-8 for x,y in pairs)
        assert bool(hit)==r['oracle_joint']
    core.save(model.OUT/'independent_audit.json',dict(contexts=len(trace),references_reconstructed=sourcechecks,
        source_prices_dates_contracts_and_known_labels_checked=True,all_pairs_and_oracles_reconstructed=True,
        no2024_capture_scores=True,holdout_price_rows_read=0,source_sha256=core.digest(Path(__file__))))
    print('N11 independent raw-source audit PASS',len(trace),sourcechecks)

if __name__=='__main__':main()
