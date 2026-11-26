"""First five-minute extrema-bar phases of the actual prior closed NQ session.

No tick-time claim, ATR normalization, current outcomes or older-good backfill.
"""
import copy

import numpy as np
import pandas as pd

from src.data.cme_calendar import expected_grid

COLUMNS = ['prior_extrema_clock_available', 'prior_extrema_clock_high_phase',
           'prior_extrema_clock_low_phase']
SOURCE_COLUMNS = ['timestamp', 'available_at', 'contract', 'open', 'high', 'low', 'close']
RESERVE = pd.Timestamp('2025-01-01T00:00Z')


def missing_features():
    return dict(zip(COLUMNS, [0., None, None]))


def aware(value):
    value = pd.Timestamp(value)
    if value.tzinfo is None or pd.isna(value):
        raise ValueError('Timezone-aware source metadata required')
    return value


def make_extrema_profile(bars, calendar_row, prior_globex_snapshot):
    """Closed-source profile, independent of current session and target values.

    Only original prior training_valid is consulted as a closed quality flag.
    Exact grid and nominal end availability precede every numerical OHLC read.
    """
    c = calendar_row
    sid = c['session']
    start, end = aware(c['start']), aware(c['end'])
    if sid >= '2025-01-01' or end >= RESERVE:
        raise ValueError('Final reserve is closed')
    if not c['is_open'] or end <= start:
        raise ValueError('Expected an open source calendar session')
    grid = expected_grid(c)
    snapshot = prior_globex_snapshot
    contract = None if snapshot is None else snapshot.get('contract')
    result = dict(session=sid, contract=contract, end=end, available_at=end,
                  source_latest=None, expected_bars=len(grid), observed_bars=None,
                  outside_bars=None, ignored_pause_bars=None,
                  calendar_verified=bool(c['verified']), available=False,
                  reason=None, features=missing_features(), high_bar_start=None,
                  low_bar_start=None, high_bar_index=None, low_bar_index=None,
                  high_tie_bars=None, low_tie_bars=None)

    def missing(reason):
        result['reason'] = reason
        return result

    if snapshot is None:
        return missing('prior_snapshot_missing')
    if snapshot['session'] != sid or snapshot['mode'] != 'globex_open' or aware(snapshot['end']) != end:
        raise ValueError('Prior daily snapshot/calendar mismatch')
    if contract is None:
        return missing('prior_contract_missing')
    if not snapshot.get('training_valid'):
        return missing('prior_training_invalid')
    if not len(grid):
        return missing('prior_grid_empty')
    if not set(SOURCE_COLUMNS).issubset(bars.columns):
        raise ValueError('Missing declared source columns')
    if bars.timestamp.dt.tz is None or bars.available_at.dt.tz is None:
        raise ValueError('Timezone-aware bar metadata required')
    # Temporal/contract metadata filters run before prices or duplicate quality.
    visible = ((bars.contract == contract) & (bars.timestamp >= start)
               & (bars.timestamp < end) & (bars.available_at <= end))
    d = bars.loc[visible, SOURCE_COLUMNS]
    pause = pd.Series(False, index=d.index)
    segments = sorted(c['segments'], key=lambda pair: pair[0])
    for (_, left), (right, _) in zip(segments, segments[1:]):
        pause |= (d.timestamp >= left) & (d.timestamp < right)
    in_grid = d[d.timestamp.isin(grid)].sort_values('timestamp', kind='stable')
    unexpected = ~d.timestamp.isin(grid) & ~pause
    result.update(observed_bars=len(in_grid), outside_bars=int(unexpected.sum()),
                  ignored_pause_bars=int(pause.sum()),
                  source_latest=in_grid.available_at.max() if len(in_grid) else None)
    if in_grid.timestamp.duplicated().any():
        return missing('prior_duplicate_source_bars')
    if unexpected.any():
        return missing('prior_unexpected_source_bars')
    # Compare exact UTC nanosecond instants, preserving Arrow us/ns and timezone
    # representations without rounding an off-grid observation into place.
    actual = pd.DatetimeIndex(in_grid.timestamp).tz_convert('UTC').as_unit('ns').asi8
    target = pd.DatetimeIndex(grid).tz_convert('UTC').as_unit('ns').asi8
    if len(in_grid) != len(grid) or not np.array_equal(actual, target):
        return missing('prior_grid_incomplete')
    if not (in_grid.available_at == in_grid.timestamp + pd.Timedelta(minutes=5)).all():
        return missing('prior_bar_availability_invalid')
    if in_grid.iloc[-1].timestamp != end - pd.Timedelta(minutes=5):
        return missing('prior_end_bar_missing')
    values = in_grid[['open', 'high', 'low', 'close']].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        return missing('prior_prices_invalid')
    opening, high, low, closing = values.T
    if ((high < np.maximum(opening, closing)).any()
            or (low > np.minimum(opening, closing)).any() or (high < low).any()):
        return missing('prior_OHLC_incoherent')
    hi, lo = int(np.argmax(high)), int(np.argmin(low))
    n = len(in_grid)
    phases = [(hi + .5) / n, (lo + .5) / n]
    assert all(0 < phase < 1 for phase in phases)
    assert result['source_latest'] <= end
    result.update(available=True, reason=None,
                  features=dict(zip(COLUMNS, [1., *phases])),
                  high_bar_start=in_grid.iloc[hi].timestamp,
                  low_bar_start=in_grid.iloc[lo].timestamp,
                  high_bar_index=hi, low_bar_index=lo,
                  high_tie_bars=int(np.count_nonzero(high == high[hi])),
                  low_tie_bars=int(np.count_nonzero(low == low[lo])))
    return result


