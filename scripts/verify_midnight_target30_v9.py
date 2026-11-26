"""Independent lineage, publication-fence and forecast audit for v9 lots015–018.

Reads only the immutable pre-2025 feature cache and completed forecast journals.
An absent predictive_rectangle_mass is normal for a direct ranking model: its
ranking score must never be interpreted as a calibrated event probability.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

from src.evaluation.metrics import evaluate
from src.prediction.zones import width
from experiments.run_extensions_v7 import state_report


ROOT = Path(__file__).resolve().parents[1]
FINAL = pd.Timestamp('2025-01-01T00:00Z')
CONFIGS = {
    'EXP-20261125-015': 'configs/midnight_density_v9.json',
    'EXP-20261125-016': 'configs/midnight_quantile_v9.json',
    'EXP-20261125-017': 'configs/midnight_ensemble_v9.json',
    'EXP-20261125-018': 'configs/midnight_coverage_v9.json',
    # The geometry gate configuration is discovered by its immutable ID once
    # the parent has frozen it; do not assume a future filename or model count.
    'EXP-20261125-019': None,
    'EXP-20261125-020': None,
    'EXP-20261125-021': 'configs/midnight_honest_v11.json',
    'EXP-20261125-022': 'configs/midnight_smooth_v12.json',
    'EXP-20261125-023': 'configs/midnight_hourly_v13.json',
    'EXP-20261125-024': 'configs/midnight_transform_kernel_v14.json',
    'EXP-20261125-025': 'configs/midnight_distribution_forest_v15.json',
    'EXP-20261125-026': 'configs/midnight_advance_calendar_v16.json',
    'EXP-20261125-027': 'configs/midnight_native_texture_v18.json',
    'EXP-20261125-028': 'configs/midnight_native_ablation_v19.json',
    'EXP-20261125-029': 'configs/midnight_powell_geometry_v20.json',
    'EXP-20261125-030': 'configs/midnight_density_pool_v21.json',
    'EXP-20261125-031': 'configs/midnight_forecast_residual_v23.json',
    'EXP-20261125-032': 'configs/midnight_variance_clock_v24.json',
    'EXP-20261125-033': 'configs/midnight_cross_asset_v25.json',
    'EXP-20261125-034': 'configs/midnight_refined_rectangle_v26.json',
    'EXP-20261125-035': 'configs/midnight_range_balance_v27.json',
    'EXP-20261125-036': 'configs/midnight_regime_reweight_v28.json',
    'EXP-20261125-037': 'configs/midnight_conditional_mixture_v29.json',
    'EXP-20261125-038': 'configs/midnight_robust_split_v30.json',
    'EXP-20261125-039': 'configs/midnight_history_policy_v31.json',
    'EXP-20261125-040': 'configs/midnight_sequence_analogue_v32.json',
    'EXP-20261125-041': 'configs/midnight_reference_context_v33.json',
    'EXP-20261125-042': 'configs/midnight_future_transport_v34.json',
    'EXP-20261125-043': 'configs/midnight_coverage_policy_v35.json',
    'EXP-20261125-044': 'configs/midnight_temporal_coverage_v36.json',
    'EXP-20261125-045': 'configs/midnight_temporal_budget_v37.json',
    'EXP-20261126-046': 'configs/midnight_physical_context_v38.json',
    'EXP-20261126-047': 'configs/midnight_conditional_geometry_v39.json',
    'EXP-20261126-048': 'configs/midnight_state_calibration_v40.json',
    'EXP-20261126-049': 'configs/midnight_kernel_mixture_v41.json',
    'EXP-20261126-050': 'configs/midnight_prior_phase_v42.json',
    'EXP-20261126-051': 'configs/midnight_local_transport_v43.json',
    'EXP-20261126-052': 'configs/midnight_planned_bea_v44.json',
    'EXP-20261126-053': 'configs/midnight_next_curve_v45.json',
    'EXP-20261126-054': 'configs/midnight_residual_curve_v46.json',
    'EXP-20261126-055': 'configs/midnight_intersession_gap_v47.json',
    'EXP-20261126-056': 'configs/midnight_record_activity_v48.json',
    'EXP-20261126-057': 'configs/midnight_path_transition_v49.json',
    'EXP-20261126-058': 'configs/midnight_cpi_context_v51_frozen.json',
    'EXP-20261126-059': 'configs/midnight_prior_extrema_clock_v52.json',
    'EXP-20261126-060': 'configs/midnight_close_drawdown_v53.json',
    'EXP-20261126-061': 'configs/midnight_fed_policy_context_v54.json',
    'EXP-20261126-062': 'configs/midnight_correlated_renderer_v55.json',
}
TIME_FIELDS = (
    'fed_policy_available_at','fed_policy_active_target_available_at',
    'close_drawdown_source_latest','close_drawdown_available_at',
    'close_drawdown_grid_start','close_drawdown_grid_end',
    'cpi_available_at',
    'prior_extrema_clock_source_end','prior_extrema_clock_source_latest','prior_extrema_clock_available_at',
    'path_fit_cutoff','path_training_latest_end','path_initial_source_latest',
    'record_activity_source_latest','record_activity_available_at',
    'intersession_gap_prior_end','intersession_gap_current_start',
    'intersession_gap_source_latest','intersession_gap_available_at',
    'next_curve_source_latest','next_curve_source_available_at',
    'planned_bea_source_known_at',
    'prior_phase_source_end','prior_phase_source_latest','prior_phase_available_at',
    'state_calibration_fit_cutoff','state_calibration_latest_end',
    'temporal_fit_cutoff','temporal_fit_latest_end',
    'feature_source_latest', 'external_source_available_at', 'math_gjr_fit_end',
    'training_latest_end', 'model_fit_cutoff', 'selector_latest_end',
    'source_forecast_cutoff', 'gate_fit_cutoff', 'copula_calibration_latest_end',
    'native_texture_assumed_available_at',
    'powell_geometry_available_at',
    'cross_asset_assumed_available_at',
)
SNAPSHOT_FIELDS = (
    'close_drawdown_source_latest','close_drawdown_available_at','close_drawdown_contract',
    'close_drawdown_bar_count','close_drawdown_grid_start','close_drawdown_grid_end',
    'close_drawdown_grid_complete','close_drawdown_reason',
    'cpi_global_audit_passed','cpi_available_at','cpi_initial_release_date',
    'cpi_version_event_date','cpi_reference_month',
    'prior_extrema_clock_source_session','prior_extrema_clock_source_contract',
    'prior_extrema_clock_source_end','prior_extrema_clock_source_latest','prior_extrema_clock_available_at',
    'prior_extrema_clock_expected_bars','prior_extrema_clock_observed_bars','prior_extrema_clock_outside_bars',
    'prior_extrema_clock_ignored_pause_bars','prior_extrema_clock_calendar_verified','prior_extrema_clock_reason',
    'record_activity_source_latest','record_activity_available_at',
    'record_activity_observed_slots','record_activity_expected_slots','record_activity_reason',
    'intersession_gap_prior_session','intersession_gap_prior_contract',
    'intersession_gap_prior_end','intersession_gap_current_start',
    'intersession_gap_source_latest','intersession_gap_available_at',
    'intersession_gap_calendar_verified','intersession_gap_reason',
    'next_curve_source_latest','next_curve_source_available_at','next_curve_next_contract',
    'next_curve_aligned_count','next_curve_expected_count','next_curve_reason',
    'planned_bea_source_known_at',
    'prior_phase_source_session','prior_phase_source_contract','prior_phase_source_end',
    'prior_phase_source_latest','prior_phase_available_at','prior_phase_reason',
    'prior_phase_expected_bars','prior_phase_observed_bars','prior_phase_outside_bars',
    'prior_phase_ignored_pause_bars','prior_phase_calendar_verified',
    'session', 'mode', 'cutoff', 'end', 'contract', 'anchor', 'atr', 'valid',
    'training_valid', 'input_reason', 'volatility_missing_age', 'volatility_policy',
    'observed', 'hod', 'lod', 'future_hod', 'future_lod', 'feature_source_latest',
    'external_source_available_at', 'external_source_observation_date',
    'math_gjr_fit_end', 'math_gjr_fit_success',
    'native_texture_assumed_available_at',
    'powell_geometry_available_at',
    'cross_asset_assumed_available_at',
)
DATE_FIELDS = set(TIME_FIELDS) | {'cutoff', 'end'}


def path(relative):
    p = (ROOT / relative).resolve()
    if not p.is_relative_to(ROOT):
        raise AssertionError('Artifact path leaves the research workspace')
    return p


def normalized(relative):
    return str(Path(relative)).replace('\\', '/')


def read(relative):
    return json.loads(path(relative).read_text(encoding='utf-8'))


def sha(relative):
    with path(relative).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def timestamp(value):
    p = pd.Timestamp(value)
    assert p.tzinfo is not None, 'Naive artifact timestamp'
    return p


def same_field(a, b, key, context):
    av, bv = a.get(key), b.get(key)
    if key in DATE_FIELDS and av is not None and bv is not None:
        assert timestamp(av) == timestamp(bv), (context, key)
    else:
        assert av == bv, (context, key)


def probability4(value, context):
    if value is None:
        return
    p = np.asarray(value, dtype=float)
    assert p.shape == (4,), (context, 'probability shape')
    assert np.isfinite(p).all() and (p >= -1e-12).all(), (context, 'probability range')
    assert abs(p.sum() - 1.) < 1e-9, (context, 'probability mass')


def check_fences(row, cut, context):
    additional = [key for key in row if key.endswith(('_fit_cutoff', '_fit_end',
        '_latest_end', '_available_at', '_as_of'))]
    for key in set(TIME_FIELDS) | set(additional):
        if row.get(key) is not None:
            assert timestamp(row[key]) <= cut, (context, key, 'future information')
    if row.get('model_fit_cutoff') is not None and row.get('training_latest_end') is not None:
        assert timestamp(row['training_latest_end']) <= timestamp(row['model_fit_cutoff']), (context, 'fit chronology')
    if row.get('copula_calibration_latest_end') is not None:
        assert row.get('model_fit_cutoff') is not None
        assert timestamp(row['copula_calibration_latest_end']) <= timestamp(row['model_fit_cutoff']), (context, 'copula chronology')
    if row.get('gate_fit_cutoff') is not None and row.get('selector_latest_end') is not None:
        assert timestamp(row['selector_latest_end']) <= timestamp(row['gate_fit_cutoff']), (context, 'gate chronology')
    if row.get('path_fit_cutoff') is not None and row.get('path_training_latest_end') is not None:
        assert timestamp(row['path_training_latest_end']) <= timestamp(row['path_fit_cutoff']), (context, 'path fit chronology')


def verify_features(manifest):
    fm = read(manifest['feature_manifest'])
    if normalized(manifest['feature_manifest'])=='data/manifests/fed_policy_context_features_v54.json':
        return verify_fed_features(manifest,fm)
    if normalized(manifest['feature_manifest'])=='data/manifests/close_drawdown_features_v53.json':
        from scripts.audit_close_drawdown_v53 import verify_feature_lineage
        adapted,adapted_fm=manifest,fm
        if 'feature_input' in manifest and normalized(manifest['feature_input'])!=manifest['feature_input']:
            adapted={**manifest,'feature_input':normalized(manifest['feature_input'])}
        if 'output' in fm and normalized(fm['output'])!=fm['output']:
            adapted_fm={**fm,'output':normalized(fm['output'])}
        assert normalized(adapted['feature_input'])==normalized(adapted_fm['output'])
        return verify_feature_lineage(adapted,adapted_fm)
    if normalized(manifest['feature_manifest'])=='data/manifests/cpi_context_features_v51.json':
        from scripts.audit_cpi_feature_lineage_v51 import verify_feature_lineage
        adapted = manifest
        if 'feature_input' in manifest and normalized(manifest['feature_input']) != manifest['feature_input']:
            adapted = {**manifest,'feature_input':normalized(manifest['feature_input'])}
        return verify_feature_lineage(adapted,fm)
    if normalized(manifest['feature_manifest'])=='data/manifests/prior_extrema_clock_features_v52.json':
        from scripts.audit_prior_extrema_clock_v52 import source_audit
        assert normalized(fm['output'])==normalized(manifest['feature_input'])
        assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
        assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
        audit=source_audit(fm['source_phase_a_freeze'])
        assert audit['feature_input_sha256']==manifest['feature_input_sha256']
        assert audit['feature_manifest_sha256']==sha(manifest['feature_manifest'])
        assert audit['rows_reconstructed']==4130 and audit['production_clock_helper_calls']==0
        assert audit['scores_read'] is False and audit['holdout_price_rows_read']==0
        eligible=[r for r in read(fm['output']) if r['mode']=='midnight' and '2019-01-01'<=r['session']<='2024-12-31']
        assert len(eligible)==len({r['session'] for r in eligible})==1551
        return fm,eligible
    if normalized(manifest['feature_manifest'])=='data/manifests/record_activity_features_v48.json':
        from scripts.audit_record_activity_v48 import verify_feature_lineage
        return verify_feature_lineage(manifest,fm)
    if normalized(manifest['feature_manifest']) in ('data/manifests/intersession_gap_features_v47.json','data/manifests/intersession_gap_features_v47r1.json'):
        from scripts.audit_intersession_gap_v47 import verify_feature_lineage
        return verify_feature_lineage(manifest,fm)
    if normalized(manifest['feature_manifest'])=='data/manifests/next_curve_features_v45.json':
        from scripts.audit_next_curve_v45 import verify_feature_lineage
        return verify_feature_lineage(manifest,fm)
    if normalized(manifest['feature_manifest'])=='data/manifests/planned_bea_features_v44.json':
        from scripts.audit_planned_bea_v44 import verify_feature_lineage
        return verify_feature_lineage(manifest,fm)
    if normalized(manifest['feature_manifest'])=='data/manifests/prior_phase_features_v42.json':
        from scripts.audit_prior_phase_v42 import verify_feature_lineage
        return verify_feature_lineage(manifest,fm)
    if normalized(manifest['feature_manifest']) == 'data/manifests/hourly_prefix_features_v13.json':
        return verify_hourly_features(manifest, fm)
    if normalized(manifest['feature_manifest']) == 'data/manifests/advance_calendar_features_v16.json':
        return verify_advance_features(manifest,fm)
    if normalized(manifest['feature_manifest']) == 'data/manifests/native_texture_features_v18.json':
        return verify_native_features(manifest,fm)
    if normalized(manifest['feature_manifest']) == 'data/manifests/powell_geometry_features_v20.json':
        return verify_powell_features(manifest,fm)
    if normalized(manifest['feature_manifest']) == 'data/manifests/cross_asset_features_v25.json':
        return verify_cross_features(manifest,fm)
    assert normalized(manifest['feature_manifest']) == 'data/manifests/market_math_features_v8.json'
    assert normalized(fm['output']) == normalized(manifest['feature_input'])
    assert sha(fm['input']) == fm['input_sha256']
    assert sha(fm['output']) == fm['output_sha256'] == manifest['feature_input_sha256']
    assert normalized(fm['bar_cache']) == 'data/processed/databento_5m_all_contracts_2017_2024.parquet'
    assert sha(fm['bar_cache']) == fm['bar_cache_sha256']
    assert sha('configs/macro_schedules_v8.json') == fm['macro_config_sha256']
    assert fm['holdout_price_rows_read'] == manifest['holdout_price_rows_read'] == 0
    old, new = read(fm['input']), read(fm['output'])
    assert len(old) == len(new) == fm['rows'] == 4130
    for a, b in zip(old, new):
        sid = b['session']
        assert a['session'] == sid < '2025-01-01'
        for key in a:
            if key not in ['features', 'feature_source_latest']:
                same_field(a, b, key, ('feature lineage', sid))
        for key, value in a['features'].items():
            assert b['features'][key] == value, ('legacy feature changed', sid, key)
        check_fences(b, timestamp(b['cutoff']), ('feature', sid))
        for kind in ['CPI', 'NFP', 'PPI']:
            if not b['features']['macro_bls_known']:
                assert b['features']['macro_' + kind] is None
        if not b['features']['macro_fomc_known']:
            assert b['features']['macro_FOMC'] is None
    eligible = [p for p in new if p['mode'] == 'midnight' and '2019-01-01' <= p['session'] <= '2024-12-31']
    assert len(eligible) == 1551
    assert len({p['session'] for p in eligible}) == 1551
    return fm, eligible


def verify_fed_features(manifest,fm):
    from scripts.audit_fed_policy_context_v54 import preflight as feature_preflight,audit_features
    cfg=read('configs/midnight_fed_policy_context_v54.json')
    binding=cfg['feature_audit_bindings']
    bound,qa=feature_preflight(ROOT,binding['path'],binding['sha256'])
    assert bound['freeze_commit']==cfg['source_phase_a_freeze']==fm['source_phase_a_freeze']
    assert normalized(manifest['feature_input'])==normalized(fm['output'])
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    parent_manifest=fm['frozen_inputs']['parent_manifest']['path']
    verify_features(dict(feature_manifest=parent_manifest,feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    parent=read(fm['input']);new=read(fm['output'])
    ledger=read(fm['frozen_inputs']['private_ledger']['path'])
    audit=audit_features(parent,new,ledger,global_audit_passed=qa['global_audit_passed'],
        conditional_r1_documentary_review_passed=qa['conditional_r1_documentary_review_passed'])
    assert audit['rows']==4130 and audit['midnight_rows']==2065 and audit['validation_rows']==1551
    assert audit['all_legacy_fields_and_cutoffs_preserved'] is True
    eligible=[r for r in new if r['mode']=='midnight' and '2019-01-01'<=r['session']<='2024-12-31']
    assert len(eligible)==len({r['session'] for r in eligible})==1551
    return fm,eligible


def verify_hourly_features(manifest, fm):
    from src.features.hourly_prefix_v13 import hourly_prefix, COLUMNS
    from src.cli import json_safe
    assert normalized(fm['parent_feature_manifest']) == 'data/manifests/market_math_features_v8.json'
    assert sha(fm['parent_feature_manifest']) == fm['parent_manifest_sha256']
    parent=read(fm['parent_feature_manifest'])
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],
        feature_input=fm['input'],feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    assert sha(fm['input']) == fm['input_sha256'] == parent['output_sha256']
    assert normalized(fm['output']) == normalized(manifest['feature_input'])
    assert sha(fm['output']) == fm['output_sha256'] == manifest['feature_input_sha256']
    assert fm['holdout_price_rows_read'] == manifest['holdout_price_rows_read'] == 0
    assert sha(fm['bar_cache']) == fm['bar_cache_sha256'] == parent['bar_cache_sha256']
    assert sha(fm['feature_groups']) == fm['feature_groups_sha256']
    assert read(fm['feature_groups'])['hourly_prefix'] == fm['new_columns'] == COLUMNS
    old,new=read(fm['input']),read(fm['output'])
    assert len(old)==len(new)==fm['rows']==4130
    bars=pd.read_parquet(path(fm['bar_cache']))
    assert bars.timestamp.max()<FINAL
    by_contract={c:g for c,g in bars.groupby('contract',sort=False)}
    complete=0
    for a,b in zip(old,new):
        assert a['session']==b['session']<'2025-01-01'
        for key in a:
            if key not in ('features','feature_source_latest'):same_field(a,b,key,('hourly lineage',b['session']))
        for key,value in a['features'].items():assert b['features'][key]==value
        assert set(b['features'])==set(a['features'])|set(COLUMNS)
        recomputed,stamp=hourly_prefix(by_contract.get(b['contract'],bars.iloc[:0]),b)
        expected=json_safe(recomputed)
        assert {k:b['features'][k] for k in COLUMNS}==expected, ('hourly recomputation',b['session'])
        complete+=int(all(v is not None for v in expected.values()))
        latest=[timestamp(a['feature_source_latest'])] if a.get('feature_source_latest') else []
        if stamp is not None:latest.append(stamp)
        if latest:assert timestamp(b['feature_source_latest'])==max(latest)
        else:assert b.get('feature_source_latest') is None
        check_fences(b,timestamp(b['cutoff']),('hourly feature',b['session']))
    assert complete==fm['midnight_complete_snapshots']
    eligible=[p for p in new if p['mode']=='midnight' and '2019-01-01'<=p['session']<='2024-12-31']
    assert len(eligible)==len({p['session'] for p in eligible})==1551
    return fm,eligible


def verify_advance_features(manifest,fm):
    from src.features.advance_calendar_v16 import advance_features,COLUMNS
    from src.cli import json_safe
    assert normalized(fm['parent_feature_manifest'])=='data/manifests/market_math_features_v8.json'
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    assert sha(fm['input'])==fm['input_sha256']
    assert normalized(manifest['feature_input'])==normalized(fm['output'])
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert sha(fm['calendar_config'])==fm['calendar_sha256']
    assert sha(fm['evidence_manifest'])==fm['evidence_sha256']
    assert sha(fm['feature_groups'])==fm['feature_groups_sha256']
    assert read(fm['feature_groups'])['advance_calendar']==fm['new_columns']==COLUMNS
    assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    cfg=read(fm['calendar_config']);old,new=read(fm['input']),read(fm['output'])
    assert len(old)==len(new)==fm['rows']==4130
    known=0
    for a,b in zip(old,new):
        assert a['session']==b['session']<'2025-01-01'
        for key in a:
            if key not in ('features','feature_source_latest'):same_field(a,b,key,('advance lineage',b['session']))
        for key,value in a['features'].items():assert b['features'][key]==value
        assert set(b['features'])==set(a['features'])|set(COLUMNS)
        expected,stamp=advance_features(b['session'],b['cutoff'],cfg)
        assert {k:b['features'][k] for k in COLUMNS}==json_safe(expected)
        latest=[timestamp(a['feature_source_latest'])] if a.get('feature_source_latest') else []
        if stamp is not None:latest.append(stamp);known+=1
        if latest:assert timestamp(b['feature_source_latest'])==max(latest)
        else:assert b.get('feature_source_latest') is None
        check_fences(b,timestamp(b['cutoff']),('advance feature',b['session']))
    assert known==fm['known_rows']
    eligible=[p for p in new if p['mode']=='midnight' and '2019-01-01'<=p['session']<='2024-12-31']
    assert len(eligible)==len({p['session'] for p in eligible})==1551
    return fm,eligible


def verify_native_features(manifest,fm):
    from scripts.build_native_texture_v18 import reconstruct
    from src.features.native_texture_v18 import COLUMNS,LAG_SECONDS
    from src.cli import json_safe
    assert normalized(fm['parent_feature_manifest'])=='data/manifests/market_math_features_v8.json'
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    assert sha(fm['input'])==fm['input_sha256']
    assert normalized(manifest['feature_input'])==normalized(fm['output'])
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert sha(fm['native_manifest'])==fm['native_manifest_sha256']
    nm=read(fm['native_manifest'])
    assert normalized(fm['native_source'])==normalized(nm['cache'])=='data/processed/databento_primary_5s_2017_2024.parquet'
    assert sha(fm['native_source'])==fm['native_sha256']==nm['cache_sha256']
    assert sha(fm['feature_groups'])==fm['feature_groups_sha256']
    assert read(fm['feature_groups'])['native_texture']==fm['new_columns']==COLUMNS
    assert fm['assumed_lag_seconds']==LAG_SECONDS==60 and fm['receive_time_certified'] is False
    assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==nm['holdout_price_rows_read']==0
    old,new=read(fm['input']),read(fm['output'])
    assert len(old)==len(new)==fm['rows']==4130
    for a,b in zip(old,new):
        for key in a:
            if key not in ('features','feature_source_latest'):same_field(a,b,key,('native lineage',b['session']))
        for key,value in a['features'].items():assert b['features'][key]==value
        assert set(b['features'])==set(a['features'])|set(COLUMNS)
        check_fences(b,timestamp(b['cutoff']),('native feature',b['session']))
    rebuilt,metadata=reconstruct(old)
    assert json_safe(rebuilt)==new,'Full native feature recomputation mismatch'
    assert metadata['native_rows_streamed']==fm['native_rows_streamed']==nm['native_5s_rows']
    assert metadata['native_sessions_seen']==fm['native_sessions_seen']
    assert sum(a['mode']=='midnight' and a['finite']==32 for a in metadata['availability'])==fm['complete_midnight_rows']
    eligible=[p for p in new if p['mode']=='midnight' and '2019-01-01'<=p['session']<='2024-12-31']
    assert len(eligible)==len({p['session'] for p in eligible})==1551
    return fm,eligible


def verify_powell_features(manifest,fm):
    from scripts.build_powell_geometry_v20 import reconstruct,BARS,PORT
    from src.features.powell_geometry_v20 import COLUMNS
    from src.cli import json_safe
    assert normalized(fm['parent_feature_manifest'])=='data/manifests/market_math_features_v8.json'
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    assert sha(fm['input'])==fm['input_sha256']
    assert normalized(manifest['feature_input'])==normalized(fm['output'])
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert normalized(fm['bar_cache'])==BARS and sha(BARS)==fm['bar_cache_sha256']
    assert normalized(fm['source_port'])==PORT and sha(PORT)==fm['source_port_sha256']
    assert fm['personal_pine_blob']=='1cd665dc79dde1de72b48ef0347339e095d3081a'
    assert fm['original_fidelity_certified'] is False
    assert sha(fm['feature_groups'])==fm['feature_groups_sha256']
    assert read(fm['feature_groups'])['powell_geometry']==fm['new_columns']==COLUMNS
    assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    old,new=read(fm['input']),read(fm['output'])
    assert len(old)==len(new)==fm['rows']==4130
    for a,b in zip(old,new):
        for key in a:
            if key not in ('features','feature_source_latest'):same_field(a,b,key,('Powell lineage',b['session']))
        for key,value in a['features'].items():assert b['features'][key]==value
        assert set(b['features'])==set(a['features'])|set(COLUMNS)
        check_fences(b,timestamp(b['cutoff']),('Powell feature',b['session']))
    rebuilt,metadata=reconstruct(old)
    assert json_safe(rebuilt)==new,'Full Powell geometry recomputation mismatch'
    for key,value in metadata.items():assert fm[key]==value
    eligible=[p for p in new if p['mode']=='midnight' and '2019-01-01'<=p['session']<='2024-12-31']
    assert len(eligible)==len({p['session'] for p in eligible})==1551
    return fm,eligible


def verify_cross_features(manifest,fm):
    from scripts.build_cross_asset_v25 import reconstruct
    from src.features.cross_asset_v25 import COLUMNS,SYMBOLS
    from src.cli import json_safe
    parent=read(fm['parent_feature_manifest'])
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    assert sha(fm['input'])==fm['input_sha256']==parent['output_sha256']
    assert normalized(manifest['feature_input'])==normalized(fm['output'])
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert sha(fm['inventory'])==fm['inventory_sha256']
    assert sha(fm['feature_groups'])==fm['feature_groups_sha256']
    inventory=read(fm['inventory'])
    assert [r['symbol'] for r in fm['asset_caches']]==list(SYMBOLS)
    for r in fm['asset_caches']:
        source=next(v for v in inventory['records'] if v['path']==r['source'])
        # Raw external prices are logically filtered before returning to Python.
        assert sha(r['cache'])==r['cache_sha256'] and r['rows']==source['between_2017_2024']
        with open(r['source'],'rb') as source_file:source_digest=hashlib.file_digest(source_file,'sha256').hexdigest()
        assert source_digest==r['source_sha256']==source['sha256']
        expected=pd.read_parquet(r['source'],columns=['open','high','low','close'],filters=[
            (source['timestamp_column'],'>=',pd.Timestamp('2017-01-01T00:00Z')),
            (source['timestamp_column'],'<',pd.Timestamp('2025-01-01T00:00Z'))])
        cached=pd.read_parquet(path(r['cache']))
        pd.testing.assert_frame_equal(expected,cached)
        assert len(cached)==r['rows'] and cached.index.max()<FINAL
        assert cached.index.is_monotonic_increasing and not cached.index.has_duplicates
    old,new=read(fm['input']),read(fm['output'])
    assert len(old)==len(new)==fm['rows']==4130
    assert fm['new_columns']==list(COLUMNS) and fm['delivery_lag_seconds']==60
    assert fm['spread_and_volume_excluded'] and not fm['historical_receipts_certified']
    assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    for a,b in zip(old,new):
        for key in a:
            if key not in ['features','feature_source_latest']:same_field(a,b,key,('cross source',a['session']))
        assert set(b['features'])==set(a['features'])|set(COLUMNS)
        assert all(b['features'][k]==v for k,v in a['features'].items())
        check_fences(b,timestamp(b['cutoff']),('cross snapshot',b['session']))
    rebuilt,availability=reconstruct(old,fm['asset_caches'])
    assert json_safe(rebuilt)==new and availability==fm['availability']
    eligible=[p for p in new if p['mode']=='midnight' and '2019-01-01'<=p['session']<='2024-12-31']
    assert len(eligible)==len({p['session'] for p in eligible})==1551
    return fm,eligible


def source_libraries(manifest):
    libraries = {}
    hashes = {}
    source_rows = {}
    for library in manifest.get('model_source_manifests', []):
        entries = library['sources']
        library_hash = hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()
        assert library_hash == library['library_sha256'], ('expert library digest', library['model'])
        permitted = set()
        for source in entries:
            filename = normalized(source['file'])
            current_input=normalized(manifest['feature_input'])
            context_cache = filename in {'data/processed/market_math_examples_v8.json',current_input}
            if source.get('origin_manifest') is not None:
                assert sha(source['origin_manifest'])==source['origin_manifest_sha256']
                origin=read(source['origin_manifest'])
                if context_cache:
                    assert normalized(origin['output'])==filename and origin['output_sha256']==source['sha256']
                else:
                    assert any(normalized(j['file'])==filename and j['sha256']==source['sha256'] for j in origin['journals'])
            assert filename.startswith('data/processed/') and (filename.endswith('_journal.json') or context_cache)
            if filename in hashes:
                assert hashes[filename] == source['sha256']
            else:
                assert sha(source['file']) == source['sha256'], ('expert source digest', filename)
            hashes[filename] = source['sha256']
            permitted.add(filename)
            if context_cache:
                if filename==current_input:
                    assert source['sha256']==manifest['feature_input_sha256']
                else:
                    # A frozen augmented input may retain the original v8 context
                    # used by its archived forecaster; verify that exact ancestry.
                    feature_spec=read(manifest['feature_manifest'])
                    assert normalized(feature_spec['input'])==filename
                    assert feature_spec['input_sha256']==source['sha256']
                continue
            if filename not in source_rows:
                rows = read(source['file'])
                assert len(rows) == 1551 and len({r['session'] for r in rows}) == 1551
                for r in rows:
                    assert r['mode'] == 'midnight' and r['session'] < '2025-01-01'
                    check_fences(r, timestamp(r['cutoff']), ('expert source', filename, r['session']))
                source_rows[filename] = {r['session']: r for r in rows}
        libraries[library['model']] = dict(sha256=library_hash, files=permitted)
    return libraries, hashes, source_rows


def main(exp):
    config_file = CONFIGS[exp]
    if config_file is None:
        matches = [str(p.relative_to(ROOT)) for p in (ROOT/'configs').glob('*.json')
                   if json.loads(p.read_text(encoding='utf-8')).get('experiment_id') == exp]
        assert len(matches) == 1, 'Exactly one frozen configuration must identify this experiment'
        config_file = matches[0]
    output_file = f'results/{exp}.json'
    manifest_file = f'data/manifests/{exp}.json'
    if not path(output_file).exists() or not path(manifest_file).exists():
        raise FileNotFoundError('Experiment result and final manifest must both exist before this audit runs')
    cfg, run, manifest = read(config_file), read(output_file), read(manifest_file)
    assert cfg == run['config'] and cfg['experiment_id'] == run['experiment_id'] == exp
    assert cfg['target_joint_coverage'] == .3 and cfg['holdout_start'] == '2025-01-01'
    assert cfg['width_models'] == ['W1', 'W2'] and list(cfg['methods_by_mode']) == ['midnight']
    assert not cfg['promote_to_production']
    assert sha(config_file) == manifest['config_sha256']
    assert normalized(cfg['feature_input']) == normalized(manifest['feature_input'])
    fm, eligible = verify_features(manifest)
    if exp.endswith('061'):
        assert cfg['implementation_only'] is False and cfg['global_source_audit_passed'] is True
        assert cfg['methods_by_mode']['midnight']==['fed_baseline','fed_blank','fed_quality','fed_values']
        assert cfg['train_window']==504 and cfg['min_train']==60
        assert cfg['control_predictive_mass_abs_tolerance']==1e-12
        assert manifest['feature_input_sha256']==cfg['feature_input_sha256']
        assert sha(cfg['feature_manifest'])==cfg['feature_manifest_sha256']
        assert sha(cfg['feature_groups_file'])==cfg['feature_groups_sha256']
        assert sha(cfg['external_verification']['path'])==cfg['external_verification']['sha256']
        assert sha(cfg['feature_audit']['path'])==cfg['feature_audit']['sha256']
        for source_file,digest in cfg['frozen_code_hashes'].items():assert sha(source_file)==digest
    if exp.endswith('062'):
        assert cfg['implementation_only'] is False
        assert cfg['methods_by_mode']['midnight']==['original022_identity','correlated_pearson']
        assert cfg['train_window']==504 and cfg['min_train']==60
        assert manifest['feature_input_sha256']==cfg['feature_input_sha256']
        assert sha(cfg['feature_manifest'])==cfg['feature_manifest_sha256']
        assert sha(cfg['feature_groups_file'])==cfg['feature_groups_working_sha256']
        assert sha(cfg['reference_manifest'])==cfg['reference_manifest_sha256']
        for journal_file,digest in cfg['reference_journal_sha256'].items():
            assert sha(journal_file)==digest
        for source_file,digest in cfg['frozen_source_sha256'].items():
            assert sha(source_file)==digest
    if exp.endswith('060'):
        assert sha('src/models/close_drawdown_v53.py')==cfg['close_drawdown_model_sha256']
        assert manifest['feature_input_sha256']==cfg['close_drawdown_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['close_drawdown_manifest_sha256']
        assert cfg['source_phase_a_freeze']==cfg['feature_phase_a_freeze']==fm['source_phase_a_freeze']
        assert cfg['implementation_only'] is False
        assert cfg['methods_by_mode']['midnight']==['close_drawdown_baseline','close_drawdown_blank','close_drawdown_quality','close_drawdown_values']
        assert cfg['train_window']==504 and cfg['min_train']==60
    if exp.endswith('058'):
        assert sha('src/models/cpi_context_v51.py')==cfg['cpi_model_sha256']
        assert manifest['feature_input_sha256']==cfg['cpi_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['cpi_manifest_sha256']
        assert sha(cfg['global_verification'])==cfg['cpi_global_verification_sha256']
        assert sha(cfg['feature_preflight'])==cfg['cpi_feature_preflight_sha256']
        assert sha(cfg['source_implementation_config'])==cfg['source_implementation_config_sha256']
        assert cfg['feature_phase_a_freeze']==fm['source_phase_a_freeze']
        assert cfg['implementation_only'] is False and cfg['global_source_audit_passed'] is True
        assert cfg['methods_by_mode']['midnight']==['cpi_baseline','cpi_blank','cpi_quality','cpi_values']
        assert cfg['train_window']==504 and cfg['min_train']==60
    if exp.endswith('059'):
        assert sha('src/models/prior_extrema_clock_v52.py')==cfg['prior_extrema_clock_model_sha256']
        assert manifest['feature_input_sha256']==cfg['prior_extrema_clock_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['prior_extrema_clock_manifest_sha256']
        assert cfg['feature_phase_a_freeze']==fm['source_phase_a_freeze']
        assert cfg['implementation_only'] is False
        assert cfg['methods_by_mode']['midnight']==['clock_baseline','clock_blank','clock_quality','clock_values']
        assert cfg['train_window']==504 and cfg['min_train']==60
    if exp.endswith('057'):
        assert sha('src/models/path_transition_v49.py')==cfg['path_transition_model_sha256']
        assert sha(cfg['archive'])==cfg['path_archive_sha256']
        assert sha(cfg['archive_manifest'])==cfg['path_archive_manifest_sha256']
        from scripts.audit_path_transition_v49 import verify_archive_lineage
        path_archive_manifest,path_archive_rows=verify_archive_lineage(cfg)
        assert len(path_archive_rows)==2065
    if exp.endswith('056'):
        assert sha('src/models/record_activity_v48.py')==cfg['record_activity_model_sha256']
        assert manifest['feature_input_sha256']==cfg['record_activity_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['record_activity_manifest_sha256']
    if exp.endswith('055'):
        assert sha('src/models/intersession_gap_v47.py')==cfg['intersession_gap_model_sha256']
        assert manifest['feature_input_sha256']==cfg['intersession_gap_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['intersession_gap_manifest_sha256']
    if exp.endswith('054'):
        assert sha('src/models/residual_curve_v46.py')==cfg['residual_curve_model_sha256']
        assert manifest['feature_input_sha256']==cfg['next_curve_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['next_curve_manifest_sha256']
        assert sha('results/EXP-20261125-031.json')==cfg['reference_experiment_sha256']
    if exp.endswith('053'):
        assert sha('src/models/next_curve_v45.py')==cfg['next_curve_model_sha256']
        assert manifest['feature_input_sha256']==cfg['next_curve_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['next_curve_manifest_sha256']
    if exp.endswith('052'):
        assert sha('src/models/planned_bea_v44.py')==cfg['planned_bea_model_sha256']
        assert manifest['feature_input_sha256']==cfg['planned_bea_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['planned_bea_manifest_sha256']
    if exp.endswith('051'):
        assert sha('src/models/local_transport_v43.py')==cfg['local_transport_model_sha256']
        assert cfg['reference_experiment']=='EXP-20261125-022'
        assert sha('results/EXP-20261125-022.json')==cfg['reference_experiment_sha256']
        assert sha('data/manifests/EXP-20261125-022.json')==cfg['reference_manifest_sha256']
        source_manifest=read('data/manifests/EXP-20261125-022.json')
        for source_journal in source_manifest['journals']:
            assert sha(source_journal['file'])==source_journal['sha256']
    if exp.endswith('050'):
        assert sha('src/models/prior_phase_v42.py')==cfg['prior_phase_model_sha256']
        assert manifest['feature_input_sha256']==cfg['prior_phase_feature_sha256']
        assert sha(cfg['feature_manifest'])==cfg['prior_phase_manifest_sha256']
    if exp.endswith('049'):
        assert sha('src/models/kernel_mixture_v41.py')==cfg['kernel_mixture_model_sha256']
        assert sha(cfg['kernel_archive'])==cfg['kernel_archive_sha256']
        assert sha(cfg['kernel_archive_manifest'])==cfg['kernel_archive_manifest_sha256']
        archive_manifest=read(cfg['kernel_archive_manifest'])
        assert archive_manifest['archive_sha256']==cfg['kernel_archive_sha256']
        assert archive_manifest['rows']==2065 and archive_manifest['holdout_price_rows_read']==0
        assert archive_manifest['mixture_weights_fitted'] is False
        assert archive_manifest['mixture_coverage_calculated'] is False
        for filename,digest in archive_manifest['source_files_sha256'].items():assert sha(filename)==digest
    state_archive=[];state_archive_sha=None;state_selection_cache={};state_base_references={}
    if exp.endswith('048'):
        assert sha('src/models/state_calibration_v40.py')==cfg['state_calibration_model_sha256']
        assert cfg['reference_experiment']=='EXP-20261125-022'
        assert sha('results/EXP-20261125-022.json')==cfg['reference_experiment_sha256']
        assert sha(cfg['state_probability_archive_manifest'])==cfg['state_probability_archive_manifest_sha256']
        state_archive_manifest=read(cfg['state_probability_archive_manifest'])
        assert normalized(state_archive_manifest['archive_file'])==normalized(cfg['state_probability_archive'])
        state_archive_sha=sha(cfg['state_probability_archive'])
        assert state_archive_sha==cfg['state_probability_archive_sha256']==state_archive_manifest['archive_sha256']
        for filename,digest in state_archive_manifest['source_files_sha256'].items():assert sha(filename)==digest
        assert state_archive_manifest['rows']==2065 and not state_archive_manifest['receipt_times_certified']
        assert state_archive_manifest['holdout_price_rows_read']==0 and not state_archive_manifest['predictive_metrics_calculated']
        state_archive=read(cfg['state_probability_archive'])
        assert len(state_archive)==2065 and len({r['session'] for r in state_archive})==2065
        for ar in state_archive:
            assert ar['mode']=='midnight' and ar['session']<'2025-01-01'
            ac,ae=timestamp(ar['cutoff']),timestamp(ar['end'])
            assert ac<ae and timestamp(ar['label_available_at'])==ae
            assert timestamp(ar['forecast_available_at'])<=ac
            for field in ['feature_source_latest','training_latest_end','model_fit_cutoff']:
                if ar.get(field) is not None:assert timestamp(ar[field])<=ac
            probability4(ar['state_probabilities'],('state archive',ar['session']))
            assert ar['forecast_available']==(ar['state_probabilities'] is not None)
            assert ar['state_certifiable']==(ar['realized_state'] is not None)
            if ar['realized_state'] is not None:assert ar['realized_state'] in (0,1,2,3)
            assert not set(ar)&{'hod','lod','anchor','atr','observed','features','hod_zone','lod_zone'}
        state_base_references={wm:{r['session']:r for r in read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')} for wm in ['W1','W2']}
        copied=[r for r in state_archive if r['session']>='2019-01-01'];assert len(copied)==1551
        for ar in copied:
            for wm in ['W1','W2']:
                old=state_base_references[wm][ar['session']]
                assert ar['state_probabilities']==old['state_probabilities']
                for field in ['cutoff','end','feature_source_latest','training_latest_end','model_fit_cutoff']:
                    assert ar.get(field) is None and old.get(field) is None or timestamp(ar[field])==timestamp(old[field])
    if exp.endswith(('046','047')):
        for filename,digest in cfg['frozen_source_sha256'].items():assert sha(filename)==digest
        if exp.endswith('047'):
            assert cfg['additive_reference_experiment']=='EXP-20261126-046'
            assert sha('results/EXP-20261126-046.json')==cfg['additive_reference_experiment_sha256']
        assert sha('results/EXP-20261125-045.json')==cfg['reference_experiment_sha256']
        assert cfg['reference_experiment']=='EXP-20261125-045'
        assert sha(cfg['physical_context_input_audit'])==cfg['physical_context_input_audit_sha256']
        geometry_audit=read(cfg['physical_context_input_audit'])
        assert geometry_audit['feature_input_sha256']==manifest['feature_input_sha256']
        physical_rows=[r for r in read(manifest['feature_input']) if r['mode']=='midnight']
        assert len(physical_rows)==geometry_audit['midnight_snapshots']==2065
        valid_geometry=[r for r in physical_rows if r['valid']]
        assert len(valid_geometry)==geometry_audit['valid_midnight_geometry_rows']==2041
        assert sum('2019-01-01'<=r['session']<='2024-12-31' for r in valid_geometry)==geometry_audit['eligible_valid_geometry_rows']==1545
        for p in valid_geometry:
            assert p['session']<'2025-01-01' and p['atr']>0
            assert p['observed'][1]<=p['anchor']<=p['observed'][0]
            for wm in ['W1','W2']:
                val=np.array([np.floor(width(wm,p['anchor'])*4)/4/p['atr'],
                    (p['observed'][0]-p['anchor'])/p['atr'],(p['anchor']-p['observed'][1])/p['atr']])
                assert np.isfinite(val).all() and (val>=0).all()
        assert geometry_audit['geometry_vectors_checked']==4082 and geometry_audit['geometry_scalar_values_checked']==12246
        assert geometry_audit['invalid_geometry_rows']==geometry_audit['source_rows_at_or_after2025']==0
    if exp.endswith('041'):
        from scripts.audit_reference_inputs_v33 import reconstruct_audit
        assert sha(cfg['reference_input_audit'])==cfg['reference_input_audit_sha256']
        assert read(cfg['reference_input_audit'])==reconstruct_audit()
    expected_sessions = [r['session'] for r in eligible]
    snapshots = {r['session']: r for r in eligible}
    temporal_references={wm:{r['session']:r for r in read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')} for wm in ['W1','W2']} if exp.endswith(('044','045','046','047')) else {}
    budget_references={(kind,wm):{r['session']:r for r in read(f'data/processed/EXP-20261125-044_midnight_temporal_{kind}__deviations_{wm}_journal.json')} for kind in ['chronological','permuted'] for wm in ['W1','W2']} if exp.endswith('045') else {}
    if exp.endswith('045'):
        assert cfg['reference_experiment']=='EXP-20261125-044'
        assert sha('results/EXP-20261125-044.json')==cfg['reference_experiment_sha256']
        assert sha(cfg['optimizer_diagnostic'])==cfg['optimizer_diagnostic_sha256']
    history_cache={}
    sequence_history_cache={}
    if exp.endswith('040'):
        from src.models.sequence_analogue_v32 import sequence,distances
        sequence_rows=[dict(r,end=timestamp(r['end'])) for r in read(manifest['feature_input']) if r['mode']=='midnight' and r['training_valid']]
        for r in sequence_rows:r['_sequence']=sequence(r)
        sequence_references={wm:{r['session']:r for r in read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')} for wm in ['W1','W2']}
    if exp.endswith('039'):
        all_source=read(manifest['feature_input'])
        assert cfg['train_window']==100000 and len(all_source)<100000
        closed_rows=[dict(r,end=timestamp(r['end'])) for r in all_source if r['mode']=='midnight' and r['training_valid']]
        assert all(a['end']<=b['end'] for a,b in zip(closed_rows,closed_rows[1:]))
        def selected_history(cut,policy):
            key=(cut.value,policy)
            if key not in history_cache:
                available=[r for r in closed_rows if r['end']<=cut]
                selected=available[-504:] if policy=='rolling' else available
                labels=[int((r['hod']-r['observed'][0])/r['atr']>1e-9)+2*int((r['observed'][1]-r['lod'])/r['atr']>1e-9) for r in selected]
                climate=(np.bincount(labels,minlength=4)+1)/(len(selected)+4)
                history_cache[key]=(len(available),selected,climate)
            return history_cache[key]
    libraries, source_hashes, sources = source_libraries(manifest)
    copied_expert_experiment = exp.endswith(('017', '019', '020'))
    feature_sets = cfg.get('feature_sets_by_mode', {}).get('midnight', cfg['feature_sets'])
    expected_keys = {(method+'__'+feature, wm)
        for method in cfg['methods_by_mode']['midnight']
        for feature in feature_sets
        if feature in cfg.get('features_for_method', {}).get(method, [feature])
        for wm in cfg['width_models']}
    if copied_expert_experiment or exp.endswith(('031','054')):
        assert set(libraries) == {model for model, _ in expected_keys}
        assert source_hashes, 'Direct expert selection requires a hashed source library'
    else:
        assert not libraries
    residual_ends={}
    if exp.endswith(('031','054')):
        for filename,records in sources.items():
            residual_ends[filename]=np.array([timestamp(r['end']).value for sid,r in sorted(records.items())
                if r.get('hod') is not None and r.get('lod') is not None and r.get('hod_zone') is not None and r.get('lod_zone') is not None],dtype=np.int64)
            assert np.all(np.diff(residual_ends[filename])>=0), 'Residual closure order'
    lookup = {(r['model'], r['width_model']): r for r in run['results']}
    assert set(lookup) == expected_keys, 'Results do not match the frozen configuration'
    assert len(lookup) == len(run['results']) == len(manifest['journals'])
    seen = set()
    count = published = state_count = copied = direct_null_mass = 0
    sequence_support_forecasts=0
    controls = []
    for item in manifest['journals']:
        assert sha(item['file']) == item['sha256'], ('journal digest', item['file'])
        rows = read(item['file'])
        assert len(rows) == item['rows'] == 1551
        assert [r['session'] for r in rows] == expected_sessions, 'Missing/reordered eligible sessions'
        wm = Path(item['file']).stem.rsplit('_', 2)[-2]
        model = rows[0]['feature_set']
        key = model, wm
        assert key in lookup and key not in seen
        seen.add(key)
        result = lookup[key]
        assert result['mode'] == 'midnight'
        for row in rows:
            count += 1
            sid = row['session']; context = exp, model, wm, sid
            source = snapshots[sid]
            assert row['mode'] == 'midnight' and row['feature_set'] == model and sid < '2025-01-01'
            cut = timestamp(row['cutoff'])
            local = cut.tz_convert('America/New_York')
            assert cut < FINAL and local.strftime('%Y-%m-%d') == sid
            assert local.hour == local.minute == local.second == local.microsecond == 0
            assert timestamp(row['end']) > cut
            for field in SNAPSHOT_FIELDS:
                if field in source:
                    same_field(row, source, field, context)
            check_fences(row, cut, context)
            probability4(row.get('state_probabilities'), context)
            probability4(row.get('state_climatology'), context)
            truth = row.get('hod') is not None and row.get('lod') is not None
            if truth and row.get('observed') is not None:
                h, l = row['observed']
                assert row['hod'] >= h - 1e-9 and row['lod'] <= l + 1e-9
                realized = int(row['hod'] > h + 1e-9) + 2*int(row['lod'] < l - 1e-9)
                assert row['true_extension_state'] == realized, (context, 'realized-state contradiction')
                state_count += 1
            else:
                assert row.get('true_extension_state') is None
            if row['hod_zone'] is None:
                assert row['lod_zone'] is None and row.get('reason'), context
                continue
            assert source['valid'], (context, 'forecast supplied to an ineligible input snapshot')
            published += 1
            if exp.endswith('057'):
                kind=row['model_family'].removeprefix('path_')
                assert row['path_mode']==kind
                if kind!='baseline':
                    assert row['path_archive_sha256']==cfg['path_archive_sha256']
                    assert row['path_archive_manifest_sha256']==cfg['path_archive_manifest_sha256']
                    fit=timestamp(row['path_fit_cutoff'])
                    assert fit<=cut and fit.strftime('%Y-%m')==sid[:7]
                    if row.get('path_fallback_reason') is None:
                        assert row['path_simulated_paths']==512
            if exp.endswith('048'):
                kind=row['model_family'].removeprefix('state_')
                assert row['state_calibration_kind']==kind
                if kind!='baseline':
                    assert row['state_archive_sha256']==state_archive_sha
                    assert row['state_calibration_log_epsilon']==1e-12
                    assert row['state_calibration_parameter_count']==(3 if kind=='bias' else 15)
                    assert row['state_calibration_mass_is_guaranteed_calibrated'] is False
                    assert row['state_calibration_forecast_receipts_certified'] is False
                    fit=timestamp(row['state_calibration_fit_cutoff'])
                    assert fit<=cut and fit.strftime('%Y-%m')==sid[:7]
                    if fit.value not in state_selection_cache:
                        selected=[]
                        for ar in state_archive:
                            if timestamp(ar['end'])>fit or timestamp(ar['label_available_at'])>fit:continue
                            if ar['forecast_available'] and ar['state_certifiable'] and ar['realized_state'] is not None:selected.append(ar)
                        state_selection_cache[fit.value]=selected[-252:]
                    selected=state_selection_cache[fit.value]
                    assert row['state_calibration_samples']==row['calibration_samples']==len(selected)<=252
                    digest=hashlib.sha256(json.dumps([r['session'] for r in selected],separators=(',',':')).encode()).hexdigest()
                    assert row['state_calibration_sessions_sha256']==digest
                    latest=max((timestamp(r['end']) for r in selected),default=None)
                    assert latest is None and row['state_calibration_latest_end'] is None or timestamp(row['state_calibration_latest_end'])==latest<=fit
                    base=np.asarray(row['state_calibration_base_probabilities'])
                    assert np.allclose(base,state_base_references[wm][sid]['state_probabilities'],rtol=0,atol=1e-12)
                    requested=np.asarray(row['state_calibration_unprojected_probabilities'])
                    projected=np.asarray(row['state_calibration_projected_probabilities'])
                    supported=np.asarray(row['state_calibration_supported_states'])
                    for values in [base,requested,projected]:probability4(values.tolist(),context)
                    assert np.array_equal(supported,base>0)
                    assert abs(row['state_calibration_removed_mass']-requested[~supported].sum())<1e-12
                    if row['state_calibration_fallback']:
                        assert np.allclose(projected,base,rtol=0,atol=1e-12)
                    else:
                        assert len(selected)>=60 and row['state_calibration_parameters_finite']
                        beta=np.asarray(row['state_calibration_beta']);lp=np.log(np.maximum(base,1e-12))
                        x=np.ones(1) if kind=='bias' else np.r_[1.,lp]
                        assert beta.shape==(len(x)*3,) and np.isfinite(beta).all()
                        z=lp.copy();z[:3]+=x@beta.reshape(len(x),3)
                        expected=np.exp(z-z.max());expected/=expected.sum()
                        assert np.allclose(requested,expected,rtol=0,atol=1e-12)
                        expected=np.where(supported,requested,0.);expected/=expected.sum()
                        assert np.allclose(projected,expected,rtol=0,atol=1e-12)
                    assert np.allclose(row['state_probabilities'],projected,rtol=0,atol=1e-12)
            if exp.endswith(('044','045','046','047')):
                if exp.endswith(('046','047')):
                    geometry_kind=row['model_family'].removeprefix('conditional_' if exp.endswith('047') else 'geometry_')
                    assert row['physical_context_mode']==geometry_kind
                    if exp.endswith('047'):assert row['conditional_context_mode']==geometry_kind
                    kind='baseline' if geometry_kind=='baseline' else 'chronological'
                else:kind=row['model_family'].removeprefix('budget_' if exp.endswith('045') else 'temporal_')
                assert row['temporal_method']==kind
                if kind!='baseline':
                    assert row['temporal_parameter_count']==(728 if exp.endswith('047') else 914 if exp.endswith('046') else 722)
                    if exp.endswith(('046','047')):
                        assert row['temporal_optimizer_budget']==2000
                        assert row['physical_context_fields']==['span_atr','high_barrier_atr','low_barrier_atr']
                        assert row['physical_context_extra_weights_initialized_zero'] is True
                        if exp.endswith('047'):
                            assert row['conditional_extra_weights']==6 and row['conditional_bias_is_multiplicative_gate'] is False
                    if exp.endswith('045'):
                        assert row['temporal_optimizer_budget']==2000
                        assert row['temporal_budget_reference_experiment']=='EXP-20261125-044'
                        from src.models.temporal_budget_v37 import V36_SHA256
                        assert row['temporal_budget_source_v36_sha256']==V36_SHA256==sha('src/models/temporal_coverage_v36.py')
                        old=budget_references[(kind,wm)][sid]
                        for field in ['temporal_fit_cutoff','temporal_fit_latest_end','temporal_training_sessions_sha256',
                            'temporal_complete_training_sequences','temporal_channel_median','temporal_channel_scale']:
                            same_field(old,row,field,(context,'identical budget design'))
                        if old['temporal_optimizer_success'] and not old['temporal_fallback']:
                            for field in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass','temporal_scores',
                                'temporal_selected_action','temporal_selected_score','temporal_optimizer_iterations',
                                'temporal_optimizer_function_evaluations','temporal_optimizer_objective','temporal_optimizer_status']:
                                same_field(old,row,field,(context,'already successful fit budget parity'))
                    assert row['temporal_is_density'] is False and row['temporal_score_is_calibrated'] is False
                    if row['temporal_fallback']:
                        old=temporal_references[wm][sid]
                        for field in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                            same_field(old,row,field,(context,'exact temporal fallback'))
                    else:
                        assert row['temporal_query_complete'] and row['temporal_parameters_finite']
                        assert row['temporal_complete_training_sequences']>=180
                        assert row['state_probabilities'] is None and row['predictive_rectangle_mass'] is None
                        scores=np.asarray(row['temporal_scores'])
                        assert scores.shape==(64,) and np.isfinite(scores).all() and (scores>=0).all() and (scores<=1).all()
                        action=int(np.argmax(scores))
                        assert action==row['temporal_selected_action'] and row['temporal_selected_score']==scores[action]
                        if exp.endswith(('046','047')):
                            val=np.array([np.floor(width(wm,source['anchor'])*4)/4/source['atr'],
                                (source['observed'][0]-source['anchor'])/source['atr'],
                                (source['anchor']-source['observed'][1])/source['atr']])
                            median=np.asarray(row['physical_context_skip_median']);scale=np.asarray(row['physical_context_skip_scale'])
                            assert median.shape==scale.shape==(3,) and np.isfinite(median).all() and np.isfinite(scale).all() and (scale>0).all()
                            skip=np.zeros(3) if geometry_kind=='blank' else (val-median)/scale
                            assert np.allclose(row['physical_context_query_skip'],skip,rtol=0,atol=1e-12)
                            if exp.endswith('047'):
                                shift=np.asarray(row['conditional_shift'])
                                assert shift.shape==(2,) and np.isfinite(shift).all()
                                if geometry_kind=='blank':assert np.array_equal(shift,np.zeros(2))
                        from src.models.coverage_policy_v35 import action_zones
                        hz,lz,cap=action_zones(source,wm,action)
                        assert row['hod_zone']==list(hz) and row['lod_zone']==list(lz) and row['width_cap']==cap
            if exp.endswith('043'):
                kind=row['model_family'].removeprefix('policy_')
                assert row['coverage_policy_criterion']==kind
                if kind!='baseline':
                    assert row['coverage_policy_actions']==64
                    assert row['coverage_policy_score_is_calibrated'] is False
                    assert row['coverage_policy_is_density'] is False
                    assert row['state_probabilities'] is None and row['predictive_rectangle_mass'] is None
                    scores=np.asarray(row['coverage_policy_scores'])
                    assert scores.shape==(64,) and np.isfinite(scores).all() and (scores>=0).all() and (scores<=1).all()
                    action=int(np.argmax(scores))
                    assert action==row['coverage_policy_selected_action']
                    assert row['coverage_policy_selected_score']==scores[action]
                    from src.models.coverage_policy_v35 import action_zones
                    hz,lz,cap=action_zones(source,wm,action)
                    assert row['hod_zone']==list(hz) and row['lod_zone']==list(lz) and row['width_cap']==cap
            if exp.endswith('042'):
                kind=row['model_family'].removeprefix('future_')
                assert row['future_transport_method']==kind
                if kind!='baseline':
                    assert row['future_transport']==kind
                    assert row['future_labels_from_closed_sessions_only'] is True
                    assert row['future_support_count']==row['training_samples']
                    assert row['future_partition_target']==('log1p_future_excursions' if kind=='learned' else 'log1p_original_extensions')
            if exp.endswith('041'):
                assert row['reference_context']==row['model_family'].removeprefix('reference_')
                assert row['reference_input_policy']=='archived_Quant1m_Kestrel_native5s15s_v4'
                assert row['manual_lit_or_josh_included'] is False
            if exp.endswith('040'):
                kind=row['model_family'].removeprefix('sequence_');assert row['sequence_method']==kind
                if kind!='baseline':
                    if cut.value not in sequence_history_cache:
                        past=[r for r in sequence_rows if r['end']<=cut][-504:]
                        complete=[r for r in past if np.isfinite(r['_sequence']).all()]
                        x=np.asarray([r['_sequence'] for r in complete]);q=sequence(source)
                        sequence_history_cache[cut.value]=(complete,x,q)
                    complete,x,q=sequence_history_cache[cut.value]
                    assert row['sequence_complete_candidates']==len(complete)
                    known=bool(np.isfinite(q).all());assert row['sequence_query_complete']==known
                    missing=not known or len(complete)<60
                    assert row['sequence_fallback']==missing
                    if missing:
                        ref=sequence_references[wm][sid]
                        for field in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:
                            same_field(ref,row,field,(context,'exact sequence fallback'))
                    else:
                        raw=x.reshape(-1,4);spread=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0)
                        scale=np.where(spread>1e-6,spread,1.)
                        band=0 if kind=='aligned' else 1;d=distances(x,q,scale,band)
                        n=max(60,int(np.ceil(len(complete)/4)));ids=np.argsort(d,kind='stable')[:n]
                        assert row['sequence_selected_sessions']==[complete[i]['session'] for i in ids]
                        assert row['sequence_selected_count']==row['training_samples']==n
                        assert np.array_equal(row['sequence_channel_scale'],scale)
                        assert timestamp(row['training_latest_end'])==max(r['end'] for r in complete)<=cut
                        assert timestamp(row['model_fit_cutoff'])==cut and not row['fallback']
                        assert row['sequence_band']==band and row['sequence_feature_scaling_samples']==len(complete)
                        assert row['sequence_nearest_distance']==float(d[ids[0]])
                        assert row['sequence_selected_max_distance']==float(d[ids[-1]])
                        from scipy.special import ndtr
                        paired=np.asarray([[(complete[i]['hod']-complete[i]['observed'][0])/complete[i]['atr'],
                            (complete[i]['observed'][1]-complete[i]['lod'])/complete[i]['atr']] for i in ids])
                        weight=np.ones(n)/n
                        label=(paired[:,0]>1e-9).astype(int)+2*(paired[:,1]>1e-9).astype(int)
                        expected_prob=np.bincount(label,weights=weight,minlength=4)
                        assert np.allclose(row['state_probabilities'],expected_prob,atol=1e-10,rtol=0)
                        neff=1/np.sum(weight*weight);mean=np.sum(paired*weight[:,None],axis=0)
                        bandwidth=np.maximum(np.sqrt(np.sum(weight[:,None]*(paired-mean)**2,axis=0))*neff**(-1/6),.25/row['atr'])
                        hz,lz=row['hod_zone'],row['lod_zone'];h,l=row['observed']
                        start=np.array([(hz[0]-h)/row['atr'],(l-lz[1])/row['atr']]);span=(hz[1]-hz[0])/row['atr']
                        marginal=(ndtr((start+span-paired)/bandwidth)-ndtr((start-paired)/bandwidth))/np.maximum(ndtr(paired/bandwidth),1e-15)
                        marginal=np.where(paired<=1e-9,start<=1e-9,np.clip(marginal,0,1))
                        expected_mass=float(np.sum(weight*marginal[:,0]*marginal[:,1]))
                        assert abs(row['predictive_rectangle_mass']-expected_mass)<1e-10
                        sequence_support_forecasts+=1
            if exp.endswith('039'):
                policy=row['model_family'].removeprefix('history_')
                assert row['history_policy']==policy
                available,selected,climate=selected_history(cut,policy)
                assert row['history_available_rows']==available and row['history_selected_rows']==len(selected)
                assert timestamp(row['history_selected_earliest_end'])==selected[0]['end']
                assert timestamp(row['history_selected_latest_end'])==selected[-1]['end']<=cut
                assert np.array_equal(row['state_climatology'],climate)
                if not row['fallback']:
                    fit=timestamp(row['model_fit_cutoff']);_,fit_rows,_=selected_history(fit,policy)
                    assert row['training_samples']==len(fit_rows)
                    assert timestamp(row['training_latest_end'])==fit_rows[-1]['end']<=fit<=cut
                    assert timestamp(row['history_fit_earliest_end'])==fit_rows[0]['end']
            if exp.endswith('038'):
                assert row['split_impurity']==row['model_family'].removeprefix('split_')
                if not row['fallback']:
                    assert row['split_targets']=='log1p_original_HL_extensions'
                    assert row['original_paired_support_rows']==row['training_samples']
            if exp.endswith('037'):
                kind=row['model_family'].removeprefix('conditional_')
                assert row['conditional_density_kind']==kind
                if kind=='mixture' and not row['fallback']:
                    assert row['predictive_scenarios'] and row['mixture_scenario_nodes']>=1
                    assert row['mixture_log_clip_count']>=0
                    assert set(row['mixture_fitted_states'])<=set([1,2,3])
                    assert not set(row['mixture_fitted_states'])&set(row['mixture_empirical_states'])
                    probability4(row['mixture_predicted_state_mass'],context)
                    assert np.allclose(row['mixture_predicted_state_mass'],row['state_probabilities'],atol=1e-10,rtol=0)
                    assert 1-1e-9<=row['effective_support']<=row['mixture_scenario_nodes']+1e-8
            if exp.endswith('036'):
                kind=row['model_family'].removeprefix('regime_')
                assert row['regime_reweighting']==kind
                if kind=='control' or row['fallback']:assert not row['regime_weights_applied']
                else:
                    assert row['regime_weights_applied'] and row['regime_recent_sessions']==63
                    assert timestamp(row['reweight_fit_cutoff'])==timestamp(row['model_fit_cutoff'])
                    assert timestamp(row['reweight_training_latest_end'])==timestamp(row['training_latest_end'])
                    assert 1-1e-9<=row['regime_effective_support']<=row['training_samples']+1e-8
                    if kind=='recency':
                        assert row['regime_factor_max']==1.
                        assert row['regime_factor_min']==np.exp2(-(row['training_samples']-1)/63)
                    else:assert .25<=row['regime_factor_min']<=row['regime_factor_max']<=4.
            if exp.endswith('035'):
                assert row['partition_coordinates']==row['model_family'].removeprefix('partition_')
                if not row['fallback']:assert row['partition_dimensions']==2
            if exp.endswith('033'):
                assert row['cross_context_kind']==row['model_family'].removeprefix('cross_')
            if exp.endswith('032'):
                kind={'clock_atr':'atr','clock_prior':'clock','clock_updated':'updated'}[row['model_family']]
                f=source['features'];sigma=f.get('clock_expected_sigma');missing=False
                if kind=='atr':factor=1.
                elif sigma is None or not np.isfinite(sigma) or sigma<=0:factor=1.;missing=True
                else:
                    if kind=='updated':
                        ratio=f.get('clock_prefix_ratio')
                        if ratio is None or not np.isfinite(ratio) or ratio<0:ratio=1.;missing=True
                        sigma*=np.sqrt((1.+min(4.,max(.25,ratio)))/2.)
                    factor=min(4.,max(.05,sigma))
                assert row['variance_clock_scale']==kind
                assert row['variance_clock_factor']==factor and row['variance_clock_missing_current']==missing
            if exp.endswith('030'):
                rule=row['model_family'].removeprefix('pool_')
                assert row['density_pool']==rule
                assert row['pool_members']==(1 if row.get('fallback') or rule=='reference' else 3)
                if not row.get('fallback'):
                    assert row['pool_uniform_prior_share']==.05
                    assert 1-1e-9<=row['pool_effective_support']<=row['training_samples']+1e-8
            if exp.endswith(('031','054')):
                assert row['expert_library_sha256']==libraries[model]['sha256']
                source_exp,source_model=row['source_residual_reference'].split('/',1)
                filename=f'data/processed/{source_exp}_midnight_{source_model}_{wm}_journal.json'
                assert filename in libraries[model]['files']
                chosen=sources[filename][sid]
                for key in ['cutoff','end','contract','anchor','atr','observed']:same_field(row,chosen,key,(context,'residual source'))
                assert timestamp(row['source_forecast_cutoff'])==cut
                ends=residual_ends[filename];closed_count=int(np.searchsorted(ends,cut.value,side='right'))
                assert row['residual_closed_candidates']==min(252,closed_count)
                if closed_count<60:
                    assert row['fallback'] and row['residual_calibration_samples']==row['calibration_samples']==0
                    for key in ['hod_zone','lod_zone','state_probabilities']:same_field(row,chosen,key,(context,'cold source parity'))
                    assert row['residual_fit_cutoff'] is None and row['residual_calibration_latest_end'] is None
                else:
                    assert not row['fallback']
                    fit=timestamp(row['residual_fit_cutoff']);used=int(np.searchsorted(ends,fit.value,side='right'))
                    assert 60<=used and row['residual_calibration_samples']==row['calibration_samples']==min(252,used)
                    assert timestamp(row['residual_calibration_latest_end']).value==int(ends[used-1])
                    assert timestamp(row['residual_calibration_latest_end'])<=fit<=cut
                    assert fit.tz_convert('America/New_York').strftime('%Y-%m')==sid[:7]
                    expected_mode='forest' if row['residual_method']=='conditional' and min(252,used)>=180 else 'uniform'
                    assert row['residual_calibration_mode']==expected_mode
            cap = width(wm, row['anchor'])
            assert cap == row['width_cap']
            for zone in ['hod_zone', 'lod_zone']:
                lo, hi = row[zone]
                assert np.isfinite([lo, hi]).all() and 0 <= hi-lo <= cap+1e-9, (context, zone)
                assert abs(lo*4-round(lo*4)) < 1e-9 and abs(hi*4-round(hi*4)) < 1e-9, (context, 'tick')
            assert row['hod_zone'][0] >= row['observed'][0] - 1e-9
            assert row['lod_zone'][1] <= row['observed'][1] + 1e-9
            mass = row.get('predictive_rectangle_mass')
            if mass is not None:
                assert np.isfinite(mass) and -1e-9 <= mass <= 1+1e-9, (context, 'predictive mass')
            else:
                direct_null_mass += 1
            if row.get('coverage_rank_score') is not None:
                assert row.get('coverage_score_is_calibrated') is False
            if 'gate_score_is_calibrated_probability' in row:
                assert row['gate_score_is_calibrated_probability'] is False
            if copied_expert_experiment:
                library = libraries[model]
                assert row['expert_library_sha256'] == library['sha256']
                if exp.endswith('020'):
                    assert row.get('selected_expert') is None
                    for side,zone in [('high','hod_zone'),('low','lod_zone')]:
                        selected_exp,selected_model=row[f'source_{side}_expert'].split('/',1)
                        filename=f'data/processed/{selected_exp}_midnight_{selected_model}_{wm}_journal.json'
                        assert filename in library['files']
                        chosen=sources[filename][sid]
                        for field in ['session','cutoff','end','contract','anchor','observed','hod','lod','width_cap',zone]:
                            same_field(row,chosen,field,(context,'selected '+side+' expert'))
                    assert row.get('state_probabilities') is None, 'No invented joint state probability for mixed experts'
                else:
                    selected = row['selected_expert']
                    selected_exp, selected_model = selected.split('/', 1)
                    filename = f'data/processed/{selected_exp}_midnight_{selected_model}_{wm}_journal.json'
                    assert filename in library['files']
                    chosen = sources[filename][sid]
                    for field in ['session','cutoff','end','contract','anchor','observed','hod','lod',
                                  'hod_zone','lod_zone','width_cap','state_probabilities']:
                        same_field(row, chosen, field, (context, 'selected expert'))
                if row.get('source_forecast_cutoff') is not None:assert timestamp(row['source_forecast_cutoff']) == cut
                copied += 1
        assert evaluate(rows) == result['metrics'], (exp, model, wm, 'metric recomputation')
        assert state_report(rows) == result['formation_probability_metrics'], (exp, model, wm, 'state metric recomputation')
        expected_future = [{**r, 'hod': r['future_hod'], 'lod': r['future_lod']} for r in rows]
        assert evaluate(expected_future) == result['future_only_metrics'], (exp, model, wm, 'future-only metrics')
        for year in range(2019, 2025):
            assert evaluate([r for r in rows if r['session'].startswith(str(year))]) == result['by_year'][str(year)]
        for state in range(4):
            assert evaluate([r for r in rows if r.get('true_extension_state') == state]) == result['by_realized_extension_state'][str(state)]
        if exp.endswith('015') and model == 'leaf_forest__deviations':
            previous = read(f'data/processed/EXP-20261125-013_midnight_leaf_forest__deviations_{wm}_journal.json')
            assert len(previous) == len(rows)
            for old, new in zip(previous, rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities']:
                    same_field(old, new, field, (exp, wm, 'control parity'))
            controls.append(dict(model=model, width_model=wm, reference='EXP-20261125-013', parity='exact_zones_and_probabilities'))
        if exp.endswith('032') and model=='clock_atr__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'ATR Scott control parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('033') and model=='cross_baseline__fixed_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'cross baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('034'):
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                same_field(old,new,'state_probabilities',(exp,wm,'unchanged distribution'))
                if old['hod_zone'] is None:
                    assert new['hod_zone'] is None;continue
                assert new['selector_baseline_mass']==old['predictive_rectangle_mass']
                assert new['predictive_rectangle_mass']>=old['predictive_rectangle_mass']-1e-12
                for z in ['hod_zone','lod_zone']:
                    assert new[z][1]-new[z][0]==old[z][1]-old[z][0]
                if result['method']=='selector_control':
                    for field in ['hod_zone','lod_zone','predictive_rectangle_mass']:
                        same_field(old,new,field,(exp,wm,'exact selector control'))
                else:
                    assert new['selector_mass_gain']==new['predictive_rectangle_mass']-new['selector_baseline_mass']
                    assert new['selector_global_optimum_certified'] is False
            if result['method']=='selector_control':
                controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('035') and model=='partition_sides__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'side coordinate control'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('036') and model=='regime_control__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'regime control parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('037') and model=='conditional_baseline__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'conditional mixture baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('038') and model=='split_squared_error__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'L2 split control parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_and_mass'))
        if exp.endswith('039') and model=='history_rolling__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'rolling history control parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('040') and model=='sequence_baseline__deviations':
            previous=sequence_references[wm]
            for new in rows:
                old=previous[new['session']]
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'sequence baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('041') and model=='reference_baseline__reference_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'archived reference baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('042') and model=='future_baseline__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'future transport baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('043') and model=='policy_baseline__deviations':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'coverage policy baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if (exp.endswith('044') and model=='temporal_baseline__deviations') or (exp.endswith('045') and model=='budget_baseline__deviations') or (exp.endswith('046') and model=='geometry_baseline__deviations') or (exp.endswith('047') and model=='conditional_baseline__deviations'):
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'temporal coverage baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('048') and model=='state_baseline__deviations':
            previous=state_base_references[wm]
            for new in rows:
                old=previous[new['session']]
                for field in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'state calibration baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('049') and model in ('mixture_reference__mixture_context','mixture_native__mixture_context'):
            source_exp,source_model=(('EXP-20261125-022','smooth_scott__deviations')
                if model=='mixture_reference__mixture_context' else ('EXP-20261125-027','smooth_scott__native_compact'))
            previous=read(f'data/processed/{source_exp}_midnight_{source_model}_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,model,'source kernel control parity'))
            controls.append(dict(model=model,width_model=wm,reference=source_exp,parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('050') and model=='phase_baseline__prior_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'prior phase baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('051') and model in ('local_baseline__deviations','local_zero__deviations'):
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,model,'local transport identity control'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('051'):
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            for old,new in zip(previous,rows):
                for field in ['session','state_probabilities','state_climatology','effective_support']:
                    same_field(old,new,field,(exp,wm,model,'unchanged source state mass and neff'))
        if exp.endswith('052') and model=='bea_baseline__planned_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'planned BEA baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('053') and model=='curve_baseline__curve_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'next-maturity baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('054') and model=='residual_curve_baseline__fixed_curve_context':
            previous=read(f'data/processed/EXP-20261125-031_midnight_residual_conditional__fixed_residual_context_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'residual conditional031 baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-031',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('055') and model=='gap_baseline__gap_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'intersession gap baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('056') and model=='activity_baseline__activity_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'record activity baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('057') and model=='path_baseline__fixed_path_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                    same_field(old,new,field,(exp,wm,'path baseline parity'))
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_zones_probabilities_climatology_and_mass'))
        if exp.endswith('059') and model=='clock_baseline__clock_context':
            from scripts.audit_prior_extrema_clock_v52 import baseline_row
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                assert baseline_row(old)==baseline_row(new),(exp,wm,new['session'],'full022 baseline row parity')
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_all_legacy_snapshot_and_forecast_fields_excluding_new_provenance_and_method_identity'))
        if exp.endswith('058') and model=='cpi_baseline__cpi_context':
            from scripts.audit_cpi_context_v51 import baseline_row
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                assert baseline_row(old)==baseline_row(new),(exp,wm,new['session'],'full022 CPI baseline row parity')
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_all_legacy_snapshot_and_forecast_fields_excluding_new_CPI_provenance_and_method_identity'))
        if exp.endswith('060') and model=='close_drawdown_baseline__close_drawdown_context':
            from scripts.audit_close_drawdown_v53 import baseline_row
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                assert baseline_row(old)==baseline_row(new),(exp,wm,new['session'],'full022 close DD/DU baseline row parity')
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',parity='exact_all_legacy_snapshot_and_forecast_fields_excluding_new_close_provenance_and_method_identity'))
        if exp.endswith('061') and model=='fed_baseline__fed_policy_context':
            previous=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
            assert len(previous)==len(rows)==1551
            for old,new in zip(previous,rows):
                for field in ['session','hod_zone','lod_zone','width_cap','state_probabilities','state_climatology']:
                    same_field(old,new,field,(exp,wm,'Fed baseline exact published-field parity'))
                a,b=old.get('predictive_rectangle_mass'),new.get('predictive_rectangle_mass')
                assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<=1e-12)
            controls.append(dict(model=model,width_model=wm,reference='EXP-20261125-022',
                parity='exact_zones_probabilities_climatology_mass_absolute_tolerance1e-12_predeclared'))
    assert seen == set(lookup)
    if exp.endswith(('015','032','033','034','035','036','037','038','039','040','041','042','043','044','045','046','047','048')):
        assert len(controls) == 2
    if exp.endswith('049'):assert len(controls)==4
    if exp.endswith('050'):assert len(controls)==2
    if exp.endswith('051'):assert len(controls)==4
    if exp.endswith('052'):assert len(controls)==2
    if exp.endswith('053'):assert len(controls)==2
    if exp.endswith('054'):assert len(controls)==2
    if exp.endswith('055'):assert len(controls)==2
    if exp.endswith('056'):assert len(controls)==2
    if exp.endswith('057'):assert len(controls)==2
    if exp.endswith('059'):assert len(controls)==2
    if exp.endswith('058'):assert len(controls)==2
    if exp.endswith('060'):assert len(controls)==2
    if exp.endswith('061'):assert len(controls)==2
    if exp.endswith('033'):
        for wm in cfg['width_models']:
            variants={k:read(f'data/processed/{exp}_midnight_cross_{k}__fixed_context_{wm}_journal.json') for k in ['blank','availability','prices']}
            early=0
            for i,sid in enumerate(expected_sessions):
                f=snapshots[sid]['features']
                if any(v is not None for k,v in f.items() if k.startswith(('cross_eurusd_','cross_xauusd_'))):break
                early+=1
                for k in ['availability','prices']:
                    for field in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:
                        same_field(variants['blank'][i],variants[k][i],field,(exp,wm,sid,'no-source era parity'))
            assert early>1000
    assert count==1551*len(manifest['journals'])
    verification = dict(experiment_id=exp, journals=len(manifest['journals']), rows_verified=count,
        forecasts_verified=published, feature_rows_verified=fm['rows'], eligible_sessions_per_journal=1551,
        realized_states_verified=state_count, controls=controls,
        immutable_expert_sources_verified=len(source_hashes), selected_expert_copies_verified=copied,
        direct_forecasts_with_no_probability_mass=direct_null_mass,
        metric_and_state_recomputation='passed', annual_and_state_metrics_recomputed=True,
        future_only_metrics_recomputed=True, sha256='passed', legacy_features_unchanged=True,
        width_violations=0, tick_violations=0, publication_fence_violations=0,
        target_contradictions=0, holdout_price_rows_read=0)
    if exp.endswith('040'):verification['sequence_support_and_mass_forecasts_recomputed']=sequence_support_forecasts
    if exp.endswith('048'):
        verification.update(state_archive_rows_verified=len(state_archive),state_archive_sha256=state_archive_sha,
            distinct_closed_calibration_selections_verified=len(state_selection_cache))
    if exp.endswith('051'):verification['source_state_mass_and_effective_support_unchanged']=True
    if exp.endswith('057'):
        verification.update(path_archive_rows_verified=len(path_archive_rows),
            path_archive_lineage_sha256='passed',
            path_archive_is_forecast_expert_journal=False)
    path(f'results/{exp}_VERIFICATION.json').write_text(json.dumps(verification, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(verification, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('experiment_id', choices=CONFIGS)
    main(parser.parse_args().experiment_id)
