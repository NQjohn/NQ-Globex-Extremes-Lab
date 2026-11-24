"""Stream local Databento outrights without reading any final-test row group.

All group max timestamps must be before 2025-01-01. The straddling group is
skipped and reported; it is never read to avoid exposing any holdout observations.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import hashlib
import json
import pandas as pd
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(r'C:\Users\John\Documents\NQ.parquet')
DEST=ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet'
START=pd.Timestamp('2017-01-01T00:00:00Z')
BOUNDARY=pd.Timestamp('2025-01-01T00:00:00Z')


def select_preholdout_groups(raw,start=START,boundary=BOUNDARY):
    """Return allowed groups and quarantined straddlers using metadata only."""
    idx=raw.schema.names.index('ts_event')
    selected=[]; straddling=[]
    for i in range(raw.num_row_groups):
        stat=raw.metadata.row_group(i).column(idx).statistics
        if stat is None or not stat.has_min_max:
            raise ValueError('Cannot prove row-group boundary without metadata')
        if stat.min < boundary <= stat.max:
            straddling.append(i)
        if stat.max < boundary and stat.max >= start:
            selected.append(i)
    return selected,straddling


def main():
    if DEST.exists():
        raise FileExistsError('Existing cache is immutable; verify manifest or use a new filename')
    raw=pq.ParquetFile(SOURCE)
    selected,straddling=select_preholdout_groups(raw)
    parts=[]; raw_rows=0; outright_rows=0
    for n,i in enumerate(selected):
        d=raw.read_row_group(i,columns=['ts_event','instrument_id','symbol','open','high','low','close','volume']).to_pandas()
        if (d.ts_event >= BOUNDARY).any():
            raise AssertionError('Holdout fence violation')
        d=d[d.ts_event>=START]; raw_rows+=len(d)
        d=d[d.symbol.str.fullmatch(r'NQ[HMUZ]\d{1,2}',na=False)].copy()
        outright_rows+=len(d)
        if len(d):
            d['timestamp']=d.ts_event.dt.floor('5min')
            part=d.groupby(['timestamp','symbol','instrument_id'],sort=False).agg(
                first_event=('ts_event','min'),last_event=('ts_event','max'),open=('open','first'),high=('high','max'),
                low=('low','min'),close=('close','last'),volume=('volume','sum'),printed_seconds=('ts_event','size')).reset_index()
            parts.append(part)
        if n%100==0:
            print(f'raw groups {n+1}/{len(selected)}; outright rows {outright_rows:,}',flush=True)
    data=pd.concat(parts,ignore_index=True).sort_values(['timestamp','symbol','instrument_id','first_event'])
    data=data.groupby(['timestamp','symbol','instrument_id'],sort=True).agg(
        first_event=('first_event','min'),last_event=('last_event','max'),open=('open','first'),high=('high','max'),low=('low','min'),
        close=('close','last'),volume=('volume','sum'),printed_seconds=('printed_seconds','sum')).reset_index()
    data=data.rename(columns={'symbol':'contract'})
    data['timestamp']=data.timestamp.astype('datetime64[ns, UTC]')
    data['bar_end']=data.timestamp+pd.Timedelta(minutes=5)
    data['available_at']=data.bar_end
    data.to_parquet(DEST,index=False)
    manifest=dict(source=str(SOURCE),source_bytes=SOURCE.stat().st_size,source_rows_metadata=raw.metadata.num_rows,
        input_kind='real_Databento_OHLCV1s_local',selected_row_groups=selected,unread_boundary_row_groups=straddling,
        holdout_start=BOUNDARY.isoformat(),holdout_price_rows_read=0,raw_preholdout_rows=raw_rows,outright_rows=outright_rows,
        five_minute_rows=len(data),first=str(data.timestamp.min()),last=str(data.timestamp.max()),
        source_sha256=hashlib.file_digest(SOURCE.open('rb'),'sha256').hexdigest(),
        cache_sha256=hashlib.file_digest(DEST.open('rb'),'sha256').hexdigest(),
        source_hash_note='Byte hashing only, no final-test decoding; no raw market data uploaded',
        availability_assumption='OHLCV bar-end; actual feed delay not present in archive',
        aggregation='all outright NQ contracts retained, no volume-based selection yet, no filling or price adjustment')
    (ROOT/'data/manifests/databento_preholdout_v2.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k!='selected_row_groups'},indent=2),flush=True)


if __name__=='__main__':
    main()
