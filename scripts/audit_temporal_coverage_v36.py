"""Reconstruct frozen044 fits and independently check source design and forward.

The optimizer/refit implementation is shared with production. Support, scaling,
raw-price action rewards, forward computation, objective and rendering are
checked separately. No external performance/source validation is claimed.
"""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.run_extensions_v7 import publication_query
from src.models.temporal_coverage_v36 import TemporalCoverageRectangle
from src.models.distribution_forest_v15 import coverage_embedding

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-044'
CHANNELS=('close_z','range','rv','volume_share')
GRID=np.array([0,.0625,.125,.25,.5,.75,1.25,2.])
A,B=np.meshgrid(GRID,GRID,indexing='ij');A=A.ravel();B=B.ravel()
PERMUTATION=np.array([0,2,4,1,3,5])


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):return hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()


def source_sequence(row):
    return np.array([[row['features'].get(f'prefix_h{i}_{c}') for c in CHANNELS] for i in range(6)],dtype=float)


def manual_rewards(rows,wm):
    atr=np.array([r['atr'] for r in rows])[:,None];known=np.array([r['observed'] for r in rows])
    start=np.maximum(np.round((known[:,0,None]+atr*A)*4)/4,known[:,0,None])
    upper=np.minimum(np.round((known[:,1,None]-atr*B)*4)/4,known[:,1,None])
    caps=np.array([50. if wm=='W1' else 50.*r['anchor']/27000. for r in rows])
    span=(np.floor(caps*4)/4)[:,None]
    high=np.array([r['hod'] for r in rows])[:,None];low=np.array([r['lod'] for r in rows])[:,None]
    return ((start<=high)&(high<=start+span)&(upper-span<=low)&(low<=upper)).astype(float)


def manual_forward(theta,x):
    """Position/filter loops, then broadcasted head sum, no model forward helper."""
    assert np.asarray(theta).shape==(722,)
    conv=np.array(theta[:16]).reshape(2,2,4);bias=np.array(theta[16:18])
    head=np.array(theta[18:658]).reshape(10,64);intercept=np.array(theta[658:])
    hidden=np.empty((len(x),5,2))
    for position in range(5):
        for f in range(2):
            hidden[:,position,f]=np.tanh(np.sum(x[:,position:position+2,:]*conv[f],axis=(1,2))+bias[f])
    return np.sum(hidden.reshape(len(x),10)[:,:,None]*head[None,:,:],axis=1)+intercept


def manual_objective(theta,x,rewards):
    z=manual_forward(theta,x)
    penalty=5*(np.sum(np.array(theta[:16])**2)+np.sum(np.array(theta[18:658])**2))/len(x)
    return float(np.sum(np.logaddexp(0,z)-rewards*z)/len(x)+penalty)


