"""Current 18–00 ordered five-minute CLOSE excursions; never tick/trade drawdown."""
import copy

import numpy as np
import pandas as pd

COLUMNS = ['close_drawdown_available', 'close_drawdown_atr', 'close_drawup_atr']
SOURCE_COLUMNS = ['timestamp', 'available_at', 'contract', 'close']
RESERVE = pd.Timestamp('2025-01-01T00:00Z')


def missing_features():
    return dict(zip(COLUMNS, [0., None, None]))


def close_drawdown_features(bars, current):
    """Metadata admission before close access; no target/current-quality reads."""
    cut = pd.Timestamp(current['cutoff'])
    if pd.isna(cut) or cut.tzinfo is None:
        raise ValueError('Timezone-aware publication required')
    if current['session'] >= '2025-01-01' or cut >= RESERVE:
        raise ValueError('Final reserve is closed')
    f = missing_features()
    meta = dict(close_drawdown_source_latest=None, close_drawdown_available_at=None,
                close_drawdown_contract=None, close_drawdown_bar_count=None,
                close_drawdown_grid_start=None, close_drawdown_grid_end=None,
                close_drawdown_grid_complete=False, close_drawdown_reason='not_midnight')
    if current['mode'] == 'globex_open':
        return f, meta
    if current['mode'] != 'midnight':
        raise ValueError('Original publication mode required')
    local = cut.tz_convert('America/New_York')
    if local.time().isoformat() != '00:00:00' or str(local.date()) != current['session']:
        raise ValueError('Midnight NY session/cutoff mismatch')
    start = cut - pd.Timedelta(hours=6)
    if start.tz_convert('America/New_York').time().isoformat() != '18:00:00':
        raise ValueError('Expected full 18–00 prefix')
    contract = current.get('contract')
    meta.update(close_drawdown_contract=contract, close_drawdown_grid_start=start,
                close_drawdown_grid_end=cut - pd.Timedelta(minutes=5))
    if contract is None:
        meta['close_drawdown_reason'] = 'current_contract_missing'
        return f, meta
    atr = current.get('atr')
    if (isinstance(atr, (bool, np.bool_)) or not isinstance(atr, (int, float, np.integer, np.floating))
            or not np.isfinite(atr) or atr <= 0):
        meta['close_drawdown_reason'] = 'invalid_original_ATR'
        return f, meta
    if not set(SOURCE_COLUMNS).issubset(bars.columns):
        raise ValueError('Declared close source columns required')
    if bars.timestamp.dt.tz is None or bars.available_at.dt.tz is None:
        raise ValueError('Timezone-aware bar metadata required')
    # Do not inspect the numerical close of another contract, outside prefix,
    # late observation, or the incomplete midnight-start bar.
    visible = ((bars.contract == contract) & (bars.timestamp >= start)
               & (bars.timestamp < cut) & (bars.available_at <= cut))
    d = bars.loc[visible, SOURCE_COLUMNS].sort_values('timestamp', kind='stable')
    meta['close_drawdown_bar_count'] = len(d)
    meta['close_drawdown_source_latest'] = d.available_at.max() if len(d) else None
    if d.timestamp.duplicated().any():
        meta['close_drawdown_reason'] = 'duplicate_source_bars'
        return f, meta
    grid = pd.date_range(start, periods=72, freq='5min')
    actual = pd.DatetimeIndex(d.timestamp).tz_convert('UTC').as_unit('ns').asi8
    target = grid.tz_convert('UTC').as_unit('ns').asi8
    if len(d) != 72 or not np.array_equal(actual, target):
        meta['close_drawdown_reason'] = 'incomplete_or_non_grid_prefix'
        return f, meta
    if not (d.available_at == d.timestamp + pd.Timedelta(minutes=5)).all():
        meta['close_drawdown_reason'] = 'availability_not_barend'
        return f, meta
    meta['close_drawdown_grid_complete'] = True
    meta['close_drawdown_available_at'] = cut
    closes = d.close.to_numpy(dtype=float)
    if not np.isfinite(closes).all() or (closes <= 0).any():
        meta['close_drawdown_reason'] = 'invalid_close_prices'
        return f, meta
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        down = float(np.max(np.maximum.accumulate(closes) - closes) / atr)
        up = float(np.max(closes - np.minimum.accumulate(closes)) / atr)
    if not np.isfinite([down, up]).all() or min(down, up) < 0:
        meta['close_drawdown_reason'] = 'nonfinite_normalized_excursion'
        return f, meta
    assert meta['close_drawdown_source_latest'] == cut
    f.update(zip(COLUMNS, [1., down, up]))
    meta['close_drawdown_reason'] = None
    return f, meta


def augment_rows(rows, bars):
    """Append exactly three inputs and provenance, preserving every legacy row."""
    if not set(SOURCE_COLUMNS).issubset(bars.columns):
        raise ValueError('Declared close source columns required')
    if bars.timestamp.dt.tz is None or bars.available_at.dt.tz is None:
        raise ValueError('Timezone-aware source metadata required')
    if bars.timestamp.isna().any() or bars.available_at.isna().any():
        raise ValueError('Missing source time metadata')
    if len(bars) and (bars.timestamp.max() >= RESERVE or bars.available_at.max() >= RESERVE):
        raise ValueError('Final reserve is closed')
    # Metadata-only session grouping avoids repeatedly scanning the full cache.
    d = bars.loc[:, SOURCE_COLUMNS].copy()
    local = d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    d['_session'] = (local + pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    grouped = {sid: group.drop(columns='_session') for sid, group in d.groupby('_session', sort=False)}
    empty = d.drop(columns='_session').iloc[:0]
    output, counts = [], {}
    for row in rows:
        if row['session'] >= '2025-01-01':
            raise ValueError('Final reserve is closed')
        if set(COLUMNS) & row['features'].keys():
            raise ValueError('Already augmented source')
        features, meta = close_drawdown_features(grouped.get(row['session'], empty), row)
        if set(row) & meta.keys():
            raise ValueError('Existing metadata cannot be overwritten')
        new = copy.deepcopy(row)
        new['features'].update(features)
        new.update(meta)
        output.append(new)
        count = counts.setdefault(row['mode'], dict(rows=0, available=0, missing=0, reasons={}))
        count['rows'] += 1
        count['available'] += int(features[COLUMNS[0]] == 1.)
        count['missing'] += int(features[COLUMNS[0]] == 0.)
        if meta['close_drawdown_reason']:
            reason = meta['close_drawdown_reason']
            count['reasons'][reason] = count['reasons'].get(reason, 0) + 1
    return output, counts
