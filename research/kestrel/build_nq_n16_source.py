"""Stream existing fenced native5s; audit same-contract 71-parent identities."""
import json
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n16_source as source

PRIVATE=source.core.ROOT/'data/databento/nq_n16_source_20261126'

def main():
    core=source.core;pre=json.loads((source.OUT/'preflight.json').read_text());assert core.digest(source.SOURCE)==pre['source_sha256'] and core.digest(Path(source.__file__))==pre['source_code_sha256']
    f=pq.ParquetFile(source.SOURCE);index=f.schema.names.index('timestamp')
    for i in range(f.num_row_groups):assert f.metadata.row_group(i).column(index).statistics.max<pd.Timestamp('2025-01-01',tz='UTC')
    old=json.loads((source.OUT/'contract_metadata_audit.json').read_text())['sessions'];expected={(r['day'],r['Q01_symbol']):r for r in old};out={};seen=set()
    parents=pd.read_parquet(core.DATA,columns=['timestamp','contract','open','high','low','close','volume']);parents['session']=core.daykeys(core.epoch_seconds(parents.timestamp));parent_groups={k:g for k,g in parents.groupby(['session','contract'],sort=False)}
    def flush(key,parts):
        if key is None:return
        assert key not in seen;seen.add(key)
        if key in expected:
            pub=pd.Timestamp(core.stamp(key[0],'00:00'),unit='s',tz='UTC');p=parent_groups.get(key,parents.iloc[:0]);result=source.profile(pd.concat(parts,ignore_index=True),p,key[0],key[1],pub)
            out[key[0]]=dict(day=key[0],contract=key[1],instrument_id=expected[key]['Q01_instrument_id'],publication=pub.isoformat(),**result)
    key=None;parts=[]
    for count,batch in enumerate(f.iter_batches(batch_size=200000,use_threads=False)):
        d=batch.to_pandas();assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
        for k,g in d.groupby(['session','contract'],sort=False):
            if key is not None and k!=key:flush(key,parts);parts=[]
            key=k;parts.append(g)
        if count%20==0:print('source batches',count+1,'matched days',len(out),flush=True)
    flush(key,parts)
    for r in old:
        if r['day'] not in out:out[r['day']]=dict(day=r['day'],contract=r['Q01_symbol'],instrument_id=r['Q01_instrument_id'],publication=pd.Timestamp(core.stamp(r['day'],'00:00'),unit='s',tz='UTC').isoformat(),available=False,value=None,reason='no_matching_native_contract')
    contexts=[out[r['day']] for r in old];assert len(contexts)==2065
    core.save(PRIVATE/'contexts.json',contexts)
    summary={}
    for cohort in ['initial','validation','evaluation']:
        rr=[r for r in contexts if core.cohort(r['day'])==cohort];summary[cohort]=dict(sessions=len(rr),available=sum(r['available'] for r in rr),reasons=dict(Counter(r['reason'] or 'available' for r in rr)))
    core.save(source.OUT/'coverage_audit.json',dict(status='source_only_not_predictive_result',summary=summary,all_scheduled_sessions_retained=True,source_sha256=pre['source_sha256'],contexts_sha256=core.digest(PRIVATE/'contexts.json'),builder_sha256=core.digest(Path(__file__)),profile_sha256=core.digest(Path(source.__file__)),native_contracts_seen=len(seen),no_contract_substitution=True,no2025plus_decoded=True,new_level_evaluations=0))
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':main()
