"""Causal next-quarter context, anchored to a contemporaneous front5s bucket."""
from copy import deepcopy
import math
import numpy as np
import pandas as pd
from src.data.rollovers import expiry_key

COLUMNS = ['next_curve_available', 'next_curve_pair_fraction', 'next_curve_bucket_age_minutes',
    'next_curve_last_gap_atr', 'next_curve_mean_gap_atr', 'next_curve_gap_change_atr',
    'next_curve_log_paired_volume_ratio']
VALUE_COLUMNS = COLUMNS[3:]
KEYS = ['session', 'contract', 'timestamp']


def plan_pairs(row, five, start):
    """Select with metadata only; no values inspected before causal filtering."""
    meta = dict(next_curve_source_latest=None, next_curve_source_available_at=None,
        next_curve_next_contract=None, next_curve_aligned_count=0,
        next_curve_expected_count=None, next_curve_reason='no_current_closed_prefix')
    if row['mode'] != 'midnight':
        return pd.DataFrame(), meta
    cut = pd.Timestamp(row['cutoff'])
    start = pd.Timestamp(start)
    grid = pd.date_range(start, cut-pd.Timedelta(minutes=5), freq='5min')
    expected = set(t for t in grid if t+pd.Timedelta(minutes=6) <= cut)
    meta['next_curve_expected_count'] = len(expected)
    g = five[(five.timestamp >= start) & (five.timestamp < cut)
        & (five.available_at+pd.Timedelta(seconds=60) <= cut) & (five.timestamp+pd.Timedelta(minutes=6) <= cut)]
    try:
        key = expiry_key(row.get('contract'), cut)+3
    except (TypeError, ValueError):
        meta['next_curve_reason'] = 'invalid_front_contract'
        return pd.DataFrame(), meta
    symbols = [s for s in g.contract.unique() if expiry_key(s, cut) == key]
    if len(symbols) > 1:
        meta['next_curve_reason'] = 'ambiguous_next_alias'
        return pd.DataFrame(), meta
    if not symbols:
        meta['next_curve_reason'] = 'next_absent'
        return pd.DataFrame(), meta
    meta['next_curve_next_contract'] = symbols[0]
    front = g[g.contract == row['contract']]
    nxt = g[g.contract == symbols[0]]
    if front.timestamp.duplicated().any() or nxt.timestamp.duplicated().any():
        meta['next_curve_reason'] = 'duplicate_5m_timestamp'
        return pd.DataFrame(), meta
    p = front.merge(nxt, on='timestamp', suffixes=('_front', '_next'), validate='one_to_one')
    p = p[p.timestamp.isin(expected)].copy()
    if not len(p):
        meta['next_curve_reason'] = 'no_paired_5m'
        return p, meta
    if not all(((p['last_event_'+side] >= p.timestamp)
        & (p['last_event_'+side] < p.timestamp+pd.Timedelta(minutes=5))).all() for side in ['front', 'next']):
        meta['next_curve_reason'] = 'invalid_last_event'
        return pd.DataFrame(), meta
    p['anchor_bucket'] = p.last_event_next.dt.floor('5s')
    assert (p.anchor_bucket+pd.Timedelta(seconds=65) <= cut).all()
    p = p.sort_values('timestamp').reset_index(drop=True)
    meta['next_curve_reason'] = 'native_anchor_absent'
    return p, meta


def curve_features(row, five, native, start):
    """Return seven features plus audit metadata; invalid observed pairs never dropped."""
    f = dict.fromkeys(COLUMNS)
    f[COLUMNS[0]] = 0.
    pairs, meta = plan_pairs(row, five, start)
    if row['mode'] != 'midnight':
        return f, meta
    expected = meta['next_curve_expected_count']
    if meta['next_curve_reason'] not in ['native_anchor_absent', 'no_paired_5m', 'next_absent']:
        return f, meta
    f[COLUMNS[1]] = 0. if expected else None
    if not len(pairs):
        return f, meta
    cut = pd.Timestamp(row['cutoff'])
    n = native[(native.session == row['session']) & (native.contract == row['contract'])
        & native.timestamp.isin(pairs.anchor_bucket)
        & (native.timestamp+pd.Timedelta(seconds=65) <= cut)]
    if n.timestamp.duplicated().any():
        meta['next_curve_reason'] = 'duplicate_native_anchor'
        return f, meta
    aligned = pairs.merge(n[['timestamp', 'close']].rename(columns={'timestamp': 'anchor_bucket', 'close': 'anchor_close'}),
        on='anchor_bucket', validate='one_to_one').sort_values('timestamp')
    count = len(aligned)
    meta['next_curve_aligned_count'] = count
    f[COLUMNS[1]] = float(count/expected) if expected else None
    if not count:
        return f, meta
    latest = aligned.anchor_bucket.max()
    source_at = max(aligned.available_at_front.max()+pd.Timedelta(seconds=60), aligned.available_at_next.max()+pd.Timedelta(seconds=60),
        (aligned.timestamp+pd.Timedelta(minutes=6)).max(), latest+pd.Timedelta(seconds=65))
    assert source_at <= cut
    meta['next_curve_source_latest'] = source_at.isoformat()
    meta['next_curve_source_available_at'] = source_at.isoformat()
    f[COLUMNS[2]] = float((cut-(latest+pd.Timedelta(seconds=5))).total_seconds()/60)
    atr = row.get('atr')
    prices = aligned[['close_next', 'anchor_close']].to_numpy(dtype=float)
    volumes = aligned[['volume_front', 'volume_next']].to_numpy(dtype=float)
    if atr is None or not math.isfinite(atr) or atr <= 0:
        meta['next_curve_reason'] = 'invalid_atr'
        return f, meta
    if not np.isfinite(prices).all() or not (prices > 0).all():
        meta['next_curve_reason'] = 'invalid_price'
        return f, meta
    if not np.isfinite(volumes).all() or (volumes < 0).any():
        meta['next_curve_reason'] = 'invalid_volume'
        return f, meta
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        gap = (prices[:, 0]-prices[:, 1])/atr
        values = [float(gap[-1]), float(np.mean(gap)), float(gap[-1]-gap[0]) if count >= 2 else None]
        totals = volumes.sum(axis=0)
        ratio = float(np.log(totals[1])-np.log(totals[0])) if (totals > 0).all() else None
    if not np.isfinite(gap).all() or not all(v is None or math.isfinite(v) for v in values+[ratio]) or not np.isfinite(totals).all():
        meta['next_curve_reason'] = 'numeric_invalid'
        return f, meta
    f.update(dict(zip(VALUE_COLUMNS, values+[ratio])))
    f[COLUMNS[0]] = 1.
    meta['next_curve_reason'] = 'available' if ratio is not None else 'available_zero_volume_ratio_unknown'
    return f, meta


def augment_rows(rows, five, native, starts):
    output = deepcopy(rows)
    # Session grouping uses bar-start NY date; no outcome fields are consumed.
    d = five.copy()
    wall = d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    d['_session'] = (wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: g for s, g in d.groupby('_session')}
    for row in output:
        assert row['session'] < '2025-01-01'
        assert not set(COLUMNS).intersection(row['features'])
        f, meta = curve_features(row, groups.get(row['session'], d.iloc[:0]), native, starts[row['session']])
        row['features'].update(f)
        row.update(meta)
    return output
