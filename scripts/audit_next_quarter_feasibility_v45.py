"""Metadata-only next-quarter source feasibility; never reads price columns."""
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
SNAPSHOTS = 'data/processed/market_math_examples_v8.json'
CALENDAR = 'configs/cme_nq_calendar_2017_2024_v2.csv'
PARSER = 'src/data/rollovers.py'
CODE = 'scripts/audit_next_quarter_feasibility_v45.py'
MANIFEST = 'data/manifests/next_quarter_feasibility_v45.json'


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def summarize(records):
    d = pd.DataFrame(records)
    return dict(sessions=len(d), expected_slots_per_session=d.expected.value_counts().sort_index().to_dict(),
        expected_slot_total=int(d.expected.sum()), front_any=int((d.front > 0).sum()),
        front_full=int((d.front == d.expected).sum()), next_any=int((d.next > 0).sum()),
        paired_any=int((d.paired > 0).sum()), paired_full=int((d.paired == d.expected).sum()),
        paired_last_eligible_slot=int(d['last'].sum()), paired_slot_total=int(d.paired.sum()),
        paired_slot_quantiles={str(k): float(v) for k, v in d.paired.quantile([0, .25, .5, .75, 1]).items()},
        ambiguous_next_alias_sessions=int(d.aliases.sum()), duplicate_front_next_timestamp_rows=int(d.duplicates.sum()),
        mapping_errors=int(d.mapping_errors.sum()),
        by_year={str(y): dict(sessions=len(g), paired_any=int((g.paired > 0).sum()),
            paired_full=int((g.paired == g.expected).sum()), paired_last_eligible_slot=int(g['last'].sum()),
            paired_slot_total=int(g.paired.sum())) for y, g in d.groupby('year')})


def audit_mode(rows, groups, starts, empty, lag_seconds):
    results = []
    delta = pd.Timedelta(seconds=lag_seconds)
    for q in rows:
        cut = pd.Timestamp(q['cutoff'])
        start = pd.Timestamp(starts.loc[q['session']])
        grid = pd.date_range(start, cut-pd.Timedelta(minutes=5), freq='5min')
        expected = set(t for t in grid if t+pd.Timedelta(minutes=5)+delta <= cut)
        g = groups.get(q['session'], empty)
        g = g[(g.timestamp >= start) & (g.timestamp < cut) & (g.available_at <= cut)
            & (g.timestamp+pd.Timedelta(minutes=5)+delta <= cut)]
        next_key = expiry_key(q['contract'], cut)+3
        symbols = []
        errors = 0
        for symbol in g.contract.unique():
            try:
                if expiry_key(symbol, cut) == next_key:
                    symbols.append(symbol)
            except ValueError:
                errors += 1
        f = g[g.contract == q['contract']]
        n = g[g.contract.isin(symbols)]
        fs, ns = set(f.timestamp), set(n.timestamp)
        pair = fs & ns & expected
        results.append(dict(year=q['session'][:4], front=len(fs & expected), next=len(ns & expected),
            expected=len(expected), paired=len(pair), last=max(expected) in pair,
            aliases=int(len(symbols) > 1), mapping_errors=errors,
            duplicates=int(f.timestamp.duplicated().sum()+n.timestamp.duplicated().sum())))
    return summarize(results)


