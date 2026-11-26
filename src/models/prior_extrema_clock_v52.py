"""Matched previous-session extrema clock on the unchanged 022 Scott model."""
import math

import pandas as pd

from src.features.prior_extrema_clock_v52 import COLUMNS
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def check_clock(row):
    cut = pd.Timestamp(row['cutoff'])
    if pd.isna(cut) or cut.tzinfo is None:
        raise ValueError('Timezone-aware prior clock publication required')
    if row['session'] >= '2025-01-01' or cut >= pd.Timestamp('2025-01-01T00:00Z'):
        raise ValueError('Final reserve is closed')
    for key in ['source_end', 'source_latest', 'available_at']:
        value = row.get('prior_extrema_clock_' + key)
        if value is not None and (pd.isna(value) or pd.Timestamp(value) > cut):
            raise ValueError('Future or invalid prior extrema clock source')
    flag, high, low = (row['features'].get(c) for c in COLUMNS)
    if flag not in (0., 1.):
        raise ValueError('Binary prior clock availability required')
    if flag == 0:
        if high is not None or low is not None:
            raise ValueError('Unavailable prior clock must remain missing')
        return
    if any(v is None or not math.isfinite(v) or not 0 < v < 1 for v in [high, low]):
        raise ValueError('Finite interior prior extrema phases required')
    prefix = 'prior_extrema_clock_'
    if row.get(prefix + 'source_contract') != row.get('contract'):
        raise ValueError('Prior extrema clock contract mismatch')
    end = row.get(prefix + 'source_end')
    available = row.get(prefix + 'available_at')
    latest = row.get(prefix + 'source_latest')
    if end is None or available is None or latest is None:
        raise ValueError('Complete prior clock provenance required')
    if not pd.Timestamp(latest) <= pd.Timestamp(end) == pd.Timestamp(available) <= cut:
        raise ValueError('Inconsistent prior clock provenance')
    expected, observed = (row.get(prefix + k) for k in ['expected_bars', 'observed_bars'])
    if expected is None or expected <= 0 or expected != observed:
        raise ValueError('Complete prior clock grid required')


class PriorExtremaClockRectangle(SmoothRectangle):
    def __init__(self, columns, kind):
        if kind not in ('baseline', 'blank', 'quality', 'values'):
            raise ValueError('Unknown prior extrema clock context')
        selected = [c for c in columns if c not in COLUMNS] if kind == 'baseline' else columns
        super().__init__(selected, 'scott')
        self.kind = kind

    def mask(self, row):
        features = dict(row['features'])
        if self.kind in ('baseline', 'blank'):
            for key in COLUMNS:
                features[key] = None
        elif self.kind == 'quality':
            for key in COLUMNS[1:]:
                if features.get(key) is not None:
                    features[key] = 0.
        return {**row, 'features': features}

    def forecast(self, history, current, width_model):
        JointDensityDistribution.check_history(history, current, 60)
        for row in [*history, current]:
            check_clock(row)
        result = super().forecast([self.mask(r) for r in history], self.mask(current), width_model)
        return {**result, 'metadata': {**result['metadata'],
            'prior_extrema_clock_mode': self.kind,
            'prior_extrema_clock_tick_times_certified': False,
            'prior_extrema_clock_receipts_certified': False}}
