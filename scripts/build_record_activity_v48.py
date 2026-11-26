"""Build record-count context only after source freeze; no price decode or fit."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.build_prior_phase_v42 import ROOT,read,sha,immutable_json
from scripts.build_intersession_gap_v47 import preflight_source
from src.features.record_activity_v48 import COLUMNS,augment_rows

INPUT='data/processed/market_math_examples_v8.json'
PARENT='data/manifests/market_math_features_v8.json'
BARS='data/processed/databento_5m_all_contracts_2017_2024.parquet'
OUTPUT='data/processed/record_activity_examples_v48.json'
GROUPS='configs/record_activity_feature_groups_v48.json'
MANIFEST='data/manifests/record_activity_features_v48.json'
PROTOCOL='docs/MIDNIGHT_RECORD_ACTIVITY_V48_PROTOCOL.md'
FEASIBILITY='data/manifests/printed_seconds_feasibility_20261126.json'
DECODED_COLUMNS=['timestamp','available_at','contract','printed_seconds']
CODE_FILES=['scripts/build_record_activity_v48.py','src/features/record_activity_v48.py',
    'scripts/build_intersession_gap_v47.py','scripts/build_prior_phase_v42.py','src/cli.py',
    'scripts/rebuild_databento_preholdout.py']


def main():
    parent=read(PARENT)
    assert sha(INPUT)==parent['output_sha256']=='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    assert sha(BARS)==parent['bar_cache_sha256']==read(FEASIBILITY)['source_sha256']
    source=preflight_source(BARS)  # Metadata proves pre2025 before even counts are decoded.
    bars=source.read(columns=DECODED_COLUMNS).to_pandas()
    rows=read(INPUT);assert len(rows)==4130
    output,counts=augment_rows(rows,bars)
    assert len(output)==4130 and counts['globex_open']['available']==0
    groups=read('configs/market_math_feature_groups_v8.json');groups['record_activity']=COLUMNS
    immutable_json(OUTPUT,output);immutable_json(GROUPS,groups)
    manifest=dict(input=INPUT,input_sha256=sha(INPUT),output=OUTPUT,output_sha256=sha(OUTPUT),
        parent_feature_manifest=PARENT,parent_manifest_sha256=sha(PARENT),bar_cache=BARS,bar_cache_sha256=sha(BARS),
        source_rows=source.metadata.num_rows,decoded_columns=DECODED_COLUMNS,price_columns_decoded=0,
        volume_columns_decoded=0,target_fields_used_for_features=0,
        feature_groups=GROUPS,feature_groups_sha256=sha(GROUPS),new_columns=COLUMNS,rows=len(output),counts_by_mode=counts,
        parent_feature_groups='configs/market_math_feature_groups_v8.json',
        parent_feature_groups_sha256=sha('configs/market_math_feature_groups_v8.json'),
        code_files_sha256={name:sha(name) for name in CODE_FILES},protocol=PROTOCOL,protocol_sha256=sha(PROTOCOL),
        feasibility=FEASIBILITY,feasibility_sha256=sha(FEASIBILITY),
        source_footer_fences_before_decoding=True,holdout_price_rows_read=0,
        feature_source_latest_preserved=True,legacy_rows_and_values_preserved=True,own_source_metadata_fences=True,
        count_interpretation='retained_OHLCV1s_records_not_trades_or_unique_second_certification',
        grid_policy='exact72_current_contract_closed5m_bars_cutoff_minus6hours_to_cutoff',
        missing_policy='no_fill_full72_required_for_values_observed_unique_coverage_retained',
        available_at_policy='original_nominal_barend_not_certified_receipt_no_new60second_lag',
        receive_time_certified=False,unique_seconds_certified=False,is_transaction_count=False,
        final_test_opened=False,predictive_metrics_calculated=False,production_allowed=False)
    immutable_json(MANIFEST,manifest)
    print(json.dumps(dict(output=OUTPUT,sha256=sha(OUTPUT),counts=counts,predictive_metrics_calculated=False),indent=2))


if __name__=='__main__':main()
