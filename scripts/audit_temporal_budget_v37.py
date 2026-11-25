"""Replay only new2000 fits, with independent v36 audit helpers and old journals.

The replay below is a bounded copy of the frozen044 reconstruction procedure
using the v37 model alias. No original200 optimizer is called. New fitting is
shared production code, not external validation. Old initial loss was not logged.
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
from src.models.temporal_budget_v37 import TemporalBudgetRectangle as TemporalCoverageRectangle
from src.models.temporal_coverage_v36 import initial_parameters
from src.models.distribution_forest_v15 import coverage_embedding
from scripts.audit_temporal_coverage_v36 import (source_sequence,manual_rewards,manual_forward,
    manual_objective,A,B,PERMUTATION)

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-045';REFERENCE='EXP-20261125-044'


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):return hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()


def quantiles(values):
    return dict(zip(['min','q25','median','q75','max'],np.quantile(values,[0,.25,.5,.75,1]).tolist()))


def compare_old_journals(cfg,source,new,old):
    """Pair recorded fits/publications without ever refitting the200 controls."""
    rows=[dict(r) for r in source if r['mode']=='midnight']
    for r in rows:
        assert r['session']<'2025-01-01'
        for k in ['cutoff','end']:
            r[k]=pd.Timestamp(r[k])
    index={r['session']:i for i,r in enumerate(rows)}
    seen=set();natural_fits=0;natural_publications=0;paired=0
    losses=[];iterations=[];evaluations=[];initials=[];counts=Counter();statuses=Counter();finite=0
    for kind in ['chronological','permuted']:
        for wm in ['W1','W2']:
            assert [r['session'] for r in new[(kind,wm)]]==[r['session'] for r in old[(kind,wm)]]
            for p,b in zip(new[(kind,wm)],old[(kind,wm)]):
                assert (p['hod_zone'] is None)==(b['hod_zone'] is None)
                if p['hod_zone'] is None:continue
                paired+=1
                for k in ['temporal_complete_training_sequences','temporal_training_sessions_sha256',
                    'temporal_channel_median','temporal_channel_scale','temporal_fit_cutoff','temporal_fit_latest_end',
                    'temporal_parameter_count','temporal_query_complete']:
                    assert p.get(k)==b.get(k),(kind,wm,p['session'],k)
                assert p['temporal_optimizer_budget']==2000
                assert p['temporal_budget_source_v36_sha256']==cfg['frozen_source_v36_sha256']
                if b['temporal_optimizer_success']:
                    # Natural control: no new200 refit, use only recorded values.
                    for k in ['temporal_optimizer_iterations','temporal_optimizer_function_evaluations',
                        'temporal_optimizer_status','temporal_optimizer_success','temporal_selected_action',
                        'hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:
                        assert p.get(k)==b.get(k),(kind,wm,p['session'],k,'natural200success')
                    assert np.allclose(p['temporal_scores'],b['temporal_scores'],rtol=0,atol=1e-12)
                    assert abs(p['temporal_optimizer_objective']-b['temporal_optimizer_objective'])<1e-12
                    natural_publications+=1
                key=(kind,wm,p['temporal_fit_cutoff'])
                if key in seen:continue
                seen.add(key)
                natural_fits+=int(b['temporal_optimizer_success'])
                old_loss=b['temporal_optimizer_objective'];new_loss=p['temporal_optimizer_objective']
                if old_loss is not None and new_loss is not None:
                    delta=new_loss-old_loss;tol=1e-9*(1+abs(old_loss));losses.append(delta)
                    counts['decreased' if delta < -tol else 'increased' if delta>tol else 'within_tolerance']+=1
                else:counts['unavailable']+=1
                finite+=int(p['temporal_parameters_finite'])
                statuses[str(p['temporal_optimizer_status'])]+=1
                iterations.append(p['temporal_optimizer_iterations']-b['temporal_optimizer_iterations'])
                evaluations.append(p['temporal_optimizer_function_evaluations']-b['temporal_optimizer_function_evaluations'])
                i=index[p['session']];r=rows[i]
                h=[s for s in rows[:i] if s['training_valid'] and s['end']<=r['cutoff']][-cfg['train_window']:]
                support=[s for s in h if np.isfinite(source_sequence(s)).all()]
                x=np.array([source_sequence(s) for s in support])
                x=(x-np.asarray(p['temporal_channel_median']))/np.asarray(p['temporal_channel_scale'])
                if kind=='permuted':x=x[:,PERMUTATION,:]
                reward=manual_rewards(support,wm)
                # Reconstructed NEW initialization, not an observed old loss.
                initials.append(manual_objective(initial_parameters(reward),x,reward))
    assert paired==6180 and len(seen)==288 and natural_fits==121
    assert sum(counts.values())==288
    return dict(reference_experiment=REFERENCE,reference200_models_refitted=0,
        paired_custom_publications=paired,paired_monthly_fits=len(seen),
        natural_old_reported_success_fits_verified=natural_fits,
        natural_old_reported_success_publications_verified=natural_publications,
        new_finite_parameter_fits=finite,new_optimizer_status_counts=dict(statuses),
        loss_delta_counts=dict(counts),loss_delta_quantiles=quantiles(losses) if losses else None,
        loss_delta_roundoff_tolerance='1e-9*(1+abs(recorded200objective))',
        iteration_delta_quantiles=quantiles(iterations),function_evaluation_delta_quantiles=quantiles(evaluations),
        new_initial_objective_quantiles=quantiles(initials),new_initial_objectives_reconstructed=len(initials),
        old_initial_objective_observed=False,initialization_functions_unchanged_by_source_sha256=True,
        coverage_improvement_guaranteed=False,global_optimum_certified=False)


def reconstruct_budget_replay(cfg,feature_rows,journals,baseline_references,groups):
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
    # Completed045 required; this audit never launches predictive experiments.
    run=read(f'results/{EXP}.json');cfg=read('configs/midnight_temporal_budget_v37.json')
    assert run['config']==cfg
    assert sha('src/models/temporal_coverage_v36.py')==cfg['frozen_source_v36_sha256']
    assert sha(f'results/{REFERENCE}.json')==cfg['reference_experiment_sha256']
    assert sha(cfg['optimizer_diagnostic'])==cfg['optimizer_diagnostic_sha256']
    journals={(kind,wm):read(f'data/processed/{EXP}_midnight_budget_{kind}__deviations_{wm}_journal.json')
        for kind in ['baseline','chronological','permuted'] for wm in ['W1','W2']}
    old={(kind,wm):read(f'data/processed/{REFERENCE}_midnight_temporal_{kind}__deviations_{wm}_journal.json')
        for kind in ['chronological','permuted'] for wm in ['W1','W2']}
    baseline={wm:read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    source=read(cfg['feature_input'])
    with threadpool_limits(limits=1):
        audit=reconstruct_budget_replay(cfg,source,journals,baseline,read(cfg['feature_groups_file']))
        comparison=compare_old_journals(cfg,source,journals,old)
    audit.update(comparison,freeze=run['code_commit'],feature_input_sha256=sha(cfg['feature_input']),
        frozen_source_v36_sha256=sha('src/models/temporal_coverage_v36.py'),
        completed_experiment_sha256=sha(f'results/{EXP}.json'),
        immutable_reference_experiment_sha256=sha(f'results/{REFERENCE}.json'))
    output=ROOT/f'results/{EXP}_BUDGET_VERIFICATION.json'
    if output.exists():assert json.loads(output.read_text())==audit,'Immutable budget verification differs'
    else:output.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