def reconstruct_temporal_audit(cfg,feature_rows,journals,baseline_references,groups):
    assert cfg['experiment_id']==EXP and cfg['holdout_start']=='2025-01-01'
    assert cfg['width_models']==['W1','W2'] and cfg['train_window']==504
    rows=[]
    for source in feature_rows:
        assert source['session']<'2025-01-01'
        if source['mode']!='midnight':continue
        r=dict(source)
        for k in ['cutoff','end','feature_source_latest']:
            if r.get(k) is not None:r[k]=pd.Timestamp(r[k])
        assert r.get('feature_source_latest') is None or r['feature_source_latest']<=r['cutoff']
        rows.append(r)
    sessions=[r['session'] for r in rows if r['session']>=cfg['evaluation_start']]
    assert len(sessions)==1551
    lookup={}
    for key,journal in journals.items():
        assert [r['session'] for r in journal]==sessions
        lookup[key]={r['session']:r for r in journal}
    baseline={}
    for wm in ['W1','W2']:
        assert [r['session'] for r in baseline_references[wm]]==sessions
        baseline[wm]={r['session']:r for r in baseline_references[wm]}
        for p,b in zip(journals[('baseline',wm)],baseline_references[wm]):
            for k in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                assert p.get(k)==b.get(k),(wm,p['session'],k,'baseline022')
    columns=[c for g in cfg['feature_sets']['deviations'] for c in groups[g]]
    models={k:TemporalCoverageRectangle(columns,k) for k in ['chronological','permuted']}
    design={};fits=0;forecasts=0;active=0;fallback=0;max_score_error=0.;max_objective_error=0.
    statuses=Counter();fallbacks=Counter();nonconverged=0;converged=0;finite_fits=0;fit_iterations=[];argmax_roundoff_ties=0
    for i,r in enumerate(rows):
        if r['session']<cfg['evaluation_start']:continue
        h=[p for p in rows[:i] if p['training_valid'] and p['end']<=r['cutoff']][-cfg['train_window']:]
        ready=r['valid'] and len(h)>=cfg['min_train'];q=publication_query(r)
        for kind,model in models.items():
            for wm in ['W1','W2']:
                p=lookup[(kind,wm)][r['session']]
                assert (p['hod_zone'] is not None)==ready
                if not ready:continue
                prediction=model.forecast(h,q,wm);meta=prediction['metadata'];fit=model.fits[wm]
                key=(kind,wm)
                if key not in design or design[key][0]!=r['session'][:7]:
                    assert all(s['end']<=r['cutoff'] for s in h)
                    complete=[s for s in h if np.isfinite(source_sequence(s)).all()]
                    digest=hashlib.sha256(json.dumps([s['session'] for s in complete],separators=(',',':')).encode()).hexdigest()
                    assert fit['meta']['temporal_complete_training_sequences']==len(complete)
                    assert fit['meta']['temporal_training_sessions_sha256']==digest
                    raw=np.array([source_sequence(s) for s in complete])
                    if len(complete)>=180:
                        flat=raw.reshape(-1,4);median=np.median(flat,axis=0)
                        iqr=np.quantile(flat,.75,axis=0)-np.quantile(flat,.25,axis=0);scale=np.where(iqr>1e-6,iqr,1.)
                        assert np.array_equal(median,fit['median']) and np.array_equal(scale,fit['scale'])
                        assert fit['meta']['temporal_channel_median']==median.tolist()
                        assert fit['meta']['temporal_channel_scale']==scale.tolist()
                        x=(raw-median)/scale
                        if kind=='permuted':x=x[:,PERMUTATION,:]
                        reward=manual_rewards(complete,wm)
                        expected=coverage_embedding(complete)[:,0:64] if wm=='W1' else coverage_embedding(complete)[:,64:128]
                        assert np.array_equal(reward,expected)
                        if fit['theta'] is not None:
                            assert np.isfinite(fit['theta']).all() and fit['meta']['temporal_parameters_finite']
                            objective=manual_objective(fit['theta'],x,reward)
                            error=abs(objective-fit['meta']['temporal_optimizer_objective'])
                            assert error<1e-9;max_objective_error=max(max_objective_error,error)
                            finite_fits+=1
                    design[key]=(r['session'][:7],complete,digest)
                    fits+=1;statuses[str(fit['meta']['temporal_optimizer_status'])]+=1
                    fit_iterations.append(fit['meta']['temporal_optimizer_iterations'])
                    converged+=int(fit['meta']['temporal_optimizer_success'])
                    nonconverged+=int(fit['meta']['temporal_nonconverged_parameters_usable'])
                _,support,digest=design[key]
                assert p['temporal_training_sessions_sha256']==digest
                assert p['temporal_complete_training_sequences']==len(support)
                assert pd.Timestamp(p['temporal_fit_cutoff'])==fit['meta']['temporal_fit_cutoff']<=r['cutoff']
                latest=max((s['end'] for s in support),default=None)
                assert (p['temporal_fit_latest_end'] is None and latest is None) or pd.Timestamp(p['temporal_fit_latest_end'])==latest
                assert all(s['end']<=r['cutoff'] for s in support)
                complete_query=bool(np.isfinite(source_sequence(q)).all())
                assert p['temporal_query_complete']==complete_query
                expected_reason='incomplete_current_sequence' if not complete_query else fit['reason']
                if expected_reason is None:
                    x=((source_sequence(q)-fit['median'])/fit['scale'])[None,:,:]
                    if kind=='permuted':x=x[:,PERMUTATION,:]
                    scores=expit(manual_forward(fit['theta'],x)[0])
                    if not np.isfinite(scores).all():expected_reason='nonfinite_query_scores'
                assert p['temporal_fallback']==(expected_reason is not None)
                assert p['temporal_fallback_reason']==expected_reason
                for k in ['temporal_method','temporal_parameter_count','temporal_optimizer_success','temporal_optimizer_status',
                    'temporal_optimizer_iterations','temporal_optimizer_function_evaluations','temporal_parameters_finite',
                    'temporal_nonconverged_parameters_usable','temporal_is_density','temporal_score_is_calibrated']:
                    assert p[k]==meta[k]
                for k in ['temporal_optimizer_message','temporal_optimizer_error_type']:
                    assert p.get(k)==meta.get(k)
                if p.get('temporal_optimizer_objective') is None:
                    assert meta.get('temporal_optimizer_objective') is None
                else:
                    assert abs(p['temporal_optimizer_objective']-meta['temporal_optimizer_objective'])<1e-9
                for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    assert np.array_equal(p[k],prediction[k])
                if expected_reason is not None:
                    ref=baseline[wm][r['session']]
                    for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                        assert p[k]==ref[k],(kind,wm,r['session'],k,'fallback022')
                    fallback+=1;fallbacks[expected_reason]+=1
                else:
                    error=float(np.max(np.abs(scores-np.asarray(p['temporal_scores']))))
                    assert error<1e-10;max_score_error=max(max_score_error,error)
                    action=int(p['temporal_selected_action'])
                    assert action==meta['temporal_selected_action']==int(np.argmax(p['temporal_scores']))
                    assert scores[action]>=scores.max()-1e-10
                    argmax_roundoff_ties+=int(action!=int(np.argmax(scores)))
                    assert abs(p['temporal_selected_score']-scores[action])<1e-10
                    cap=50. if wm=='W1' else 50.*q['anchor']/27000.;span=np.floor(cap*4)/4
                    high=max(float(np.round((q['observed'][0]+A[action]*q['atr'])*4)/4),q['observed'][0])
                    low=min(float(np.round((q['observed'][1]-B[action]*q['atr'])*4)/4),q['observed'][1])
                    assert p['hod_zone']==[high,high+span] and p['lod_zone']==[low-span,low]
                    assert p['width_cap']==cap and p['state_probabilities'] is None and p['predictive_rectangle_mass'] is None
                    active+=1
                forecasts+=1
    assert forecasts==6180 and active+fallback==forecasts
    return dict(experiment_id=EXP,baseline022_controls_verified=2,temporal_forecasts_recomputed=forecasts,
        active_cnn_forecasts_verified=active,exact022_fallback_forecasts_verified=fallback,
        monthly_cap_specific_fits_recomputed=fits,finite_parameter_fits=finite_fits,
        optimizer_reported_success_fits=converged,optimizer_nonconverged_usable_fits=nonconverged,
        optimizer_status_counts=dict(statuses),fallback_reason_counts=dict(fallbacks),
        optimizer_iterations_min=min(fit_iterations),optimizer_iterations_max=max(fit_iterations),
        maximum_action_score_absolute_error=max_score_error,maximum_training_objective_absolute_error=max_objective_error,
        manual_forward_argmax_roundoff_ties=argmax_roundoff_ties,
        shared_frozen_fit_implementation=True,separate_support_scaling_rewards_forward_and_rendering=True,
        external_validation=False,holdout_price_rows_read=0,final_test_opened=False)


def main():
    # A completed frozen result is mandatory; never launch the runner here.
    run=read(f'results/{EXP}.json');cfg=read('configs/midnight_temporal_coverage_v36.json')
    assert run['config']==cfg
    journals={(kind,wm):read(f'data/processed/{EXP}_midnight_temporal_{kind}__deviations_{wm}_journal.json')
        for kind in ['baseline','chronological','permuted'] for wm in ['W1','W2']}
    baseline={wm:read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    with threadpool_limits(limits=1):
        audit=reconstruct_temporal_audit(cfg,read(cfg['feature_input']),journals,baseline,read(cfg['feature_groups_file']))
    audit.update(freeze=run['code_commit'],feature_input_sha256=sha(cfg['feature_input']),
        completed_experiment_sha256=sha(f'results/{EXP}.json'))
    output=ROOT/f'results/{EXP}_TEMPORAL_VERIFICATION.json'
    if output.exists():assert json.loads(output.read_text())==audit,'Immutable temporal verification differs'
    else:output.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
