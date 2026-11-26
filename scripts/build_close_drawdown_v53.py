"""Build immutable close-only prefix excursions only after a Phase-A freeze."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import subprocess
import sys

import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.cli import json_safe
from src.features.close_drawdown_v53 import COLUMNS, SOURCE_COLUMNS, RESERVE, augment_rows

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'data/processed/market_math_examples_v8.json'
PARENT = 'data/manifests/market_math_features_v8.json'
PARENT_GROUPS = 'configs/market_math_feature_groups_v8.json'
BARS = 'data/processed/databento_5m_all_contracts_2017_2024.parquet'
OUTPUT = 'data/processed/close_drawdown_examples_v53.json'
GROUPS = 'configs/close_drawdown_feature_groups_v53.json'
MANIFEST = 'data/manifests/close_drawdown_features_v53.json'
PROTOCOL = 'docs/MIDNIGHT_CLOSE_DRAWDOWN_V53_PROTOCOL.md'
CODE_FILES = ['src/features/close_drawdown_v53.py', 'scripts/build_close_drawdown_v53.py',
              'tests/test_close_drawdown_v53.py', 'src/cli.py']


def read(name):
    return json.loads((ROOT / name).read_bytes())


def sha(name):
    with (ROOT / name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def immutable_json(name, value):
    path = ROOT / name
    raw = (json.dumps(json_safe(value), indent=2, allow_nan=False) + '\n').encode('utf-8')
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError('Immutable rebuild differs: ' + name)
    else:
        with path.open('xb') as stream:
            stream.write(raw)


def verify_phase_a_freeze(commit):
    """No cache I/O before frozen code/protocol/metadata identity checks."""
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Explicit full Phase-A commit SHA required')
    transport = {}
    for name in [*CODE_FILES, PROTOCOL, PARENT_GROUPS]:
        frozen = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        working = (ROOT / name).read_bytes()
        if name == PARENT_GROUPS:
            equivalent = (frozen.replace(b'\r\n', b'\n') == working.replace(b'\r\n', b'\n')
                          and json.loads(frozen) == json.loads(working))
            transport[name] = dict(git_blob_sha256=hashlib.sha256(frozen).hexdigest(),
                                   working_file_sha256=hashlib.sha256(working).hexdigest(),
                                   raw_bytes_exact=frozen == working,
                                   CRLF_to_LF_bytes_equal=equivalent,
                                   parsed_contents_exact=json.loads(frozen) == json.loads(working))
        else:
            equivalent = frozen == working
        if not equivalent:
            raise ValueError('Phase-A frozen artifact differs: ' + name)
    return transport


def preflight_source(filename):
    """Check ALL row-group time footers before decoding any CLOSE value."""
    source = pq.ParquetFile(ROOT / filename)
    schema = source.schema_arrow
    if not set(SOURCE_COLUMNS).issubset(schema.names):
        raise ValueError('Declared close source columns required')
    for name in ['timestamp', 'available_at']:
        if getattr(schema.field(name).type, 'tz', None) is None:
            raise ValueError('Timezone-aware source footer required')
        index = schema.names.index(name)
        for group in range(source.num_row_groups):
            stats = source.metadata.row_group(group).column(index).statistics
            if stats is None or not stats.has_min_max or stats.null_count != 0:
                raise ValueError('Complete timestamp footer statistics required')
            if pd.Timestamp(stats.max) >= RESERVE:
                raise ValueError('Final reserve is closed before close decoding')
    return source


def reconstruct(rows, bars):
    """Injected synthetic reconstruction, no file I/O/model/calendar changes."""
    output, counts = augment_rows(rows, bars)
    if len(output) != len(rows):
        raise ValueError('Legacy row count changed')
    for original, new in zip(rows, output):
        for key, value in original.items():
            if key == 'features':
                if any(new[key][k] != v for k, v in value.items()):
                    raise ValueError('Legacy feature changed')
            elif new[key] != value:
                raise ValueError('Legacy field changed')
    return output, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase-a-freeze', required=True)
    args = parser.parse_args()
    transport = verify_phase_a_freeze(args.phase_a_freeze)
    parent = read(PARENT)
    if sha(INPUT) != parent['output_sha256'] or sha(BARS) != parent['bar_cache_sha256']:
        raise ValueError('Original parent/source hash mismatch')
    source = preflight_source(BARS)
    rows = read(INPUT)
    if len(rows) != 4130 or any(sum(r['mode'] == m for r in rows) != 2065 for m in ['globex_open', 'midnight']):
        raise ValueError('All4130original rows required')
    bars = source.read(columns=SOURCE_COLUMNS).to_pandas()
    output, counts = reconstruct(rows, bars)
    if counts['globex_open']['available'] != 0:
        raise ValueError('Globex-open context must remain missing')
    groups = read(PARENT_GROUPS)
    if 'close_drawdown' in groups:
        raise ValueError('Existing close drawdown feature group')
    groups['close_drawdown'] = COLUMNS
    immutable_json(OUTPUT, output)
    immutable_json(GROUPS, groups)
    manifest = dict(version='close_drawdown_v53', source_phase_a_freeze=args.phase_a_freeze,
                    input=INPUT, input_sha256=sha(INPUT), parent_feature_manifest=PARENT,
                    parent_manifest_sha256=sha(PARENT), parent_feature_groups=PARENT_GROUPS,
                    parent_feature_groups_sha256=sha(PARENT_GROUPS), metadata_freeze_transport=transport,
                    output=OUTPUT, output_sha256=sha(OUTPUT), feature_groups=GROUPS,
                    feature_groups_sha256=sha(GROUPS), new_columns=COLUMNS, rows=len(output),
                    counts_by_mode=counts, bar_cache=BARS, bar_cache_sha256=sha(BARS),
                    source_rows=source.metadata.num_rows, decoded_columns=SOURCE_COLUMNS,
                    high_low_open_volume_columns_decoded=0, target_fields_used=0,
                    code_files_sha256={name: sha(name) for name in CODE_FILES},
                    protocol=PROTOCOL, protocol_sha256=sha(PROTOCOL),
                    dependency_versions={name: importlib.metadata.version(name) for name in ['numpy', 'pandas', 'pyarrow']},
                    prefix_rule='exact72current_contract_closed5m_closes_18to00_no_open_prepended',
                    excursion_rule='max_running_peak_minus_close_and_close_minus_running_trough_divided_by_original_ATR',
                    source_latest_identity='maximum_nominal_available_at_not_last_bar_start',
                    source_footer_fences_before_close_decoding=True, legacy_rows_and_values_preserved=True,
                    feature_source_latest_preserved=True, own_source_metadata_fences=True,
                    current_target_quality_used_as_context_gate=False, calendar_policy_changed=False,
                    ATR_recomputed=False, cross_roll_return_calculated=False, holdout_price_rows_read=0,
                    is_trade_drawdown=False, intrabar_extremum_order_claimed=False,
                    historical_receipts_certified=False, final_test_opened=False,
                    predictive_metrics_calculated=False, production_allowed=False,
                    limitations=['New explicit summary of existing raw path, not independent new market information.',
                                 'Maximum of DD and DU equals the observed close-only range.',
                                 'Five-minute closes omit intrabar moves; no tick/trade drawdown interpretation.',
                                 'Original closed ATR proxy, calendar/contract/source and nominal bar-end receipt limits remain.',
                                 'Missing current prefix or ATR never selects an older/repaired path or removes a forecast.'])
    immutable_json(MANIFEST, manifest)
    print(json.dumps({key: manifest[key] for key in ['output', 'output_sha256', 'rows', 'counts_by_mode',
                     'predictive_metrics_calculated']}, indent=2))


if __name__ == '__main__':
    main()
