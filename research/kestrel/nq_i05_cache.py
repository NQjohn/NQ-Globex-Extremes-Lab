"""Bounded 2020-2025 minute source; no fit, labels or performance aggregation."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n01 as core
from . import nq_i02 as old
from .nq_i04_build import SOURCE,aggregate

OUT=core.ROOT/'research/kestrel/nq_i05_2026'
PRIVATE=core.ROOT/'data/databento/nq_i05_2026'
CACHE=PRIVATE/'selected_contract_1min_2020_2025.parquet'
PROTOCOL=core.ROOT/'docs/NQ_I05_MINUTE_SELECTION_PROPOSAL.md'


def interval_mask(times,ids,starts,ends,contracts):
    pos=np.searchsorted(starts,times,side='right')-1;safe=np.maximum(pos,0)
    return (pos>=0)&(times<ends[safe])&(ids==contracts[safe])


def main():
    old.verify();OUT.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True)
    assert not CACHE.exists() and not (OUT/'cache_freeze.json').exists()
    days=[d for d in json.loads((old.PRIVATE/'development_events.json').read_text()) if '2020-01-01'<=d['day']<'2026-01-01'];plan={d['day']:d['contract'] for d in days}
    cal=pd.read_csv(old.source.base26.CAL);cal=cal[cal.session.isin(plan)].copy();cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);cal=cal.sort_values('s')
    starts=cal.s.to_numpy();ends=cal.e.to_numpy();contracts=np.array([plan[d] if plan[d] is not None else -1 for d in cal.session]);assert np.all(starts[1:]>=ends[:-1])
    source=pq.ParquetFile(SOURCE);idx=source.schema.names.index('ts_event');begin=pd.to_datetime(starts.min(),unit='s',utc=True);end=pd.to_datetime(ends.max(),unit='s',utc=True);groups=[]
    for i in range(source.num_row_groups):
        st=source.metadata.row_group(i).column(idx).statistics;assert st is not None and st.has_min_max
        if st.max>=begin and st.min<end:groups.append(i)
    sha=core.digest(SOURCE);assert sha=='f76cb2c5a1c9e4034fc1c8a1f23a490cc8a41c244d298bc2483a091fa8b924b0'
    core.save(OUT/'cache_freeze.json',dict(status='before_historical_minute_extraction_no_fit',builder_sha256=core.digest(Path(__file__)),aggregate_sha256=core.digest(Path(__file__).with_name('nq_i04_build.py')),protocol_sha256=core.digest(PROTOCOL),source_sha256=sha,source_bytes=SOURCE.stat().st_size,selected_rowgroups=groups,total_rowgroups=source.num_row_groups,first_session=days[0]['day'],last_session=days[-1]['day'],sessions=len(days),case_source_sha256=core.digest(old.PRIVATE/'development_events.json'),calendar_sha256=core.digest(old.source.base26.CAL),availability='minute_end_historical_assumption_not_received_at'))
    parts=[];read=selected=equal_boundaries=0;previous_max=None;previous_keys=set()
    for n,i in enumerate(groups):
        d=source.read_row_group(i,columns=['ts_event','instrument_id','symbol','open','high','low','close','volume']).to_pandas();read+=len(d)
        assert d.ts_event.is_monotonic_increasing
        first=d.ts_event.iloc[0];last=d.ts_event.iloc[-1]
        if previous_max is not None:
            assert previous_max<=first
            if previous_max==first:
                equal_boundaries+=1;keys=set(map(tuple,d.loc[d.ts_event==first,['ts_event','instrument_id','symbol']].itertuples(index=False,name=None)));assert not keys&previous_keys,'cross-rowgroup duplicate second'
        previous_max=last;previous_keys=set(map(tuple,d.loc[d.ts_event==last,['ts_event','instrument_id','symbol']].itertuples(index=False,name=None)))
        keep=interval_mask(core.epoch_seconds(d.ts_event),d.instrument_id.to_numpy(),starts,ends,contracts)&d.symbol.str.fullmatch(r'NQ[HMUZ]\d{1,2}',na=False).to_numpy()
        d=d[keep].copy();selected+=len(d);assert not d.duplicated(['ts_event','instrument_id','symbol']).any()
        if len(d):parts.append(aggregate(d))
        if n%75==0:print(f'I05 cache rowgroups={n+1}/{len(groups)} selected_seconds={selected}',flush=True)
    minute=aggregate(pd.concat(parts,ignore_index=True),True);minute['timestamp']=minute.timestamp.astype('datetime64[ns, UTC]');minute['bar_end']=minute.timestamp+pd.Timedelta(minutes=1);minute['available_at']=minute.bar_end
    assert not minute.duplicated(['timestamp','instrument_id']).any();assert (minute.printed_seconds<=60).all();assert minute.timestamp.max()<pd.Timestamp('2026-01-01T00:00:00Z')
    assert np.isfinite(minute[['open','high','low','close','volume']].to_numpy()).all() and (minute.volume>=0).all()
    assert (minute.high>=minute[['open','close']].max(axis=1)).all() and (minute.low<=minute[['open','close']].min(axis=1)).all()
    minute.to_parquet(CACHE,index=False)
    manifest=dict(status='historical_minute_cache_no_fit_or_score',sessions=len(days),rowgroups_read=len(groups),raw_rows_read=read,selected_second_rows=selected,minute_rows=len(minute),first=str(minute.timestamp.min()),last=str(minute.timestamp.max()),cache_sha256=core.digest(CACHE),equal_timestamp_boundaries=equal_boundaries,duplicate_second_keys=0,fill_policy='none',contracts='unchanged_I02_Q01',availability='minute_end_assumption')
    core.save(OUT/'cache_manifest.json',manifest);print(manifest,flush=True)


if __name__=='__main__':main()
