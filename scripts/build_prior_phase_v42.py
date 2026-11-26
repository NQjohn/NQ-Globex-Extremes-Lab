"""Add last-closed-session RV phase shares; run only after protocol freeze."""
import hashlib,json,sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data.cme_calendar import build_calendar,calendar_rows_for_csv
from src.features.prior_phase_v42 import COLUMNS,make_phase_profile,augment_rows
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
INPUT='data/processed/market_math_examples_v8.json'
PARENT='data/manifests/market_math_features_v8.json'
BARS='data/processed/databento_5m_all_contracts_2017_2024.parquet'
CALENDAR='configs/cme_nq_calendar_2017_2024_v2.csv'
OUTPUT='data/processed/prior_phase_examples_v42.json'
GROUPS='configs/prior_phase_feature_groups_v42.json'
MANIFEST='data/manifests/prior_phase_features_v42.json'
CODE_FILES=['scripts/build_prior_phase_v42.py','src/features/prior_phase_v42.py',
    'src/features/market_math.py','src/data/cme_calendar.py','src/cli.py']


def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8'))


def sha(name):
    with (ROOT/name).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def immutable_json(name,value):
    raw=(json.dumps(json_safe(value),indent=2,allow_nan=False)+'\n').encode('utf-8');p=ROOT/name
    if p.exists():assert p.read_bytes()==raw,('Immutable rebuild differs',name)
    else:p.write_bytes(raw)


def reconstruct(rows,bars,calendar):
    """Pure augmentation with injected sources, no output writes or row-count rule."""
    records=calendar.to_dict('records') if isinstance(calendar,pd.DataFrame) else list(calendar)
    assert all(c['session']<'2025-01-01' for c in records)
    assert all(r['session']<'2025-01-01' for r in rows)
    d=bars.copy()
    if len(d):
        assert d.timestamp.dt.tz is not None and d.available_at.dt.tz is not None
        assert d.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z'),'Final reserve is closed'
        local=d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
        d['session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    else:d['session']=pd.Series(dtype=str)
    grouped={sid:g for sid,g in d.groupby('session',sort=False)}
    daily={r['session']:r for r in rows if r['mode']=='globex_open'}
    assert len(daily)==sum(r['mode']=='globex_open' for r in rows),'Duplicate daily source snapshot'
    empty=d.iloc[:0];profiles={}
    for c in records:
        if not c['is_open']:continue
        sid=c['session']
        profiles[sid]=make_phase_profile(grouped.get(sid,empty),c,daily.get(sid))
    output,counts=augment_rows(rows,records,profiles)
    return output,dict(availability_by_mode=counts,source_profiles=len(profiles),
        source_profiles_available=sum(p['available'] for p in profiles.values()),
        source_profile_reasons={reason:sum(p['reason']==reason for p in profiles.values())
            for reason in sorted({p['reason'] for p in profiles.values() if p['reason'] is not None})},
        legacy_rows_and_values_preserved=True,latest_closed_selection_without_backfill=True,
        holdout_price_rows_read=0)


def main():
    # Parent commits builder/protocol freeze before invoking this entry point.
    parent=read(PARENT)
    assert sha(INPUT)==parent['output_sha256']=='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    assert sha(BARS)==parent['bar_cache_sha256']
    rows=read(INPUT);assert len(rows)==4130
    calendar=build_calendar()
    actual=calendar_rows_for_csv(calendar)
    expected=pd.read_csv(ROOT/CALENDAR)
    pd.testing.assert_frame_equal(actual.reset_index(drop=True),expected.reset_index(drop=True),check_dtype=False)
    bars=pd.read_parquet(ROOT/BARS)
    output,audit=reconstruct(rows,bars,calendar)
    assert len(output)==4130 and all(sum(r['mode']==mode for r in output)==2065 for mode in ['globex_open','midnight'])
    groups=read('configs/market_math_feature_groups_v8.json');groups['prior_phase']=COLUMNS
    immutable_json(OUTPUT,output);immutable_json(GROUPS,groups)
    manifest=dict(input=INPUT,input_sha256=sha(INPUT),output=OUTPUT,output_sha256=sha(OUTPUT),
        parent_feature_manifest=PARENT,parent_manifest_sha256=sha(PARENT),bar_cache=BARS,bar_cache_sha256=sha(BARS),
        feature_groups=GROUPS,feature_groups_sha256=sha(GROUPS),new_columns=COLUMNS,rows=len(output),**audit,
        parent_feature_groups='configs/market_math_feature_groups_v8.json',
        parent_feature_groups_sha256=sha('configs/market_math_feature_groups_v8.json'),
        code_files_sha256={name:sha(name) for name in CODE_FILES},
        calendar_source_sha256={CALENDAR:sha(CALENDAR),'src/data/cme_calendar.py':sha('src/data/cme_calendar.py')},
        protocol='docs/PRIOR_PHASE_V42_PROTOCOL.md',protocol_sha256=sha('docs/PRIOR_PHASE_V42_PROTOCOL.md'),
        prior_admission='latest_closed_open_calendar_session_then_original_globex_training_valid_same_contract_exact_grid',
        rv_definition='existing_v8_log_increments_squared_sum_adjacent5m_same_contract_else_current_close_over_open',
        phase_assignment='bar_start_America_New_York_18_00_00_0930_0930_1600_1600_end',
        explicit_shares=['00_0930','0930_1600','1600_end'],implicit_share='18_00',
        feature_source_latest_preserved=True,own_source_metadata_fences=True,
        calendar_certification_changed=False,receipt_times_certified=False,final_test_opened=False,
        predictive_metrics_calculated=False,production_allowed=False,
        limitations=['Original full-session training admission is retained, including ATR/input/capture-quality restrictions',
            'No older admissible daily profile is substituted when the latest closed session is invalid or a different contract',
            'Calendar phase labels are clock bins, not certified market-venue sessions',
            'Holiday/pause rules and partial product-calendar certification are inherited unchanged',
            'Prior close is nominal availability, not a certified delivery receipt',
            'No current incomplete session, new ATR or raw rollover return enters these shares'])
    immutable_json(MANIFEST,manifest)
    print(json.dumps({k:manifest[k] for k in ['output','output_sha256','rows','availability_by_mode',
        'source_profiles_available','legacy_rows_and_values_preserved','holdout_price_rows_read','predictive_metrics_calculated']},indent=2))


if __name__=='__main__':main()
