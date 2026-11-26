"""Metadata-only sparse next-quarter event-bucket timing feasibility."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pyarrow.parquet as pq
from src.data.rollovers import expiry_key

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'data/processed/databento_5m_all_contracts_2017_2024.parquet'
NATIVE = 'data/processed/databento_primary_5s_2017_2024.parquet'
PRIOR = 'data/manifests/next_quarter_feasibility_v45.json'
SNAPSHOTS = 'data/processed/market_math_examples_v8.json'
CALENDAR = 'configs/cme_nq_calendar_2017_2024_v2.csv'
CODE = 'scripts/audit_next_quarter_event_timing_v45.py'
OUTPUT = 'data/manifests/next_quarter_event_timing_v45.json'


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def quantiles(values):
    return {str(k): float(v) for k, v in pd.Series(values, dtype=float).quantile([0, .25, .5, .75, 1]).items()}


def main():
    prior = json.loads((ROOT/PRIOR).read_text())
    assert sha(SOURCE) == prior['source_sha256']
    assert prior['source_all_available_at_equals_timestamp_plus5min'] is True
    native_manifest = json.loads((ROOT/'data/manifests/native_preholdout_v4.json').read_text())
    assert sha(NATIVE) == native_manifest['cache_sha256'] == '31d236f32e27107434a5fb8cdc848f1e3e0b0f0b88e61bf75c0f1bc49a6ada94'
    assert sha(SNAPSHOTS) == prior['snapshots_sha256']
    assert sha(CALENDAR) == prior['calendar_sha256']
    b = pd.read_parquet(ROOT/SOURCE, columns=['timestamp', 'contract', 'last_event'])
    assert len(b) == 873000 and b.timestamp.max() < pd.Timestamp('2025-01-01T00:00Z')
    assert ((b.last_event >= b.timestamp) & (b.last_event < b.timestamp+pd.Timedelta(minutes=5))).all()
    wall = b.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    b['session'] = (wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: g for s, g in b.groupby('session')}
    starts = pd.read_csv(ROOT/CALENDAR).groupby('session').start.min()
    rows = [{k: r[k] for k in ['session', 'contract', 'cutoff']}
        for r in json.loads((ROOT/SNAPSHOTS).read_text())
        if r['mode'] == 'midnight' and '2019-01-01' <= r['session'] < '2025-01-01']
    assert len(rows) == 1551
    pairs = []
    aliases = duplicates = 0
    for q in rows:
        cut = pd.Timestamp(q['cutoff'])
        g = groups.get(q['session'], b.iloc[:0])
        # Prior source-hash-bound metadata audit proves available_at=timestamp+5min.
        # Thus this also imposes source available_at<=cut, without decoding it again.
        g = g[(g.timestamp >= pd.Timestamp(starts.loc[q['session']]))
            & (g.timestamp+pd.Timedelta(minutes=5, seconds=60) <= cut)]
        nextkey = expiry_key(q['contract'], cut)+3
        symbols = [s for s in g.contract.unique() if expiry_key(s, cut) == nextkey]
        aliases += int(len(symbols) > 1)
        front = g[g.contract == q['contract']]
        nxt = g[g.contract.isin(symbols)]
        duplicates += int(front.timestamp.duplicated().sum()+nxt.timestamp.duplicated().sum())
        p = front[['timestamp', 'last_event']].merge(nxt[['timestamp', 'last_event']],
            on='timestamp', suffixes=('_front', '_next'), validate='one_to_one')
        for v in p.itertuples(index=False):
            bucket = v.last_event_next.floor('5s')
            assert bucket+pd.Timedelta(seconds=65) <= cut
            pairs.append(dict(session=q['session'], contract=q['contract'], timestamp=bucket,
                five_minute_timestamp=v.timestamp, cutoff=cut,
                last_event_skew_seconds=abs((v.last_event_front-v.last_event_next).total_seconds()),
                next_event_bucket_offset_seconds=(v.last_event_next-bucket).total_seconds()))
    p = pd.DataFrame(pairs)
    assert len(p) == prior['modes']['bar_end_plus_60s']['paired_slot_total'] == 36120
    keys = ['session', 'contract', 'timestamp']
    wanted = p[keys].drop_duplicates()
    assert len(wanted) == len(p)
    found = []
    scanned = 0
    native_max = None
    for batch in pq.ParquetFile(ROOT/NATIVE).iter_batches(batch_size=500000, columns=keys):
        d = batch.to_pandas()
        scanned += len(d)
        mx = d.timestamp.max()
        assert mx < pd.Timestamp('2025-01-01T00:00Z')
        native_max = mx if native_max is None else max(native_max, mx)
        # Join metadata only; primary native cache was selected before each session.
        hits = d.merge(wanted, on=keys, how='inner')
        if len(hits):
            found.append(hits)
    found = pd.concat(found, ignore_index=True) if found else wanted.iloc[:0]
    native_duplicates = int(found.duplicated(keys).sum())
    matched = p.merge(found.drop_duplicates(keys).assign(native_present=True), on=keys, how='left', validate='one_to_one')
    matched['native_present'] = matched.native_present.eq(True)
    counts = matched.groupby('session').native_present.agg(['size', 'sum'])
    by_year = {}
    for y, g in matched.groupby(matched.session.str[:4]):
        by_year[y] = dict(eligible_paired5m_rows=len(g), event_bucket_matched_rows=int(g.native_present.sum()),
            event_bucket_matched_sessions=int(g[g.native_present].session.nunique()))
    manifest = dict(version='v45_event_timing', cohort_sessions=1551,
        source=SOURCE, source_sha256=sha(SOURCE), source_rows=873000,
        decoded_5m_columns=['timestamp', 'contract', 'last_event'],
        native_source=NATIVE, native_source_sha256=sha(NATIVE), native_rows_scanned=scanned,
        decoded_native_columns=keys, native_last_timestamp=native_max.isoformat(),
        native_manifest='data/manifests/native_preholdout_v4.json',
        native_manifest_sha256=sha('data/manifests/native_preholdout_v4.json'),
        preceding_feasibility_manifest=PRIOR, preceding_feasibility_manifest_sha256=sha(PRIOR),
        snapshots=SNAPSHOTS, snapshots_sha256=sha(SNAPSHOTS), snapshot_fields_used=['session', 'mode', 'contract', 'cutoff'],
        calendar=CALENDAR, calendar_sha256=sha(CALENDAR),
        parser='src/data/rollovers.py', parser_sha256=sha('src/data/rollovers.py'),
        aggregation_code='scripts/rebuild_databento_preholdout.py', aggregation_code_sha256=sha('scripts/rebuild_databento_preholdout.py'),
        code=CODE, code_sha256=sha(CODE), assumed_delivery_lag_seconds=60,
        eligible_paired5m_rows=len(p), eligible_paired5m_sessions=int(p.session.nunique()),
        event_bucket_matched_rows=int(matched.native_present.sum()),
        event_bucket_matched_sessions=int(matched[matched.native_present].session.nunique()),
        sessions_all_available_pairs_event_matched=int((counts['sum'] == counts['size']).sum()),
        event_bucket_match_fraction=float(matched.native_present.mean()), by_year=by_year,
        ambiguous_next_alias_sessions=aliases, duplicate_front_next5m_timestamps=duplicates,
        duplicate_native_matching_keys=native_duplicates,
        last_event_front_next_abs_skew_seconds_quantiles=quantiles(p.last_event_skew_seconds),
        next_event_to_native_bucket_start_seconds_quantiles=quantiles(p.next_event_bucket_offset_seconds),
        maximum_within_bucket_close_time_bound_seconds=5,
        native_bucket_plus5s_plus60s_le_cutoff_all=True,
        source_last_event_within_5m_bucket_all=True,
        definition='last_event is last OHLCV1s source record bucket timestamp, not last trade or receipt; native front key=floor(next last_event,5s), same session/current front contract',
        availability='5m source metadata availability inherited by exact SHA from preceding audit; timestamp+5min+60s<=cut; front native bucket+5s+60s<=cut',
        limitations=['Close observations may differ within the5s bucket; conservative bound5s, not exact synchronous quotes',
            'No actual event-level last trade or receipt timing established',
            'Missing native bucket is not zero trading or proof of capture failure',
            'Symbol-year mapping remains as_of-relative, without certified security master',
            'No prices, volume, targets, features, fits or performance analyzed; no raw licensed rows exported'],
        price_columns_decoded=0, volume_columns_decoded=0, target_fields_used=0, holdout_price_rows_read=0)
    raw = (json.dumps(manifest, indent=2, allow_nan=False)+'\n').encode()
    dest = ROOT/OUTPUT
    if dest.exists():
        assert dest.read_bytes() == raw, 'Immutable event timing rebuild differs'
    else:
        dest.write_bytes(raw)
    print(json.dumps(dict(manifest=OUTPUT, manifest_sha256=sha(OUTPUT), **{k: manifest[k] for k in [
        'eligible_paired5m_rows', 'eligible_paired5m_sessions', 'event_bucket_matched_rows',
        'event_bucket_matched_sessions', 'sessions_all_available_pairs_event_matched',
        'duplicate_native_matching_keys', 'last_event_front_next_abs_skew_seconds_quantiles',
        'next_event_to_native_bucket_start_seconds_quantiles', 'code_sha256']}), indent=2))


if __name__ == '__main__':
    main()
