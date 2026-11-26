"""Immutable prior-extrema phase builder; require Phase-A freeze before source I/O."""
import argparse
import csv
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import re
import subprocess
import sys

import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.cli import json_safe
from src.data.cme_calendar import build_calendar, calendar_rows_for_csv
from src.features.prior_extrema_clock_v52 import (
    COLUMNS, SOURCE_COLUMNS, RESERVE, make_extrema_profile, augment_rows,
)

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'data/processed/market_math_examples_v8.json'
PARENT = 'data/manifests/market_math_features_v8.json'
BARS = 'data/processed/databento_5m_all_contracts_2017_2024.parquet'
CALENDAR = 'configs/cme_nq_calendar_2017_2024_v2.csv'
PARENT_GROUPS = 'configs/market_math_feature_groups_v8.json'
OUTPUT = 'data/processed/prior_extrema_clock_examples_v52.json'
GROUPS = 'configs/prior_extrema_clock_feature_groups_v52.json'
MANIFEST = 'data/manifests/prior_extrema_clock_features_v52.json'
PROTOCOL = 'docs/MIDNIGHT_PRIOR_EXTREMA_CLOCK_V52_PROTOCOL.md'
CODE_FILES = ['src/features/prior_extrema_clock_v52.py', 'scripts/build_prior_extrema_clock_v52.py',
              'tests/test_prior_extrema_clock_v52.py', 'src/data/cme_calendar.py', 'src/cli.py']


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def sha(name):
    with (ROOT / name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def immutable_json(name, value):
    raw = (json.dumps(json_safe(value), indent=2, allow_nan=False) + '\n').encode('utf-8')
    path = ROOT / name
    if path.exists():
        assert path.read_bytes() == raw, ('Immutable rebuild differs', name)
    else:
        with path.open('xb') as stream:
            stream.write(raw)


def verify_phase_a_freeze(commit):
    """No source cache is opened unless code, protocol and calendar match commit."""
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Explicit full Phase-A commit SHA required')
    metadata_transport = {}
    for name in [*CODE_FILES, PROTOCOL, CALENDAR, PARENT_GROUPS]:
        frozen = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        working = (ROOT / name).read_bytes()
        if name in (CALENDAR, PARENT_GROUPS):
            # These two declared metadata files can be LF in Git and CRLF on Windows.
            # No whitespace, quote, timestamp, flag, number or bare-CR repair.
            same_bytes = frozen.replace(b'\r\n', b'\n') == working.replace(b'\r\n', b'\n')
            if name == CALENDAR:
                parsed_frozen = list(csv.reader(io.StringIO(frozen.decode('utf-8'), newline=''), strict=True))
                parsed_working = list(csv.reader(io.StringIO(working.decode('utf-8'), newline=''), strict=True))
            else:
                parsed_frozen, parsed_working = json.loads(frozen), json.loads(working)
            matches = same_bytes and parsed_frozen == parsed_working
            metadata_transport[name] = dict(git_blob_sha256=hashlib.sha256(frozen).hexdigest(),
                                            working_file_sha256=hashlib.sha256(working).hexdigest(),
                                            raw_bytes_exact=frozen == working,
                                            CRLF_to_LF_bytes_equal=same_bytes,
                                            parsed_contents_exact=parsed_frozen == parsed_working)
        else:
            matches = working == frozen
        if not matches:
            raise ValueError('Phase-A frozen artifact differs: ' + name)
    return metadata_transport


def preflight_source(filename):
    """Metadata-only footer checks before decoding ANY numerical bar column."""
    source = pq.ParquetFile(ROOT / filename)
    schema = source.schema_arrow
    if not set(SOURCE_COLUMNS).issubset(schema.names):
        raise ValueError('Missing declared source columns')
    for name in ['timestamp', 'available_at']:
        field = schema.field(name)
        if getattr(field.type, 'tz', None) is None:
            raise ValueError('Timezone-aware source footer required')
        index = schema.names.index(name)
        for group in range(source.num_row_groups):
            statistics = source.metadata.row_group(group).column(index).statistics
            if statistics is None or not statistics.has_min_max or statistics.null_count != 0:
                raise ValueError('Complete timestamp footer statistics required')
            if pd.Timestamp(statistics.max) >= RESERVE:
                raise ValueError('Final reserve is closed before price decoding')
    return source


def reconstruct(rows, bars, calendar):
    """Injected synthetic/source reconstruction; never reads files or fits models."""
    records = calendar.to_dict('records') if isinstance(calendar, pd.DataFrame) else list(calendar)
    assert all(c['session'] < '2025-01-01' for c in records)
    assert len({c['session'] for c in records}) == len(records), 'Duplicate calendar sessions'
    assert all(row['session'] < '2025-01-01' for row in rows)
    if not set(SOURCE_COLUMNS).issubset(bars.columns):
        raise ValueError('Missing declared source columns')
    if bars.timestamp.dt.tz is None or bars.available_at.dt.tz is None:
        raise ValueError('Timezone-aware source metadata required')
    if bars.timestamp.isna().any() or bars.available_at.isna().any():
        raise ValueError('Missing bar time metadata')
    if len(bars) and (bars.timestamp.max() >= RESERVE or bars.available_at.max() >= RESERVE):
        raise ValueError('Final reserve is closed')
    # No volume, row count, target, ATR or other undeclared bar field is copied.
    d = bars.loc[:, SOURCE_COLUMNS].copy()
    local = d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    d['_session'] = (local + pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    grouped = {sid: group.drop(columns='_session') for sid, group in d.groupby('_session', sort=False)}
    daily = {row['session']: row for row in rows if row['mode'] == 'globex_open'}
    assert len(daily) == sum(row['mode'] == 'globex_open' for row in rows), 'Duplicate daily snapshot'
    empty = d.drop(columns='_session').iloc[:0]
    profiles = {c['session']: make_extrema_profile(grouped.get(c['session'], empty), c, daily.get(c['session']))
                for c in records if c['is_open']}
    output, counts = augment_rows(rows, records, profiles)
    reasons = sorted({p['reason'] for p in profiles.values() if p['reason'] is not None})
    audit = dict(availability_by_mode=counts, source_profiles=len(profiles),
                 source_profiles_available=sum(p['available'] for p in profiles.values()),
                 source_profile_reasons={reason: sum(p['reason'] == reason for p in profiles.values()) for reason in reasons},
                 legacy_rows_and_values_preserved=True, latest_calendar_selection_before_quality=True,
                 latest_closed_selection_without_backfill=True, holdout_price_rows_read=0)
    return output, audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase-a-freeze', required=True)
    args = parser.parse_args()
    metadata_transport = verify_phase_a_freeze(args.phase_a_freeze)
    parent = read(PARENT)
    assert sha(INPUT) == parent['output_sha256']
    assert sha(BARS) == parent['bar_cache_sha256']
    source = preflight_source(BARS)
    rows = read(INPUT)
    assert len(rows) == 4130
    calendar = build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
                                  pd.read_csv(ROOT / CALENDAR).reset_index(drop=True), check_dtype=False)
    bars = source.read(columns=SOURCE_COLUMNS).to_pandas()
    output, audit = reconstruct(rows, bars, calendar)
    assert len(output) == 4130
    assert all(sum(row['mode'] == mode for row in output) == 2065 for mode in ['globex_open', 'midnight'])
    groups = read(PARENT_GROUPS)
    assert 'prior_extrema_clock' not in groups
    groups['prior_extrema_clock'] = COLUMNS
    immutable_json(OUTPUT, output)
    immutable_json(GROUPS, groups)
    manifest = dict(version='prior_extrema_clock_v52', source_phase_a_freeze=args.phase_a_freeze,
                    input=INPUT, input_sha256=sha(INPUT), parent_feature_manifest=PARENT,
                    parent_manifest_sha256=sha(PARENT), output=OUTPUT, output_sha256=sha(OUTPUT),
                    bar_cache=BARS, bar_cache_sha256=sha(BARS), source_rows=source.metadata.num_rows,
                    decoded_columns=SOURCE_COLUMNS, volume_columns_decoded=0,
                    label_values_used_for_new_features=0, feature_groups=GROUPS,
                    feature_groups_sha256=sha(GROUPS), parent_feature_groups=PARENT_GROUPS,
                    parent_feature_groups_sha256=sha(PARENT_GROUPS), new_columns=COLUMNS,
                    rows=len(output), **audit, code_files_sha256={name: sha(name) for name in CODE_FILES},
                    calendar=CALENDAR, calendar_sha256=sha(CALENDAR), protocol=PROTOCOL,
                    calendar_freeze_comparison='CRLF_to_LF_only_for_exact_calendar_CSV_plus_exact_parsed_rows_and_cells',
                    parent_groups_freeze_comparison='CRLF_to_LF_only_for_exact_parent_groups_JSON_plus_exact_parsed_contents',
                    metadata_freeze_transport=metadata_transport,
                    protocol_sha256=sha(PROTOCOL),
                    dependency_versions={name: importlib.metadata.version(name) for name in
                                         ['numpy', 'pandas', 'pyarrow', 'pandas-market-calendars']},
                    prior_admission='actual_prior_open_calendar_session_before_quality_original_globex_training_valid_same_contract_full_grid',
                    phase_definition='first_exact_extrema_tie_zero_based_5m_bar_index_plus_half_divided_by_active_bar_count',
                    source_footer_fences_before_price_decoding=True, own_source_metadata_fences=True,
                    feature_source_latest_preserved=True, calendar_certification_changed=False,
                    receipt_times_certified=False, is_tick_extremum_time=False,
                    final_test_opened=False, predictive_metrics_calculated=False, production_allowed=False,
                    limitations=['Existing calendar/early-close certification and nominal bar-end receipt limitations remain.',
                                 'First extremal five-minute bar midpoint rank is a convention, not intrabar or tick time.',
                                 'Flat/tied extrema use earliest exact bar; no tie-grid or alternate convention after scores.',
                                 'Original closed prior training_valid admission can exclude an otherwise computable clock.',
                                 'Missing/different-contract actual prior session is never replaced by an older good session.'])
    immutable_json(MANIFEST, manifest)
    print(json.dumps({key: manifest[key] for key in ['output', 'output_sha256', 'rows',
                     'availability_by_mode', 'source_profiles_available', 'predictive_metrics_calculated']}, indent=2))


if __name__ == '__main__':
    main()
