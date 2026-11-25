"""Inspect local file names and Parquet schemas, never price rows or secrets."""
from pathlib import Path
import json
import os
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]


def main():
    roots = ['D:/Projets', 'C:/Users/John/Documents', 'C:/Users/John/Downloads']
    skip = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', '.next',
            'backups', '.vendor', 'site-packages'}
    seen = set(); candidates = []; ohlcv = []; errors = []; count = 0
    for root in roots:
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in skip]
            for name in files:
                p = Path(base)/name
                if not name.lower().endswith(('.parquet', '.dbn', '.dbn.zst', '.dbn.gz')): continue
                identity = str(p.resolve()).lower()
                if identity in seen: continue
                seen.add(identity)
                if not name.lower().endswith('.parquet'):
                    candidates.append(dict(path=str(p), kind='dbn', bytes=p.stat().st_size)); continue
                try:
                    meta = pq.ParquetFile(p)
                    cols = meta.schema_arrow.names; count += 1
                    trade = ('price' in cols and 'size' in cols and any(c in cols for c in ['ts_recv', 'ts_event', 'timestamp'])
                             and any(c in cols for c in ['side', 'aggressor_side']))
                    book = any(c in cols for c in ['bid_px_00', 'ask_px_00', 'bid_size', 'ask_size'])
                    if trade or book:
                        candidates.append(dict(path=str(p), columns=cols, rows=meta.metadata.num_rows))
                    if p.parent == Path('C:/Users/John/Documents') and name == 'NQ.parquet':
                        ohlcv.append(dict(path=str(p), columns=cols, rows=meta.metadata.num_rows))
                except Exception:
                    errors.append(str(p))
    result = dict(scope=roots, formats=['parquet schema/footer', 'DBN file names'],
        excluded_directories=sorted(skip), unique_parquet_schemas_checked=count,
        raw_event_candidates=candidates, known_nq_source=ohlcv, unreadable_files=errors,
        env_key_present=bool(os.environ.get('DATABENTO_API_KEY')),
        price_rows_decoded=0, limitations='Does not certify absence on all drives, CSV/archives, excluded folders, or remote accounts; side-only strategy ledgers are not exchange trades')
    (ROOT/'data/manifests/order_flow_inventory_v18.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