def main():
    source_hash = sha(SOURCE)
    assert source_hash == '02a7109680991c9d3a76acf4b69b9077474511d3eacd19592ccb632d5ba10353'
    assert sha(SNAPSHOTS) == '0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    # Only these three market-data columns are decoded. Snapshot target/features are ignored.
    b = pd.read_parquet(ROOT/SOURCE, columns=['timestamp', 'available_at', 'contract'])
    assert len(b) == 873000 and b.timestamp.max() < pd.Timestamp('2025-01-01T00:00Z')
    rows = [{k: v[k] for k in ['session', 'contract', 'cutoff']}
        for v in json.loads((ROOT/SNAPSHOTS).read_text())
        if v['mode'] == 'midnight' and '2019-01-01' <= v['session'] < '2025-01-01']
    assert len(rows) == len({v['session'] for v in rows}) == 1551
    starts = pd.read_csv(ROOT/CALENDAR).groupby('session').start.min()
    wall = b.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    b['session'] = (wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: g for s, g in b.groupby('session')}
    modes = {name: dict(assumed_delivery_lag_seconds=lag,
        last_eligible_bar_start_ny=('23:55' if lag == 0 else '23:50'),
        **audit_mode(rows, groups, starts, b.iloc[:0], lag))
        for name, lag in [('bar_end', 0), ('bar_end_plus_60s', 60)]}
    assert modes['bar_end']['paired_slot_total'] == 36500
    assert modes['bar_end']['paired_any'] == 1543 and modes['bar_end']['paired_full'] == 57
    assert modes['bar_end']['paired_last_eligible_slot'] == 380
    assert modes['bar_end']['expected_slot_total'] == 1551*72
    assert modes['bar_end_plus_60s']['expected_slot_total'] == 1551*71
    manifest = dict(version='v45', purpose='Metadata-only feasibility before price/value/performance analysis',
        source=SOURCE, source_sha256=source_hash, source_rows=873000,
        decoded_columns=['timestamp', 'available_at', 'contract'],
        source_schema={f.name: str(f.type) for f in pq.ParquetFile(ROOT/SOURCE).schema_arrow},
        source_first_timestamp=b.timestamp.min().isoformat(), source_last_timestamp=b.timestamp.max().isoformat(),
        source_all_available_at_equals_timestamp_plus5min=bool((b.available_at == b.timestamp+pd.Timedelta(minutes=5)).all()),
        source_manifest='data/manifests/databento_preholdout_v2.json',
        source_manifest_sha256=sha('data/manifests/databento_preholdout_v2.json'),
        snapshots=SNAPSHOTS, snapshots_sha256=sha(SNAPSHOTS),
        snapshot_fields_used=['session', 'mode', 'contract', 'cutoff'],
        calendar=CALENDAR, calendar_sha256=sha(CALENDAR), parser=PARSER, parser_sha256=sha(PARSER),
        code=CODE, code_sha256=sha(CODE), cohort_sessions=1551,
        cohort_period='2019-01-01 <= session < 2025-01-01; all frozen v8 midnight snapshots',
        mapping='Existing expiry_key(front, cutoff)+3 calendar months; next symbol must occur in eligible observed prefix; not volume-selected',
        mapping_limits='NQ[HMUZ] plus1/2digits; year resolved by as_of-relative nearest candidate in year-2..year+7; no certified instrument-definition security master; no-alias result limited to observed eligible prefixes',
        prefix='Calendar session minimum segment start (18NY) to midnight; timestamp grid5min; both source available_at<=cutoff and timestamp+5min+assumed_lag<=cutoff',
        lag_variant='60s research assumption borrowed from native research convention; not measured receipt latency; chosen before price/value/performance analysis',
        modes=modes, price_columns_decoded=0, volume_columns_decoded=0, target_fields_used=0,
        holdout_price_rows_read=0, fits=0, performance_calculations=0,
        limitations=['Missing bars are not zero trades or proof of capture failure',
            'Raw unadjusted outright symbols; no continuous-series or rollover return adjustment inferred',
            'Maturities2025 observed during2024 allowed; no timestamp2025+ decoded',
            'Slot pairing establishes metadata coexistence, not synchronous last-trade price quality',
            'Full source schema from footer only; raw licensed rows never exported'])
    raw = (json.dumps(manifest, indent=2, allow_nan=False)+'\n').encode()
    path = ROOT/MANIFEST
    if path.exists():
        assert path.read_bytes() == raw, 'Immutable feasibility manifest rebuild differs'
    else:
        path.write_bytes(raw)
    print(json.dumps(dict(manifest=MANIFEST, manifest_sha256=sha(MANIFEST), modes=modes), indent=2))


if __name__ == '__main__':
    main()
