"""Private causal state-probability archive; no zones or predictive metrics.

Generation is deliberately limited to pre-2019 rows. Later probabilities are
copied from both immutable 022 journals after exact cap/source parity checks.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.run_extensions_v7 import publication_query
from src.models.extension_distributions import MonthlyDistribution,target_pairs,states,tree_model

ROOT=Path(__file__).resolve().parents[1]
INPUT='data/processed/market_math_examples_v8.json'
FEATURE_MANIFEST='data/manifests/market_math_features_v8.json'
GROUPS='configs/market_math_feature_groups_v8.json'
CONFIG='configs/midnight_smooth_v12.json'
REFERENCE_MANIFEST='data/manifests/EXP-20261125-022.json'
JOURNALS={w:f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{w}_journal.json' for w in ['W1','W2']}
ARCHIVE='data/processed/state_probability_archive_v40.json'
MANIFEST='data/manifests/state_probability_archive_v40.json'
CODE_FILES=['scripts/build_state_probability_archive_v40.py','src/models/extension_distributions.py',
    'src/models/indicator_research.py','experiments/run_extensions_v7.py']
COPY_METADATA=['training_latest_end','model_fit_cutoff','training_samples','calibration_samples','fallback','reason']
SOURCE_FIELDS=['session','mode','contract','cutoff','end','feature_source_latest','anchor','atr','observed',
    'hod','lod','future_hod','future_lod','valid','training_valid','input_reason']
TIME_FIELDS={'cutoff','end','feature_source_latest','training_latest_end','model_fit_cutoff'}
ROW_FIELDS={'session','mode','contract','cutoff','end','label_available_at','forecast_available_at',
    'feature_source_latest','forecast_available','state_probabilities','realized_state','state_certifiable',
    'training_latest_end','model_fit_cutoff','reason','source'}


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):
    with (ROOT/relative).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def time_text(value):return None if value is None else pd.Timestamp(value).isoformat()


def same_field(a,b,key):
    x,y=a.get(key),b.get(key)
    if key in TIME_FIELDS:x,y=time_text(x),time_text(y)
    assert x==y,('Immutable source/cap parity',a.get('session'),key)


def probability4(value):
    if value is None:return None
    p=np.asarray(value,dtype=float)
    assert p.shape==(4,) and np.isfinite(p).all() and (p>=0).all() and (p<=1).all()
    assert abs(float(p.sum())-1.)<1e-10
    return p.tolist()


def closed_history(rows,index,cutoff,window):
    return [r for r in rows[:index] if r['end']<=cutoff and r['training_valid']][-window:]


def physical_state(row):
    """Known physical extreme state does not require usable ATR/features.

    This reads existing outcome fields only; it does not change source target
    admission, training validity or forecast eligibility.
    """
    if row.get('hod') is None or row.get('lod') is None or row.get('observed') is None:return None
    try:
        observed=np.asarray(row['observed'],dtype=float)
        final=np.asarray([row['hod'],row['lod']],dtype=float)
    except (TypeError,ValueError):return None
    if observed.shape!=(2,) or not np.isfinite(observed).all() or not np.isfinite(final).all():return None
    high,low=observed;hod,lod=final;eps=1e-9
    if high<low-eps or hod<high-eps or lod>low+eps or hod<lod-eps:return None
    result=int(hod>high+eps)+2*int(lod<low-eps)
    atr=row.get('atr')
    if atr is not None and np.isfinite(atr) and atr>0:
        assert result==int(states(target_pairs([row]))[0]),('Raw/normalized state disagreement',row['session'])
    return result


def build_archive(feature_rows,columns,journals_by_width,sampler=None,min_train=60,train_window=504):
    """Pure deterministic assembly, allowing small test fixtures.

    Only min_train/train_window and model injection are exposed for fixtures.
    Main fixes the original60/504 settings and the actual2065/1551 scope.
    """
    assert min_train>=1 and train_window>=min_train
    rows=[]
    for source in feature_rows:
        assert source['session']<'2025-01-01','Final holdout is closed'
        if source['mode']!='midnight':continue
        r={**source,'features':dict(source['features'])}
        for k in ['cutoff','end','feature_source_latest']:
            if r.get(k) is not None:r[k]=pd.Timestamp(r[k])
        assert r['cutoff']<r['end']
        assert r.get('feature_source_latest') is None or r['feature_source_latest']<=r['cutoff']
        rows.append(r)
    sessions=[r['session'] for r in rows]
    assert sessions==sorted(set(sessions)),'Source session order/identity'
    assert all(rows[i]['cutoff']<rows[i+1]['cutoff'] for i in range(len(rows)-1))
    old_sessions=[r['session'] for r in rows if r['session']>='2019-01-01']
    assert set(journals_by_width)=={'W1','W2'}
    copies={}
    for wm,journal in journals_by_width.items():
        assert [r['session'] for r in journal]==old_sessions,('Reference scope',wm)
        copies[wm]={r['session']:r for r in journal}
    if sampler is None:sampler=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
    archive=[]
    counts={s:dict(rows=0,forecasts_available=0,forecasts_missing=0,labels_certifiable=0,
        labels_unknown=0,missing_forecast_with_certifiable_label=0,
        available_forecast_with_unknown_label=0) for s in ['generated_pre2019','immutable_022']}
    for i,r in enumerate(rows):
        generated=r['session']<'2019-01-01'
        source='generated_pre2019' if generated else 'immutable_022'
        h=closed_history(rows,i,r['cutoff'],train_window)
        p=None;meta={};reason=r.get('input_reason')
        ready=bool(r['valid'] and len(h)>=min_train)
        if generated:
            if ready:
                query=publication_query(r)
                assert not set(query)&{'hod','lod','future_hod','future_lod','training_valid','true_extension_state'}
                assert all(t['end']<=query['cutoff'] for t in h)
                _,_,p,meta=sampler.samples(h,query,min_train)
                p=probability4(p);assert p is not None
                reason=None
            elif r['valid']:reason='insufficient_training_history'
        else:
            a,b=copies['W1'][r['session']],copies['W2'][r['session']]
            for field in SOURCE_FIELDS:
                same_field(a,r,field);same_field(b,r,field)
            for field in ['state_probabilities',*COPY_METADATA]:same_field(a,b,field)
            p=probability4(a.get('state_probabilities'))
            meta={k:a.get(k) for k in COPY_METADATA}
            reason=a.get('reason')
            assert (p is not None)==ready,('Immutable forecast availability',r['session'])
        if p is not None:
            assert meta.get('training_latest_end') is not None
            assert pd.Timestamp(meta['training_latest_end'])<=r['cutoff']
            if meta.get('model_fit_cutoff') is not None:
                assert pd.Timestamp(meta['training_latest_end'])<=pd.Timestamp(meta['model_fit_cutoff'])<=r['cutoff']
        else:assert reason,('Missing forecast requires reason',r['session'])
        # Only now attach the closed-outcome label, independently of publication.
        label=physical_state(r)
        certifiable=label is not None
        row=dict(session=r['session'],mode='midnight',contract=r['contract'],cutoff=time_text(r['cutoff']),
            end=time_text(r['end']),label_available_at=time_text(r['end']),
            forecast_available_at=time_text(r['cutoff']),feature_source_latest=time_text(r.get('feature_source_latest')),
            forecast_available=p is not None,state_probabilities=p,realized_state=label,state_certifiable=certifiable,
            training_latest_end=time_text(meta.get('training_latest_end')),
            model_fit_cutoff=time_text(meta.get('model_fit_cutoff')),reason=reason,source=source)
        assert set(row)==ROW_FIELDS
        archive.append(row)
        c=counts[source];c['rows']+=1;c['forecasts_available']+=int(p is not None)
        c['forecasts_missing']+=int(p is None);c['labels_certifiable']+=int(certifiable)
        c['labels_unknown']+=int(not certifiable)
        c['missing_forecast_with_certifiable_label']+=int(p is None and certifiable)
        c['available_forecast_with_unknown_label']+=int(p is not None and not certifiable)
    return archive,dict(phase_counts=counts,reference_width_parity_rows={wm:len(old_sessions) for wm in copies},
        rows=len(archive),closed_training_fence_violations=0,feature_source_fence_violations=0,
        labels_attached_after_prediction=True,holdout_price_rows_read=0)


def immutable_json(relative,value):
    payload=(json.dumps(value,indent=2,allow_nan=False)+'\n').encode('utf-8')
    target=ROOT/relative
    if target.exists():assert target.read_bytes()==payload,('Immutable rebuild differs',relative)
    else:target.write_bytes(payload)


def main():
    # Phase A must be frozen before this entry point is invoked.
    features=read(INPUT);fm=read(FEATURE_MANIFEST);cfg=read(CONFIG);groups=read(GROUPS)
    assert sha(INPUT)==fm['output_sha256']=='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    assert cfg['train_window']==504 and cfg['min_train']==60 and cfg['holdout_start']=='2025-01-01'
    assert cfg['feature_sets']['deviations']==['base','market','external','path','liquidity','deviations']
    params=tree_model().get_params()
    assert all(params[k]==v for k,v in dict(n_estimators=128,max_depth=6,min_samples_leaf=20,
        max_features=.8,bootstrap=False,n_jobs=1,random_state=271828).items())
    columns=[k for group in cfg['feature_sets']['deviations'] for k in groups[group]]
    source_manifest=read(REFERENCE_MANIFEST)
    recorded={str(Path(item['file'])):item['sha256'] for item in source_manifest['journals']}
    for name in JOURNALS.values():assert sha(name)==recorded[str(Path(name))]
    assert sha(str(Path(fm['bar_cache'])))==fm['bar_cache_sha256']
    journals={wm:read(name) for wm,name in JOURNALS.items()}
    with threadpool_limits(limits=1):archive,audit=build_archive(features,columns,journals)
    assert len(features)==4130 and len(archive)==2065
    assert audit['reference_width_parity_rows']=={'W1':1551,'W2':1551}
    assert all('2017-01-01'<=r['session']<'2025-01-01' for r in archive)
    for row in archive:
        local=pd.Timestamp(row['cutoff']).tz_convert('America/New_York')
        assert local.hour==local.minute==local.second==local.microsecond==0
    immutable_json(ARCHIVE,archive)
    sources=[INPUT,FEATURE_MANIFEST,GROUPS,CONFIG,REFERENCE_MANIFEST,*JOURNALS.values(),*CODE_FILES,
        'docs/STATE_PROBABILITY_ARCHIVE_V40_PROTOCOL.md']
    manifest=dict(archive_version='v40',archive_file=ARCHIVE,archive_sha256=sha(ARCHIVE),
        source_files_sha256={name:sha(name) for name in sources},
        bar_provenance=dict(bar_cache=fm['bar_cache'],bar_cache_sha256=fm['bar_cache_sha256'],
            binary_hash_verified_without_price_row_decoding=True),
        feature_set='deviations',feature_columns=columns,min_train=60,train_window=504,
        generation_model=dict(kind='leaf_forest',trees=128,max_depth=6,min_leaf=20,max_features=.8,
            seed=271828,n_jobs=1,refit='monthly',generation_scope='2017-2018_only'),
        phase_b_copy_scope='2019-2024_immutable_022_no_refit',**audit,
        forecast_available_at_policy='nominal_cutoff_assumption_not_certified_receipt',
        label_available_at_policy='session_end_nominal_label_time_only_when_state_certifiable',
        receipt_times_certified=False,final_test_opened=False,raw_prices_in_archive=False,
        zones_generated=False,predictive_metrics_calculated=False,production_allowed=False,
        limitations=['Archive availability is not certified historical receipt',
            'Missing forecasts and uncertifiable labels are separate fields and counts',
            'Inherited calendar, ATR proxy, capture quality and external-vintage limitations remain',
            'Labels are outcomes available only after session end; never query inputs'])
    immutable_json(MANIFEST,manifest)
    print(json.dumps({k:manifest[k] for k in ['archive_version','archive_sha256','rows','phase_counts',
        'reference_width_parity_rows','receipt_times_certified','holdout_price_rows_read','predictive_metrics_calculated']},indent=2))


if __name__=='__main__':main()
