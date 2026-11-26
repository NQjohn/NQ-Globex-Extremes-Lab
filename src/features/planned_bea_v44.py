"""Initial OMB GDP/Personal Income and Outlays plans; no realized releases."""
from copy import deepcopy
import pandas as pd

KINDS = ['GDP', 'PIO']
COLUMNS = ['planned_bea_known'] + [f'planned_bea_{k}_{s}' for k in KINDS
    for s in ['today', 'days_until', 'days_since']]


def planned_bea_features(session, cutoff, schedules):
    day = pd.Timestamp(session).normalize()
    cut = pd.Timestamp(cutoff)
    f = dict.fromkeys(COLUMNS)
    f['planned_bea_known'] = 0.
    cfg = schedules['years'].get(str(day.year))
    if cfg is None:
        return f, None
    known = pd.Timestamp(cfg['conservative_known_at'])
    if known > cut:  # Publication gate precedes even reading the date arrays.
        return f, None
    f['planned_bea_known'] = 1.
    for kind in KINDS:
        dates = [pd.Timestamp(v).normalize() for v in cfg[kind]]
        assert len(dates) == len(set(dates)) == 12
        assert dates == sorted(dates) and all(v.year == day.year for v in dates)
        future = [(v-day).days for v in dates if v >= day]
        past = [(day-v).days for v in dates if v <= day]
        f[f'planned_bea_{kind}_today'] = float(day in dates)
        f[f'planned_bea_{kind}_days_until'] = float(min(min(future), 31)) if future else None
        f[f'planned_bea_{kind}_days_since'] = float(min(min(past), 31)) if past else None
    return f, known


def augment_rows(rows, schedules):
    """Fixture-friendly pure augmentation; preserve all legacy fields verbatim."""
    result = deepcopy(rows)
    for row in result:
        assert row['session'] < '2025-01-01', 'Final reserve is closed'
        assert not set(COLUMNS).intersection(row['features'])
        f, stamp = planned_bea_features(row['session'], row['cutoff'], schedules)
        row['features'].update(f)
        row['planned_bea_source_known_at'] = stamp.isoformat() if stamp is not None else None
    return result
