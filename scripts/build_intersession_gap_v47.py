"""Immutable gap cache builder. Invoke only after the separate source-code freeze."""
import json,sys
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.build_prior_phase_v42 import ROOT,read,sha,immutable_json
from src.data.cme_calendar import build_calendar,calendar_rows_for_csv
from src.features.intersession_gap_v47 import COLUMNS,augment_rows

INPUT='data/processed/market_math_examples_v8.json'
PARENT='data/manifests/market_math_features_v8.json'
BARS='data/processed/databento_5m_all_contracts_2017_2024.parquet'
CALENDAR='configs/cme_nq_calendar_2017_2024_v2.csv'
OUTPUT='data/processed/intersession_gap_examples_v47r1.json'
GROUPS='configs/intersession_gap_feature_groups_v47r1.json'
MANIFEST='data/manifests/intersession_gap_features_v47r1.json'
PROTOCOL='docs/MIDNIGHT_INTERSESSION_GAP_V47_PROTOCOL.md'
CODE_FILES=['scripts/build_intersession_gap_v47.py','src/features/intersession_gap_v47.py',
    'scripts/build_prior_phase_v42.py','src/data/cme_calendar.py','src/cli.py']


def preflight_source(filename):
    """Reject a source with any final-reserve timestamp before price decoding."""
    source=pq.ParquetFile(ROOT/filename);index=source.schema_arrow.names.index('timestamp')
    for i in range(source.num_row_groups):
        statistics=source.metadata.row_group(i).column(index).statistics
        assert statistics is not None and statistics.has_min_max
        assert pd.Timestamp(statistics.max)<pd.Timestamp('2025-01-01T00:00Z')
    return source


def main():
    parent=read(PARENT)
    assert sha(INPUT)==parent['output_sha256']=='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    assert sha(BARS)==parent['bar_cache_sha256']
    source=preflight_source(BARS)
    rows=read(INPUT);assert len(rows)==4130
    calendar=build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
        pd.read_csv(ROOT/CALENDAR).reset_index(drop=True),check_dtype=False)
    output,counts=augment_rows(rows,calendar,source.read().to_pandas())
    assert len(output)==4130
    assert counts['globex_open']['available']==0
    groups=read('configs/market_math_feature_groups_v8.json');groups['intersession_gap']=COLUMNS
    immutable_json(OUTPUT,output);immutable_json(GROUPS,groups)
    manifest=dict(input=INPUT,input_sha256=sha(INPUT),output=OUTPUT,output_sha256=sha(OUTPUT),
        parent_feature_manifest=PARENT,parent_manifest_sha256=sha(PARENT),
        bar_cache=BARS,bar_cache_sha256=sha(BARS),source_rows=source.metadata.num_rows,
        calendar=CALENDAR,calendar_sha256=sha(CALENDAR),feature_groups=GROUPS,feature_groups_sha256=sha(GROUPS),
        parent_feature_groups='configs/market_math_feature_groups_v8.json',
        parent_feature_groups_sha256=sha('configs/market_math_feature_groups_v8.json'),
        code_files_sha256={name:sha(name) for name in CODE_FILES},protocol=PROTOCOL,protocol_sha256=sha(PROTOCOL),
        new_columns=COLUMNS,rows=len(output),counts_by_mode=counts,
        legacy_rows_and_values_preserved=True,latest_closed_selection_without_backfill=True,
        source_footer_fences_before_price_decoding=True,holdout_price_rows_read=0,
        feature_source_latest_preserved=True,own_source_metadata_fences=True,
        source_quality='prior_original_globex_training_valid_same_contract_exact_full_grid_boundary_bars',
        source_revision=1,exact_grid_comparison='UTC_nanosecond_integer_instants_no_rounding',
        is_official_settlement=False,receive_time_certified=False,
        final_test_opened=False,predictive_metrics_calculated=False,production_allowed=False)
    immutable_json(MANIFEST,manifest)
    print(json.dumps(dict(output=OUTPUT,sha256=sha(OUTPUT),counts=counts,predictive_metrics_calculated=False),indent=2))


if __name__=='__main__':main()
