"""Pure CPI context augmentation. No fetching, parsing, cache or model entrypoint."""
from copy import deepcopy

import pandas as pd

from src.data.cpi_headline_v51 import NY, ReleaseEvent, admissible_at, resolve_headline

COLUMNS = ['cpi_available', 'cpi_initial_release_age_days', 'cpi_headline_yoy_pct']


def cpi_features(cutoff, events: list[ReleaseEvent], *, global_audit_passed=False):
    """Resolve lazy values only after an externally established global proof gate."""
    if global_audit_passed is not True:
        raise ValueError('Global ALL-midnight CPI source audit pending')
    cut = pd.Timestamp(cutoff)
    if cut.tzinfo is None or cut.tz_convert(NY).time().isoformat() != '00:00:00':
        raise ValueError('Timezone-aware midnight NY cutoff required')
    if cut.tz_convert(NY).year >= 2025:
        raise ValueError('Final reserve is closed')
    # A proven absence is distinct from an unknown/unproven latest version.
    # Only event metadata is inspected here; no future payload is called.
    if not any(admissible_at(e.event_date) <= cut for e in events):
        return dict(zip(COLUMNS, [0., None, None])), {
            'cpi_global_audit_passed': True, 'cpi_available_at': None,
            'cpi_initial_release_date': None, 'cpi_version_event_date': None,
            'cpi_reference_month': None}
    resolved = resolve_headline(events, cut.to_pydatetime(), global_audit_passed=True)
    return dict(zip(COLUMNS, [1., float(resolved['source_age_days']),
                             float(resolved['headline_yoy_pct'])])), {
        'cpi_global_audit_passed': True,
        'cpi_available_at': resolved['available_at'].isoformat(),
        'cpi_initial_release_date': resolved['initial_release_date'].isoformat(),
        'cpi_version_event_date': resolved['version_event_date'].isoformat(),
        'cpi_reference_month': resolved['reference_month']}


def augment_rows(rows, events, *, global_audit_passed=False):
    """Fixture-friendly augmentation; source proof must precede reading rows."""
    if global_audit_passed is not True:
        raise ValueError('Global ALL-midnight CPI source audit pending')
    result = deepcopy(rows)
    for row in result:
        if row['mode'] != 'midnight' or row['session'] >= '2025-01-01':
            raise ValueError('Pre-2025 midnight rows required')
        if set(COLUMNS).intersection(row['features']):
            raise ValueError('Existing CPI features cannot be overwritten')
        features, provenance = cpi_features(row['cutoff'], events, global_audit_passed=True)
        row['features'].update(features)
        row.update(provenance)
    return result
