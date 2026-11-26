"""Build next-quarter context only after source/builder protocol freeze."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
from src.features.next_curve_v45 import COLUMNS, augment_rows, plan_pairs

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'data/processed/market_math_examples_v8.json'
PARENT = 'data/manifests/market_math_features_v8.json'
FIVE = 'data/processed/databento_5m_all_contracts_2017_2024.parquet'
NATIVE = 'data/processed/databento_primary_5s_2017_2024.parquet'
CALENDAR = 'configs/cme_nq_calendar_2017_2024_v2.csv'
OUTPUT = 'data/processed/next_curve_examples_v45.json'
GROUPS = 'configs/next_curve_feature_groups_v45.json'
MANIFEST = 'data/manifests/next_curve_features_v45.json'
PROTOCOL = 'docs/NEXT_CURVE_V45_PROTOCOL.md'
EVIDENCE = ['data/manifests/next_quarter_feasibility_v45.json',
    'data/manifests/next_quarter_event_timing_v45.json', 'data/manifests/native_preholdout_v4.json']
CODE = ['scripts/build_next_curve_v45.py', 'src/features/next_curve_v45.py', 'src/data/rollovers.py']


def read(name):
    return json.loads((ROOT/name).read_text())


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fence_metadata(name):
    """Require every row group provably pre2025 BEFORE decoding price columns."""
    f = pq.ParquetFile(ROOT/name)
    index = f.schema_arrow.names.index('timestamp')
    for i in range(f.num_row_groups):
        s = f.metadata.row_group(i).column(index).statistics
        assert s is not None and s.has_min_max
        assert pd.Timestamp(s.max) < pd.Timestamp('2025-01-01T00:00Z')
    return f.metadata.num_rows


def immutable_json(name, value):
    raw = (json.dumps(value, indent=2, allow_nan=False)+'\n').encode()
    p = ROOT/name
    if p.exists():
        assert p.read_bytes() == raw, ('Immutable rebuild differs', name)
    else:
        p.write_bytes(raw)


def main():
    assert sha(INPUT) == read(PARENT)['output_sha256'] == '0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    assert sha(FIVE) == read(EVIDENCE[0])['source_sha256'] == '02a7109680991c9d3a76acf4b69b9077474511d3eacd19592ccb632d5ba10353'
    assert sha(NATIVE) == read(EVIDENCE[2])['cache_sha256'] == '31d236f32e27107434a5fb8cdc848f1e3e0b0f0b88e61bf75c0f1bc49a6ada94'
    source_rows = fence_metadata(FIVE)
    native_rows = fence_metadata(NATIVE)
    rows = read(INPUT)
    assert len(rows) == 4130 and all(r['session'] < '2025-01-01' for r in rows)
    starts = pd.read_csv(ROOT/CALENDAR).groupby('session').start.min().to_dict()
    # Metadata-only selection determines all native keys before any price decoding.
    meta = pd.read_parquet(ROOT/FIVE, columns=['timestamp', 'available_at', 'contract', 'last_event'])
    wall = meta.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    meta['_session'] = (wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: g for s, g in meta.groupby('_session')}
    wanted = []
    for r in rows:
        p, _ = plan_pairs(r, groups.get(r['session'], meta.iloc[:0]), starts[r['session']])
        if len(p):
            wanted.extend((r['session'], r['contract'], t) for t in p.anchor_bucket)
    keys = pd.DataFrame(wanted, columns=['session', 'contract', 'timestamp']).drop_duplicates()
    # Native cache is primary-contract only. Timestamp predicate limits returned price
    # observations to requested buckets; enforce same session/contract in the key join.
    predicate = ds.field('timestamp').isin(pa.array(keys.timestamp))
    native = ds.dataset(ROOT/NATIVE, format='parquet').to_table(
        columns=['session', 'contract', 'timestamp', 'close'], filter=predicate).to_pandas()
    native = native.merge(keys, on=['session', 'contract', 'timestamp'], validate='many_to_one')
    five = pd.read_parquet(ROOT/FIVE, columns=['timestamp', 'available_at', 'contract', 'last_event', 'close', 'volume'])
    output = augment_rows(rows, five, native, starts)
    assert len(output) == 4130
    groups_config = read('configs/market_math_feature_groups_v8.json')
    groups_config['next_curve'] = COLUMNS
    immutable_json(OUTPUT, output)
    immutable_json(GROUPS, groups_config)
    reasons = sorted(set(r['next_curve_reason'] for r in output))
    counts = {mode: dict(rows=sum(r['mode'] == mode for r in output),
        available_rows=sum(r['mode'] == mode and r['features'][COLUMNS[0]] == 1 for r in output))
        for mode in ['globex_open', 'midnight']}
    manifest = dict(input=INPUT, input_sha256=sha(INPUT), output=OUTPUT, output_sha256=sha(OUTPUT),
        parent_feature_manifest=PARENT, parent_manifest_sha256=sha(PARENT),
        bar_cache=FIVE, bar_cache_sha256=sha(FIVE), native_cache=NATIVE, native_cache_sha256=sha(NATIVE),
        source_rows=source_rows, native_source_rows=native_rows, native_requested_keys=len(keys), native_returned_rows=len(native),
        calendar=CALENDAR, calendar_sha256=sha(CALENDAR),
        feature_groups=GROUPS, feature_groups_sha256=sha(GROUPS), new_columns=COLUMNS,
        parent_feature_groups='configs/market_math_feature_groups_v8.json',
        parent_feature_groups_sha256=sha('configs/market_math_feature_groups_v8.json'),
        code_files_sha256={name: sha(name) for name in CODE},
        evidence_files_sha256={name: sha(name) for name in EVIDENCE},
        protocol=PROTOCOL, protocol_sha256=sha(PROTOCOL), rows=len(output), counts_by_mode=counts,
        reason_counts={reason: sum(r['next_curve_reason'] == reason for r in output) for reason in reasons},
        legacy_rows_and_values_preserved=True, assumed_lag_seconds=60, receive_time_certified=False,
        holdout_price_rows_read=0, adjustment_policy='Raw same-contract prices; no cross-roll return or adjustment',
        policy='Next quarter exactexpiry+3; observed-prefix-only mapping; same5m records; front native5s at next last1s bucket; no fill or coverage threshold')
    immutable_json(MANIFEST, manifest)
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
