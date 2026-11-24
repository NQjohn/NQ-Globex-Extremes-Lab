"""Stream selected-contract 5s bars, fenced by source row-group metadata.

No 2025 price record or boundary row group is decoded. Contract choices come
from the previously frozen causal session ledger; no current-session volume.
"""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from scripts.rebuild_databento_preholdout import SOURCE,select_preholdout_groups,BOUNDARY

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'data/processed/databento_primary_5s_2017_2024.parquet'

def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def aggregate(d):
    return d.sort_values('timestamp',kind='stable').groupby(['session','contract','timestamp'],sort=True).agg(
        open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).reset_index()

def main():
    if DEST.exists(): raise FileExistsError('Immutable cache; do not overwrite')
    ledger_path=ROOT/'results/audit_residual_v3_bounded/session_audit.csv'
    ledger=pd.read_csv(ledger_path)
    chosen=ledger.set_index('session').contract.to_dict()
    raw=pq.ParquetFile(SOURCE); allowed,quarantined=select_preholdout_groups(raw)
    # Require chronological groups; source groups can share a boundary timestamp.
    col=raw.schema.names.index('ts_event')
    maxima=[raw.metadata.row_group(i).column(col).statistics.max for i in allowed]
    if maxima!=sorted(maxima): raise ValueError('Source row groups are not chronological')
    minima=[raw.metadata.row_group(i).column(col).statistics.min for i in allowed]
    if any(a<b for a,b in zip(minima[1:],maxima[:-1])):
        raise ValueError('Source row groups overlap in time; streaming day flush is not proved safe')
    writer=None; carry=[]; count=0; retained=0; decoded=0
    try:
        for n,i in enumerate(allowed):
            d=raw.read_row_group(i,columns=['ts_event','symbol','open','high','low','close','volume']).to_pandas()
            assert d.ts_event.max()<BOUNDARY
            decoded+=len(d)
            d=d[d.ts_event>=pd.Timestamp('2017-01-01T00:00Z')].copy()
            wall=d.ts_event.dt.tz_convert('America/New_York').dt.tz_localize(None)
            d['session']=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
            d=d[d.symbol==d.session.map(chosen)].copy(); retained+=len(d)
            if len(d):
                d['timestamp']=d.ts_event.dt.floor('5s')
                d=d.rename(columns={'symbol':'contract'}).sort_values('ts_event')
                carry.append(aggregate(d))
            # A complete source timestamp boundary must be known before flush.
            if carry:
                joined=pd.concat(carry,ignore_index=True)
                frontier=(pd.Timestamp(maxima[n]).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=6)).strftime('%Y-%m-%d')
                done=joined[joined.session<frontier]
                carry=[joined[joined.session>=frontier]]
                if len(done):
                    out=aggregate(done)
                    table=pa.Table.from_pandas(out,preserve_index=False)
                    if writer is None:writer=pq.ParquetWriter(DEST,table.schema,compression='zstd')
                    writer.write_table(table,row_group_size=20000);count+=len(out)
            if n%100==0:print(f'Native groups {n+1}/{len(allowed)}; source rows {decoded:,}; selected {retained:,}; 5s {count:,}',flush=True)
        if carry and len(pd.concat(carry)):
            out=aggregate(pd.concat(carry,ignore_index=True))
            table=pa.Table.from_pandas(out,preserve_index=False)
            if writer is None:writer=pq.ParquetWriter(DEST,table.schema,compression='zstd')
            writer.write_table(table,row_group_size=20000);count+=len(out)
    finally:
        if writer:writer.close()
    manifest=dict(source=str(SOURCE),source_manifest='data/manifests/databento_preholdout_v2.json',
        selected_row_groups=allowed,unread_boundary_row_groups=quarantined,holdout_price_rows_read=0,
        holdout_start=BOUNDARY.isoformat(),decoded_source_rows=decoded,retained_1s_rows=retained,
        native_5s_rows=count,cache=str(DEST.relative_to(ROOT)),cache_sha256=digest(DEST),
        contract_ledger=str(ledger_path.relative_to(ROOT)),contract_ledger_sha256=digest(ledger_path),
        policy='previous completed-session selected outright; no filling; raw unadjusted prices; reset indicator state at roll',
        boundary_note='end 2024 truncated by deliberately unread straddling source group')
    (ROOT/'data/manifests/native_preholdout_v4.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print({k:v for k,v in manifest.items() if k!='selected_row_groups'},flush=True)

if __name__=='__main__':main()
