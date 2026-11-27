"""Private selected-contract minute cache from authorized 2026 raw rowgroups."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n01 as core
from . import nq_i02 as run

SOURCE=Path('C:/Users/John/Documents/NQ.parquet')
PRIVATE=core.ROOT/'data/databento/nq_i04_2026'
OUT=core.ROOT/'research/kestrel/nq_i04_support_2026'
CACHE=PRIVATE/'selected_contract_1min_2026.parquet'


def aggregate(d,fragments=False):
    keys=['timestamp','instrument_id','symbol']
    if not fragments:
        d=d.sort_values(['ts_event','instrument_id','symbol'],kind='stable').copy();d['timestamp']=d.ts_event.dt.floor('min')
        return d.groupby(keys,sort=True).agg(first_event=('ts_event','min'),last_event=('ts_event','max'),open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum'),printed_seconds=('ts_event','size')).reset_index()
    d=d.sort_values(keys+['first_event'],kind='stable')
    return d.groupby(keys,sort=True).agg(first_event=('first_event','min'),last_event=('last_event','max'),open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum'),printed_seconds=('printed_seconds','sum')).reset_index()


def main():
    run.verify();PRIVATE.mkdir(exist_ok=True,parents=True);OUT.mkdir(exist_ok=True,parents=True)
    assert not CACHE.exists() and not (OUT/'source_manifest.json').exists()
    days=json.loads((run.PRIVATE/'events2026.json').read_text());assert len(days)==155
    cal=pd.read_csv(run.source.base26.CAL);cal=cal[cal.session.isin([d['day'] for d in days])].copy();cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    contracts={d['day']:d['contract'] for d in days};intervals={}
    for row in cal.itertuples():intervals.setdefault(contracts[row.session],[]).append((row.s,row.e))
    begin=pd.to_datetime(cal.s.min(),unit='s',utc=True);end=pd.to_datetime(cal.e.max(),unit='s',utc=True)
    source=pq.ParquetFile(SOURCE);idx=source.schema.names.index('ts_event');groups=[]
    for i in range(source.num_row_groups):
        st=source.metadata.row_group(i).column(idx).statistics;assert st is not None and st.has_min_max
        if st.max>=begin and st.min<end:groups.append(i)
    prior=json.loads((core.ROOT/'research/kestrel/nq_n14_2026_authorized/extract_manifest_2025_2026.json').read_text()) if (core.ROOT/'research/kestrel/nq_n14_2026_authorized/extract_manifest_2025_2026.json').exists() else None
    source_sha=core.digest(SOURCE)
    assert source_sha=='f76cb2c5a1c9e4034fc1c8a1f23a490cc8a41c244d298bc2483a091fa8b924b0'
    core.save(OUT/'source_freeze.json',dict(builder_sha256=core.digest(Path(__file__)),protocol_sha256=core.digest(core.ROOT/'docs/NQ_I04_ONE_MINUTE_SUPPORT_PROTOCOL.md'),source_sha256=source_sha,source_bytes=SOURCE.stat().st_size,source_rows=source.metadata.num_rows,selected_rowgroups=groups,total_rowgroups=source.num_row_groups,case_sha256=core.digest(run.PRIVATE/'events2026.json'),calendar_sha256=core.digest(run.source.base26.CAL),availability='bar_end_assumption_not_certified_receipt',no_fit=True))
    parts=[];read=0;selected=0
    for counter,i in enumerate(groups):
        d=source.read_row_group(i,columns=['ts_event','instrument_id','symbol','open','high','low','close','volume']).to_pandas();read+=len(d)
        t=core.epoch_seconds(d.ts_event);keep=np.zeros(len(d),bool);ids=d.instrument_id.to_numpy()
        for cid,segments in intervals.items():
            relevant=ids==cid
            for s,e in segments:keep|=relevant&(t>=s)&(t<e)
        d=d[keep & d.symbol.str.fullmatch(r'NQ[HMUZ]\d{1,2}',na=False).to_numpy()].copy();selected+=len(d)
        assert not d.duplicated(['ts_event','instrument_id','symbol']).any(),'duplicate source second within rowgroup'
        if len(d):parts.append(aggregate(d))
        if counter%20==0:print(f'I04 rowgroups={counter+1}/{len(groups)} selected_seconds={selected}',flush=True)
    data=aggregate(pd.concat(parts,ignore_index=True),True);data['timestamp']=data.timestamp.astype('datetime64[ns, UTC]');data['bar_end']=data.timestamp+pd.Timedelta(minutes=1);data['available_at']=data.bar_end
    assert not data.duplicated(['timestamp','instrument_id']).any()
    assert (data.high>=data[['open','close']].max(axis=1)).all() and (data.low<=data[['open','close']].min(axis=1)).all()
    assert (data.volume>=0).all() and (data.printed_seconds<=60).all(),'duplicate source seconds or malformed minute'
    data.to_parquet(CACHE,index=False)
    manifest=dict(status='private_source_cache_no_scores',cache_sha256=core.digest(CACHE),source_sha256=source_sha,source_rowgroups_read=len(groups),source_rows_read=read,selected_second_rows=selected,minute_rows=len(data),first=str(data.timestamp.min()),last=str(data.timestamp.max()),selected_contracts_only=True,no_gap_fills=True,availability='minute_end_assumption_not_received_at')
    core.save(OUT/'source_manifest.json',manifest);print(manifest,flush=True)


if __name__=='__main__':main()
