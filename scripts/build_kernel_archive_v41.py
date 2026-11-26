"""Replay frozen paired Scott forecasts, then archive closed truth log densities.

No mixture weights, mixture zones or new predictive performance are calculated.
Private archive generation must wait for the parent's protocol/code freeze.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.run_extensions_v7 import publication_query
from scripts.build_state_probability_archive_v40 import physical_state,same_field,time_text
from src.models.extension_distributions import target_pairs,states,tree_model
from src.models.smooth_rectangle_v12 import SmoothRectangle

ROOT=Path(__file__).resolve().parents[1]
SOURCES={
    '022_deviations':dict(input='data/processed/market_math_examples_v8.json',
        feature_manifest='data/manifests/market_math_features_v8.json',
        groups='configs/market_math_feature_groups_v8.json',config='configs/midnight_smooth_v12.json',
        feature_set='deviations',experiment='EXP-20261125-022'),
    '027_native_compact':dict(input='data/processed/native_texture_examples_v18.json',
        feature_manifest='data/manifests/native_texture_features_v18.json',
        groups='configs/native_texture_feature_groups_v18.json',config='configs/midnight_native_texture_v18.json',
        feature_set='native_compact',experiment='EXP-20261125-027')}
SOURCE_KEYS=tuple(SOURCES)
ARCHIVE='data/processed/kernel_likelihood_archive_v41.json'
MANIFEST='data/manifests/kernel_likelihood_archive_v41.json'
CODE_FILES=['scripts/build_kernel_archive_v41.py','scripts/build_state_probability_archive_v40.py',
    'src/models/kernel_mixture_v41.py','src/models/smooth_rectangle_v12.py',
    'src/models/extension_distributions.py','src/models/indicator_research.py','experiments/run_extensions_v7.py',
    'src/prediction/zones.py']
SOURCE_FIELDS=['session','mode','contract','cutoff','end','feature_source_latest','anchor','atr','observed',
    'hod','lod','future_hod','future_lod','valid','training_valid','input_reason']
PARITY_FIELDS=['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass',
    'kernel_bandwidth_atr','kernel_bandwidth_rule','effective_support','training_latest_end','model_fit_cutoff',
    'training_samples','calibration_samples','fallback','reason','state_climatology']


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):
    with (ROOT/relative).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def plain(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,(tuple,list)):return [plain(v) for v in value]
    if isinstance(value,dict):return {k:plain(v) for k,v in value.items()}
    if isinstance(value,pd.Timestamp):return value.isoformat()
    if isinstance(value,np.generic):return value.item()
    return value


def aligned_inputs(inputs):
    """Keep every midnight row and prove native augmentation preserves v8."""
    assert set(inputs)==set(SOURCE_KEYS)
    indexes={}
    for source,rows in inputs.items():
        assert all(r['session']<'2025-01-01' for r in rows),'Final holdout is closed'
        keys=[(r['session'],r['mode']) for r in rows]
        assert len(keys)==len(set(keys)),('Duplicate source snapshot',source)
        indexes[source]=dict(zip(keys,rows))
    assert set(indexes[SOURCE_KEYS[0]])==set(indexes[SOURCE_KEYS[1]])
    for key,base in indexes[SOURCE_KEYS[0]].items():
        native=indexes[SOURCE_KEYS[1]][key]
        for field in base:
            if field!='features':same_field(base,native,field)
        assert all(native['features'].get(k)==v for k,v in base['features'].items()),('Legacy feature changed',key)
    out={}
    for source,rows in inputs.items():
        parsed=[]
        for original in rows:
            if original['mode']!='midnight':continue
            r={**original,'features':dict(original['features'])}
            for field in ['cutoff','end','feature_source_latest','native_texture_assumed_available_at']:
                if r.get(field) is not None:r[field]=pd.Timestamp(r[field])
            assert r['cutoff']<r['end']
            for field in ['feature_source_latest','native_texture_assumed_available_at']:
                assert r.get(field) is None or r[field]<=r['cutoff'],('Source publication fence',source,r['session'],field)
            parsed.append(r)
        assert [r['session'] for r in parsed]==sorted({r['session'] for r in parsed})
        out[source]=parsed
    assert [r['session'] for r in out[SOURCE_KEYS[0]]]==[r['session'] for r in out[SOURCE_KEYS[1]]]
    return out


def source_latest(row):
    values=[row.get(k) for k in ['feature_source_latest','native_texture_assumed_available_at'] if row.get(k) is not None]
    return max(values) if values else None


def forecast_record(prediction,history,current,reason):
    if prediction is None:return dict(hod_zone=None,lod_zone=None,state_probabilities=None,reason=reason,state_climatology=None)
    record={**prediction.get('metadata',{}),**{k:v for k,v in prediction.items() if k!='metadata'},'reason':None}
    record['state_climatology']=((np.bincount(states(target_pairs(history)),minlength=4)+1)/(len(history)+4)).tolist()
    return plain(record)


def evaluate_truth(snapshot,current,known):
    """Call only after every source has published; preserve exact structural zero."""
    from src.models.kernel_mixture_v41 import mixed_log_density
    if not snapshot['forecast_available']:return None,False,'missing_forecast'
    if not known:return None,False,'unknown_target'
    atr=current.get('atr')
    assert atr is not None and np.isfinite(atr) and atr>0,'Available kernel requires valid current scale'
    realized=target_pairs([current])[0]
    value=float(mixed_log_density(snapshot['_y'],snapshot['_w'],snapshot['kernel_bandwidth_atr'],realized))
    if np.isneginf(value):return None,True,'structural_zero'
    assert np.isfinite(value),'Finite log density or exact negative infinity required'
    return value,False,None


def build_archive(inputs,columns,journals,models=None,min_train=60,train_window=504):
    """Pure helper with fixture-sized inputs; main enforces real-data counts."""
    from src.models.kernel_mixture_v41 import kernel_bandwidth
    assert min_train>=1 and train_window>=min_train
    parsed=aligned_inputs(inputs);reference=parsed[SOURCE_KEYS[0]]
    assert set(columns)==set(journals)==set(SOURCE_KEYS)
    old_sessions=[r['session'] for r in reference if r['session']>='2019-01-01']
    lookup={}
    for key in SOURCE_KEYS:
        assert set(journals[key])=={'W1','W2'}
        lookup[key]={}
        for wm,rows in journals[key].items():
            assert [r['session'] for r in rows]==old_sessions,('Immutable reference scope',key,wm)
            lookup[key][wm]={r['session']:r for r in rows}
    if models is None:models={key:SmoothRectangle(columns[key],'scott') for key in SOURCE_KEYS}
    assert set(models)==set(SOURCE_KEYS)
    phases={phase:dict(rows=0,physical_targets_known=0,physical_targets_unknown=0,paired_forecasts_available=0,
        paired_truth_evaluated=0,structural_zero_one_source=0,structural_zero_both_sources=0,
        sources={key:dict(forecasts_available=0,forecasts_missing=0,finite_log_densities=0,
            structural_zero_log_densities=0,forecast_with_unknown_target=0) for key in SOURCE_KEYS})
        for phase in ['2017_2018','2019_2024']}
    parity={key:{wm:0 for wm in ['W1','W2']} for key in SOURCE_KEYS}
    archive=[]
    for i,base in enumerate(reference):
        snapshots={};histories={};predictions={}
        # Finish BOTH sources and BOTH caps before attaching/scoring current truth.
        for key in SOURCE_KEYS:
            rows=parsed[key];current=rows[i];model=models[key]
            history=[r for r in rows[:i] if r['end']<=current['cutoff'] and r['training_valid']][-train_window:]
            histories[key]=history
            ready=bool(current['valid'] and len(history)>=min_train)
            reason=current.get('input_reason')
            if not ready and current['valid']:reason='insufficient_training_history'
            query=publication_query(current)
            assert not set(query)&{'hod','lod','future_hod','future_lod','true_extension_state','training_valid'}
            predictions[key]={wm:model.forecast(history,query,wm) if ready else None for wm in ['W1','W2']}
            if ready:
                y,w=np.asarray(model.y).copy(),np.asarray(model.w).copy()
                bandwidth=kernel_bandwidth(y,w,current['atr'])
                for wm in ['W1','W2']:
                    assert np.array_equal(bandwidth,predictions[key][wm]['metadata']['kernel_bandwidth_atr'])
                meta=predictions[key]['W1']['metadata']
                assert meta['training_latest_end']<=current['cutoff']
                if meta.get('model_fit_cutoff') is not None:
                    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=current['cutoff']
            else:y=w=bandwidth=None;meta={};assert reason
            latest=source_latest(current)
            snapshots[key]=dict(forecast_available=ready,training_latest_end=time_text(meta.get('training_latest_end')),
                model_fit_cutoff=time_text(meta.get('model_fit_cutoff')),feature_source_latest=time_text(latest),
                native_texture_assumed_available_at=time_text(current.get('native_texture_assumed_available_at')),
                state_probabilities=plain(predictions[key]['W1']['state_probabilities']) if ready else None,
                kernel_bandwidth_atr=plain(bandwidth),reason=reason if not ready else None,_y=y,_w=w)
        # Current label and likelihood attachment begins here, never in query.
        realized=physical_state(base);known=realized is not None
        for key in SOURCE_KEYS:
            current=parsed[key][i];s=snapshots[key]
            log_density,zero,density_reason=evaluate_truth(s,current,known)
            s.update(log_density_at_truth=log_density,log_density_is_zero=zero,log_density_reason=density_reason)
            del s['_y'],s['_w']
            if base['session']>='2019-01-01':
                for wm in ['W1','W2']:
                    old=lookup[key][wm][base['session']]
                    for field in SOURCE_FIELDS:same_field(old,current,field)
                    if key=='027_native_compact':
                        assert time_text(old.get('native_texture_assumed_available_at'))==time_text(current.get('native_texture_assumed_available_at'))
                    rebuilt=forecast_record(predictions[key][wm],histories[key],current,s['reason'])
                    for field in PARITY_FIELDS:same_field(old,rebuilt,field)
                    parity[key][wm]+=1
        source_times=[pd.Timestamp(s['feature_source_latest']) for s in snapshots.values() if s['feature_source_latest'] is not None]
        row=dict(session=base['session'],mode='midnight',contract=base['contract'],cutoff=time_text(base['cutoff']),
            end=time_text(base['end']),label_available_at=time_text(base['end']),forecast_available_at=time_text(base['cutoff']),
            feature_source_latest=time_text(max(source_times) if source_times else None),target_certifiable=known,
            realized_state=realized,sources=snapshots)
        archive.append(row)
        c=phases['2017_2018' if base['session']<'2019-01-01' else '2019_2024']
        c['rows']+=1;c['physical_targets_known']+=int(known);c['physical_targets_unknown']+=int(not known)
        paired=all(s['forecast_available'] for s in snapshots.values())
        c['paired_forecasts_available']+=int(paired);c['paired_truth_evaluated']+=int(paired and known)
        zeros=sum(s['log_density_is_zero'] for s in snapshots.values()) if paired and known else 0
        c['structural_zero_one_source']+=int(zeros==1);c['structural_zero_both_sources']+=int(zeros==2)
        for key,s in snapshots.items():
            z=c['sources'][key];z['forecasts_available']+=int(s['forecast_available'])
            z['forecasts_missing']+=int(not s['forecast_available'])
            z['finite_log_densities']+=int(s['log_density_at_truth'] is not None)
            z['structural_zero_log_densities']+=int(s['log_density_is_zero'])
            z['forecast_with_unknown_target']+=int(s['forecast_available'] and not known)
    return archive,dict(rows=len(archive),phase_counts=phases,immutable_forecast_parity_rows=parity,
        truth_attached_after_all_source_forecasts=True,feature_source_fence_violations=0,
        closed_training_fence_violations=0,holdout_price_rows_read=0)


def immutable_json(relative,value):
    payload=(json.dumps(value,indent=2,allow_nan=False)+'\n').encode('utf-8');p=ROOT/relative
    if p.exists():assert p.read_bytes()==payload,('Immutable rebuild differs',relative)
    else:p.write_bytes(payload)


def main():
    # Never invoke before the parent's builder/protocol freeze.
    inputs={};columns={};journals={};hash_files=[];provenance=[]
    params=tree_model().get_params()
    assert all(params[k]==v for k,v in dict(n_estimators=128,max_depth=6,min_samples_leaf=20,
        max_features=.8,bootstrap=False,n_jobs=1,random_state=271828).items())
    for key,spec in SOURCES.items():
        cfg=read(spec['config']);fm=read(spec['feature_manifest']);groups=read(spec['groups'])
        assert cfg['feature_input']==spec['input'] and cfg['holdout_start']=='2025-01-01'
        assert cfg['min_train']==60 and cfg['train_window']==504
        assert sha(spec['input'])==fm['output_sha256']
        columns[key]=[k for group in cfg['feature_sets'][spec['feature_set']] for k in groups[group]]
        inputs[key]=read(spec['input']);assert len(inputs[key])==4130
        ref_manifest=f'data/manifests/{spec["experiment"]}.json';rm=read(ref_manifest)
        recorded={str(Path(item['file'])):item['sha256'] for item in rm['journals']}
        journals[key]={}
        hash_files.extend([spec['input'],spec['config'],spec['feature_manifest'],spec['groups'],ref_manifest])
        for wm in ['W1','W2']:
            filename=f'data/processed/{spec["experiment"]}_midnight_smooth_scott__{spec["feature_set"]}_{wm}_journal.json'
            assert sha(filename)==recorded[str(Path(filename))]
            journals[key][wm]=read(filename);hash_files.append(filename)
        cache=fm['bar_cache'] if key=='022_deviations' else fm['native_source']
        expected=fm['bar_cache_sha256'] if key=='022_deviations' else fm['native_sha256']
        assert sha(str(Path(cache)))==expected
        provenance.append(dict(source=key,cache=cache,cache_sha256=expected,binary_hash_verified_without_price_row_decoding=True))
    with threadpool_limits(limits=1):archive,audit=build_archive(inputs,columns,journals)
    assert len(archive)==2065 and audit['immutable_forecast_parity_rows']=={key:{'W1':1551,'W2':1551} for key in SOURCE_KEYS}
    assert all('2017-01-01'<=r['session']<'2025-01-01' for r in archive)
    for r in archive:
        t=pd.Timestamp(r['cutoff']).tz_convert('America/New_York')
        assert t.hour==t.minute==t.second==t.microsecond==0
    immutable_json(ARCHIVE,archive)
    hash_files.extend([*CODE_FILES,'docs/KERNEL_ARCHIVE_V41_PROTOCOL.md'])
    manifest=dict(archive_version='v41',archive_file=ARCHIVE,archive_sha256=sha(ARCHIVE),**audit,
        source_files_sha256={name:sha(name) for name in dict.fromkeys(hash_files)},bar_provenance=provenance,
        source_feature_columns=columns,min_train=60,train_window=504,source_kernel='original_Scott_separate_per_source',
        log_density_measure='(delta_zero_plus_Lebesgue_positive)^2_on_common_current_ATR_extensions',
        finite_log_densities_clipped=False,structural_zero_serialization='None_with_log_density_is_zero_true',
        missing_or_unknown_serialization='None_with_log_density_is_zero_false_and_explicit_reason',
        forecast_available_at_policy='nominal_cutoff_assumption_not_certified_receipt',
        receipt_times_certified=False,native_assumed_lag_seconds=60,final_test_opened=False,
        raw_prices_or_support_centers_in_archive=False,mixture_weights_fitted=False,mixture_coverage_calculated=False,
        production_allowed=False,limitations=['Paired likelihoods are outcomes attached only after source forecasts',
            'Physical target availability and source forecast availability are distinct',
            'Separate Scott bandwidths are preserved; no pooled bandwidth or density floor',
            'Calendar, ATR proxy, capture quality, native receipt and external-vintage limits inherited',
            'Replay parity verifies technical reconstruction, not independent validation'])
    immutable_json(MANIFEST,manifest)
    print(json.dumps({k:manifest[k] for k in ['archive_version','archive_sha256','rows','phase_counts',
        'immutable_forecast_parity_rows','holdout_price_rows_read','mixture_coverage_calculated']},indent=2))


if __name__=='__main__':main()
