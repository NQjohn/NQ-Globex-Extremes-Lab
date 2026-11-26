"""Immutable source archive builder: run only after the path protocol/code freeze."""
import json,sys
from pathlib import Path
from collections import Counter
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.build_prior_phase_v42 import ROOT,read,sha,immutable_json
from scripts.build_intersession_gap_v47 import preflight_source
from src.data.cme_calendar import build_calendar,calendar_rows_for_csv
from src.features.path_transition_v49 import make_archive_row

INPUT='data/processed/market_math_examples_v8.json'
PARENT='data/manifests/market_math_features_v8.json'
BARS='data/processed/databento_5m_all_contracts_2017_2024.parquet'
CALENDAR='configs/cme_nq_calendar_2017_2024_v2.csv'
OUTPUT='data/processed/path_transition_archive_v49.json'
MANIFEST='data/manifests/path_transition_archive_v49.json'
PROTOCOL='docs/MIDNIGHT_PATH_TRANSITION_V49_PROTOCOL.md'
CODE_FILES=['scripts/build_path_transition_v49.py','src/features/path_transition_v49.py',
    'scripts/audit_path_transition_feasibility_v49.py','scripts/build_intersession_gap_v47.py',
    'scripts/build_prior_phase_v42.py','src/data/cme_calendar.py','src/cli.py']


def main():
    parent=read(PARENT)
    assert sha(INPUT)==parent['output_sha256']=='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    assert sha(BARS)==parent['bar_cache_sha256']
    source=preflight_source(BARS)  # ALL timestamp-footer fences before decoding OHLC.
    columns=['timestamp','available_at','contract','open','high','low','close']
    bars=source.read(columns=columns).to_pandas()
    local=bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['_session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups={sid:g for sid,g in bars.groupby('_session',sort=False)}
    calendar=build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
        pd.read_csv(ROOT/CALENDAR).reset_index(drop=True),check_dtype=False)
    lookup={c['session']:c for c in calendar.to_dict('records') if c['is_open']}
    input_rows=[r for r in read(INPUT) if r['mode']=='midnight'];assert len(input_rows)==2065
    rows=[make_archive_row(row,lookup[row['session']],groups.get(row['session'],bars.iloc[:0])) for row in input_rows]
    archive=dict(version='path_transition_v49',input_sha256=sha(INPUT),bar_cache_sha256=sha(BARS),calendar_sha256=sha(CALENDAR),rows=rows)
    immutable_json(OUTPUT,archive)
    manifest=dict(version='path_transition_v49',input=INPUT,input_sha256=sha(INPUT),
        parent_feature_manifest=PARENT,parent_manifest_sha256=sha(PARENT),
        output=OUTPUT,output_sha256=sha(OUTPUT),bar_cache=BARS,bar_cache_sha256=sha(BARS),
        calendar=CALENDAR,calendar_sha256=sha(CALENDAR),source_rows=source.metadata.num_rows,
        decoded_columns=columns,rows=len(rows),initial_available=sum(r['known_initial']['available'] for r in rows),
        complete_closed_sources=sum(r['private_future']['complete'] for r in rows),
        initial_reason_counts=dict(Counter(r['known_initial']['reason'] or 'available' for r in rows)),
        future_reason_counts=dict(Counter(r['private_future']['reason'] or 'complete' for r in rows)),
        signature_counts=dict(Counter(b['signature'] for r in rows for b in r['calendar']['future_blocks'])),
        source_footer_fences_before_price_decoding=True,holdout_price_rows_read=0,
        code_files_sha256={name:sha(name) for name in CODE_FILES},protocol=PROTOCOL,protocol_sha256=sha(PROTOCOL),
        public_raw_prices=False,known_initial_independent_of_private_future=True,
        original_input_unchanged=True,calendar_certification_changed=False,
        receive_time_certified=False,final_test_opened=False,predictive_metrics_calculated=False,production_allowed=False)
    immutable_json(MANIFEST,manifest)
    print(json.dumps({k:manifest[k] for k in ['output','output_sha256','rows','initial_available','complete_closed_sources','initial_reason_counts','future_reason_counts']},indent=2))


if __name__=='__main__':main()