def features_at(current, calendar_records, profiles):
    """Choose actual prior open calendar session BEFORE any profile quality."""
    cut = aware(current['cutoff'])
    sid = current['session']
    if sid >= '2025-01-01' or cut >= RESERVE:
        raise ValueError('Final reserve is closed')
    f = missing_features()
    meta = dict(prior_extrema_clock_source_session=None, prior_extrema_clock_source_contract=None,
                prior_extrema_clock_source_end=None, prior_extrema_clock_source_latest=None,
                prior_extrema_clock_available_at=None, prior_extrema_clock_expected_bars=None,
                prior_extrema_clock_observed_bars=None, prior_extrema_clock_outside_bars=None,
                prior_extrema_clock_ignored_pause_bars=None, prior_extrema_clock_calendar_verified=None,
                prior_extrema_clock_reason='current_calendar_missing')
    now = next((c for c in calendar_records if c['session'] == sid and c['is_open']), None)
    if now is None:
        return f, meta
    start, finish = aware(now['start']), aware(now['end'])
    if not start <= cut < finish:
        meta['prior_extrema_clock_reason'] = 'publication_outside_open_session'
        return f, meta
    closed = [c for c in calendar_records if c['is_open'] and aware(c['end']) <= start]
    prior = max(closed, key=lambda c: aware(c['end'])) if closed else None
    if prior is None:
        meta['prior_extrema_clock_reason'] = 'no_prior_session'
        return f, meta
    end = aware(prior['end'])
    assert end <= start <= cut
    meta.update(prior_extrema_clock_source_session=prior['session'],
                prior_extrema_clock_source_end=end, prior_extrema_clock_available_at=end,
                prior_extrema_clock_expected_bars=len(expected_grid(prior)),
                prior_extrema_clock_calendar_verified=bool(prior['verified']))
    # Unclosed/current/future profiles cannot be read, even for missingness.
    profile = profiles.get(prior['session'])
    if profile is None:
        meta['prior_extrema_clock_reason'] = 'prior_profile_missing'
        return f, meta
    if profile['session'] != prior['session'] or aware(profile['end']) != end:
        raise ValueError('Prior profile/calendar mismatch')
    if aware(profile['available_at']) != end:
        raise ValueError('Prior profile availability mismatch')
    latest = profile.get('source_latest')
    if latest is not None and aware(latest) > end:
        raise ValueError('Future prior source availability')
    for key in ['contract', 'source_latest', 'expected_bars', 'observed_bars', 'outside_bars', 'ignored_pause_bars']:
        name = 'source_contract' if key == 'contract' else key
        meta['prior_extrema_clock_' + name] = profile[key]
    meta['prior_extrema_clock_reason'] = profile['reason']
    if current.get('contract') is None:
        meta['prior_extrema_clock_reason'] = 'current_contract_missing'
        return f, meta
    if profile['contract'] != current['contract']:
        meta['prior_extrema_clock_reason'] = 'prior_contract_mismatch'
        return f, meta
    if not profile['available']:
        return f, meta
    assert profile['reason'] is None and profile['features'][COLUMNS[0]] == 1.
    return dict(profile['features']), meta


def augment_rows(rows, calendar_records, profiles):
    output, counts = [], {}
    for row in rows:
        assert row['session'] < '2025-01-01'
        assert not set(row['features']) & set(COLUMNS), 'Already augmented source'
        f, meta = features_at(row, calendar_records, profiles)
        assert not set(row) & set(meta), 'Metadata collision'
        new = copy.deepcopy(row)
        new['features'].update(f)
        new.update(meta)
        output.append(new)
        count = counts.setdefault(row['mode'], dict(rows=0, available=0, missing=0, reasons={}))
        count['rows'] += 1
        count['available'] += int(f[COLUMNS[0]] == 1.)
        count['missing'] += int(f[COLUMNS[0]] == 0.)
        if meta['prior_extrema_clock_reason']:
            reason = meta['prior_extrema_clock_reason']
            count['reasons'][reason] = count['reasons'].get(reason, 0) + 1
    return output, counts
