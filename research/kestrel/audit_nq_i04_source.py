"""Source parity and cross-rowgroup duplicate audit; no scores."""
import json
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
from . import nq_i04_build as build
from . import nq_i02 as run
from . import nq_n01 as core


def main():
    manifest=json.loads((build.OUT/'source_manifest.json').read_text());freeze=json.loads((build.OUT/'source_freeze.json').read_text())
    assert core.digest(build.CACHE)==manifest['cache_sha256'];assert core.digest(Path(build.__file__))==freeze['builder_sha256']
    raw=pq.ParquetFile(build.SOURCE);previous_max=None;previous_keys=set();boundary_equalities=0;duplicates=0
    for i in freeze['selected_rowgroups']:
        d=raw.read_row_group(i,columns=['ts_event','instrument_id','symbol']).to_pandas();assert d.ts_event.is_monotonic_increasing
        first=d.ts_event.iloc[0];last=d.ts_event.iloc[-1]
        if previous_max is not None:
            assert first>=previous_max,'source globally unordered'
            if first==previous_max:
                boundary_equalities+=1;keys=set(map(tuple,d.loc[d.ts_event==first,['ts_event','instrument_id','symbol']].itertuples(index=False,name=None)));duplicates+=len(keys&previous_keys)
        previous_max=last;previous_keys=set(map(tuple,d.loc[d.ts_event==last,['ts_event','instrument_id','symbol']].itertuples(index=False,name=None)))
    assert duplicates==0,'duplicate second key across raw rowgroups'
    m=pd.read_parquet(build.CACHE);m['timestamp']=m.timestamp.dt.floor('5min');fields=['open','high','low','close','volume']
    m=m.groupby(['timestamp','instrument_id'],sort=True).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).reset_index()
    old=pd.read_parquet(run.source.base26.NEW);compare=m.merge(old[['timestamp','instrument_id']+fields],on=['timestamp','instrument_id'],how='left',validate='one_to_one',suffixes=('_minute','_five'))
    assert len(compare)==len(m) and compare[[f'{k}_five' for k in fields]].notna().all().all()
    diffs={k:float((compare[k+'_minute']-compare[k+'_five']).abs().max()) for k in fields};assert max(diffs.values())==0,diffs
    audit=dict(status='PASS_source_aggregation_parity_not_receipt_certification',minute_rows=len(pd.read_parquet(build.CACHE,columns=['timestamp'])),compared_five_minute_bars=len(compare),max_absolute_OHLCV_differences=diffs,raw_groups_checked=len(freeze['selected_rowgroups']),globally_ordered_timestamps=True,equal_timestamp_group_boundaries=boundary_equalities,duplicate_second_keys_across_boundaries=duplicates,source_manifest_sha256=core.digest(build.OUT/'source_manifest.json'),script_sha256=core.digest(Path(__file__)))
    core.save(build.OUT/'source_audit.json',audit);print(audit,flush=True)


if __name__=='__main__':main()
