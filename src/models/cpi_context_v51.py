"""Matched CPI controls around the unchanged original022 Scott rectangle."""
import math

import pandas as pd

from src.data.cpi_headline_v51 import NY, admissible_at
from src.features.cpi_context_v51 import COLUMNS
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def check_cpi(row):
    cut = pd.Timestamp(row['cutoff'])
    if row['session'] >= '2025-01-01' or (
            cut.tzinfo is not None and cut.tz_convert(NY).year >= 2025):
        raise ValueError('Final reserve is closed')
    if row.get('cpi_global_audit_passed') is not True:
        raise ValueError('Global CPI source proof required')
    if cut.tzinfo is None or cut.tz_convert(NY).time().isoformat() != '00:00:00':
        raise ValueError('Midnight NY required')
    f = row['features']
    flag, age, rate = (f.get(k) for k in COLUMNS)
    if flag not in (0., 1.):
        raise ValueError('Binary CPI availability required')
    if flag == 0:
        if age is not None or rate is not None or row.get('cpi_available_at') is not None:
            raise ValueError('Unavailable CPI must remain missing')
        return
    if age is None or not math.isfinite(age) or age < 1 or age != int(age):
        raise ValueError('Initial-release NY calendar age required')
    if rate is None or not math.isfinite(rate):
        raise ValueError('Finite signed CPI annual percentage required')
    initial = pd.Timestamp(row['cpi_initial_release_date']).date()
    event = pd.Timestamp(row['cpi_version_event_date']).date()
    available = pd.Timestamp(row['cpi_available_at'])
    reference = row.get('cpi_reference_month')
    if any(pd.isna(v) for v in (initial, event, available)):
        raise ValueError('Finite CPI provenance dates required')
    if not isinstance(reference, str) or len(reference) != 7:
        raise ValueError('Canonical CPI reference month required')
    try:
        ref = pd.Timestamp(reference + '-01').date()
    except ValueError as exc:
        raise ValueError('Canonical CPI reference month required') from exc
    if ref.strftime('%Y-%m') != reference or ref >= initial.replace(day=1):
        raise ValueError('CPI reference month must precede initial release')
    if initial > event or available != admissible_at(event) or available > cut:
        raise ValueError('Future or inconsistent CPI version')
    if age != (cut.tz_convert(NY).date() - initial).days:
        raise ValueError('CPI age cannot reset at reissue')


class CPIContextRectangle(SmoothRectangle):
    def __init__(self, columns, kind):
        if kind not in ('baseline', 'blank', 'quality', 'values'):
            raise ValueError('Unknown CPI context')
        selected = [c for c in columns if c not in COLUMNS] if kind == 'baseline' else columns
        super().__init__(selected, 'scott')
        self.kind = kind

    def mask(self, row):
        features = dict(row['features'])
        if self.kind in ('baseline', 'blank'):
            for key in COLUMNS:
                features[key] = None
        elif self.kind == 'quality':
            # Retain the flag and EXACT missingness, but neither numeric age nor rate.
            for key in COLUMNS[1:]:
                if features.get(key) is not None:
                    features[key] = 0.
        return {**row, 'features': features}

    def forecast(self, history, current, width_model):
        JointDensityDistribution.check_history(history, current, 60)
        for row in [*history, current]:
            check_cpi(row)
        result = super().forecast([self.mask(r) for r in history], self.mask(current), width_model)
        return {**result, 'metadata': {**result['metadata'], 'cpi_context_mode': self.kind,
            'cpi_evidence_level': 'conditional_R1_dated_documentary',
            'cpi_historical_receipts_certified': False}}
