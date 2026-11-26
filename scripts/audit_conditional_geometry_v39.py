"""Post047 replay with independent physical design and728 forward checks.

New728fitting is shared production code; no old045/046CNN is refitted. Separate
geometry, scaling, price-label rewards, forward/objective and rendering checks
are not external statistical/feed validation.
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
from src.models.conditional_geometry_v39 import ConditionalGeometryRectangle as PhysicalContextRectangle
from src.models.temporal_coverage_v36 import initial_parameters
from src.models.distribution_forest_v15 import coverage_embedding
from scripts.audit_temporal_coverage_v36 import (source_sequence,manual_rewards,A,B,
    manual_forward as old_manual_forward)

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-047';REFERENCE='EXP-20261125-045'


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):return hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()


def manual_geometry(rows,wm):
    h=np.array([r['observed'][0] for r in rows]);l=np.array([r['observed'][1] for r in rows])
    a=np.array([r['anchor'] for r in rows]);atr=np.array([r['atr'] for r in rows])
    assert np.isfinite(np.r_[h,l,a,atr]).all() and (atr>0).all() and ((l<=a)&(a<=h)).all()
    caps=np.full(len(rows),50.) if wm=='W1' else 50.*a/27000.
    return np.column_stack([np.floor(caps*4)/4,h-a,a-l])/atr[:,None]


def manual_shift(theta,skip):
    return np.sum(np.asarray(skip)[:,:,None]*np.array(theta[722:]).reshape(1,3,2),axis=1)


def manual_hidden(theta,x,skip):
    assert np.asarray(theta).shape==(728,)
    conv=np.array(theta[:16]).reshape(2,2,4);bias=np.array(theta[16:18])
    shift=manual_shift(theta,skip)
    hidden=np.empty((len(x),5,2))
    for position in range(5):
        for f in range(2):
            hidden[:,position,f]=np.tanh(np.sum(x[:,position:position+2,:]*conv[f],axis=(1,2))+bias[f]+shift[:,f])
    return hidden


def manual_forward(theta,x,skip):
    hidden=manual_hidden(theta,x,skip)
    head=np.array(theta[18:658]).reshape(10,64);intercept=np.array(theta[658:722])
    return np.sum(hidden.reshape(len(x),10)[:,:,None]*head[None,:,:],axis=1)+intercept


def manual_objective(theta,x,skip,rewards):
    z=manual_forward(theta,x,skip)
    penalty=5*(np.sum(np.array(theta[:16])**2)+np.sum(np.array(theta[18:658])**2)+np.sum(np.array(theta[722:])**2))/len(x)
    return float(np.sum(np.logaddexp(0,z)-rewards*z)/len(x)+penalty)


def reconstruct_conditional_audit(cfg,source,journals,baseline_references,old_chronological,groups):
    assert cfg['experiment_id']==EXP and cfg['holdout_start']=='2025-01-01'
    assert cfg['width_models']==['W1','W2'] and cfg['train_window']==504
    rows=[]
    for original in source:
        assert original['session']<'2025-01-01'
        if original['mode']!='midnight':continue
        r=dict(original)
        for k in ['cutoff','end','feature_source_latest']:
            if r.get(k) is not None:r[k]=pd.Timestamp(r[k])
        assert r.get('feature_source_latest') is None or r['feature_source_latest']<=r['cutoff']
        rows.append(r)
    sessions=[r['session'] for r in rows if r['session']>=cfg['evaluation_start']]
    assert len(sessions)==1551
    lookup={}
    for key,journal in journals.items():
        assert [p['session'] for p in journal]==sessions
        lookup[key]={p['session']:p for p in journal}
    baseline={};old={}
    for wm in ['W1','W2']:
        assert [p['session'] for p in baseline_references[wm]]==sessions
        assert [p['session'] for p in old_chronological[wm]]==sessions
        baseline[wm]={p['session']:p for p in baseline_references[wm]}
        old[wm]={p['session']:p for p in old_chronological[wm]}
        for p,b in zip(journals[('baseline',wm)],baseline_references[wm]):
            for k in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                assert p.get(k)==b.get(k),(wm,p['session'],k,'baseline022')
    columns=[c for g in cfg['feature_sets']['deviations'] for c in groups[g]]
    models={k:PhysicalContextRectangle(columns,k) for k in ['blank','physical']}
    design={};matched={};fits=0;matched_pairs=0;blank_zeros=0;forecasts=0;active=0;fallback=0
    max_score_error=0.;max_objective_error=0.;max_initial_core_error=0.;argmax_roundoff_ties=0
    statuses=Counter();fallbacks=Counter();finite=0;success=0;nonconverged=0;iterations=[];initials=[]
    saturation=Counter();hidden_counts=Counter();max_shift_error=0.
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
                    support=[s for s in h if np.isfinite(source_sequence(s)).all()]
                    digest=hashlib.sha256(json.dumps([s['session'] for s in support],separators=(',',':')).encode()).hexdigest()
                    assert fit['meta']['temporal_complete_training_sequences']==len(support)
                    assert fit['meta']['temporal_training_sessions_sha256']==digest
                    raw=np.array([source_sequence(s) for s in support])
                    if len(support)>=180:
                        flat=raw.reshape(-1,4);median=np.median(flat,axis=0)
                        iqr=np.quantile(flat,.75,axis=0)-np.quantile(flat,.25,axis=0);scale=np.where(iqr>1e-6,iqr,1.)
                        values=manual_geometry(support,wm);sm=np.median(values,axis=0)
                        si=np.quantile(values,.75,axis=0)-np.quantile(values,.25,axis=0);ss=np.where(si>1e-6,si,1.)
                        for name,value in [('median',median),('scale',scale),('skip_median',sm),('skip_scale',ss)]:
                            assert np.array_equal(value,fit[name])
                        assert meta['physical_context_skip_median']==sm.tolist() and meta['physical_context_skip_scale']==ss.tolist()
                        x=(raw-median)/scale;skip=np.zeros_like(values) if kind=='blank' else (values-sm)/ss
                        rewards=manual_rewards(support,wm)
                        expected=coverage_embedding(support)[:,:64] if wm=='W1' else coverage_embedding(support)[:,64:]
                        assert np.array_equal(rewards,expected)
                        prior_init=initial_parameters(rewards);theta0=np.r_[prior_init,np.zeros(6)]
                        initial_error=float(np.max(np.abs(manual_forward(theta0,x,skip)-old_manual_forward(prior_init,x))))
                        assert initial_error<1e-12;max_initial_core_error=max(max_initial_core_error,initial_error)
                        initials.append(manual_objective(theta0,x,skip,rewards))
                        if fit['theta'] is not None:
                            assert np.isfinite(fit['theta']).all() and meta['temporal_parameters_finite']
                            objective=manual_objective(fit['theta'],x,skip,rewards)
                            error=abs(objective-meta['temporal_optimizer_objective'])
                            assert error<1e-9;max_objective_error=max(max_objective_error,error);finite+=1
                            activations=manual_hidden(fit['theta'],x,skip)
                            saturation[kind]+=int(np.sum(np.abs(activations)>.99));hidden_counts[kind]+=activations.size
                            if kind=='blank':
                                assert np.array_equal(fit['theta'][722:],np.zeros(6));blank_zeros+=1
                        pair_key=(wm,r['session'][:7])
                        pair_design=(digest,median.tolist(),scale.tolist(),sm.tolist(),ss.tolist(),theta0.tolist())
                        if kind=='blank':matched[pair_key]=pair_design
                        else:
                            assert matched[pair_key]==pair_design;matched_pairs+=1
                    design[key]=(r['session'][:7],support,digest)
                    fits+=1;statuses[f'{kind}/{wm}/{meta["temporal_optimizer_status"]}']+=1
                    success+=int(meta['temporal_optimizer_success']);nonconverged+=int(meta['temporal_nonconverged_parameters_usable'])
                    iterations.append(meta['temporal_optimizer_iterations'])
                _,support,digest=design[key]
                assert p['temporal_training_sessions_sha256']==digest and p['temporal_complete_training_sequences']==len(support)
                assert pd.Timestamp(p['temporal_fit_cutoff'])==fit['meta']['temporal_fit_cutoff']<=r['cutoff']
                assert all(s['end']<=r['cutoff'] for s in support)
                old_row=old[wm][r['session']]
                for k in ['temporal_training_sessions_sha256','temporal_complete_training_sequences','temporal_fit_cutoff',
                    'temporal_fit_latest_end','temporal_channel_median','temporal_channel_scale']:
                    assert p.get(k)==old_row.get(k),(kind,wm,r['session'],k,'immutable045support')
                complete=bool(np.isfinite(source_sequence(q)).all());reason='incomplete_current_sequence' if not complete else fit['reason']
                if reason is None:
                    x=((source_sequence(q)-fit['median'])/fit['scale'])[None,:,:]
                    values=manual_geometry([q],wm)
                    skip=np.zeros_like(values) if kind=='blank' else (values-fit['skip_median'])/fit['skip_scale']
                    assert np.array_equal(np.asarray(p['physical_context_query_skip']),skip[0])
                    shift=manual_shift(fit['theta'],skip)[0]
                    error=float(np.max(np.abs(shift-np.asarray(p['conditional_shift']))))
                    assert error<1e-12;max_shift_error=max(max_shift_error,error)
                    if kind=='blank':assert np.array_equal(shift,np.zeros(2))
                    scores=expit(manual_forward(fit['theta'],x,skip)[0])
                    if not np.isfinite(scores).all():reason='nonfinite_query_scores'
                assert p['temporal_fallback']==(reason is not None) and p['temporal_fallback_reason']==reason
                for k in ['physical_context_mode','physical_context_fields','physical_context_extra_weights_initialized_zero',
                    'conditional_context_mode','conditional_extra_weights','conditional_bias_is_multiplicative_gate',
                    'temporal_method','temporal_parameter_count','temporal_optimizer_budget','temporal_query_complete',
                    'temporal_optimizer_success','temporal_optimizer_status','temporal_optimizer_iterations',
                    'temporal_optimizer_function_evaluations','temporal_parameters_finite',
                    'temporal_nonconverged_parameters_usable','temporal_is_density','temporal_score_is_calibrated']:
                    assert p[k]==meta[k]
                for k in ['temporal_optimizer_message','temporal_optimizer_error_type']:
                    assert p.get(k)==meta.get(k)
                if p.get('conditional_shift') is None:assert meta.get('conditional_shift') is None
                else:assert np.allclose(p['conditional_shift'],meta['conditional_shift'],rtol=0,atol=1e-12)
                if p.get('temporal_optimizer_objective') is None:assert meta.get('temporal_optimizer_objective') is None
                else:assert abs(p['temporal_optimizer_objective']-meta['temporal_optimizer_objective'])<1e-9
                for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                    assert np.array_equal(p[k],prediction[k])
                if reason is not None:
                    for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                        assert p[k]==baseline[wm][r['session']][k]
                    fallback+=1;fallbacks[reason]+=1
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
                    assert p['width_cap']==cap
                    assert p['state_probabilities'] is None and p['predictive_rectangle_mass'] is None
                    active+=1
                forecasts+=1
    assert forecasts==6180 and active+fallback==forecasts and fits==288 and matched_pairs==144
    return dict(experiment_id=EXP,baseline022_controls_verified=2,conditional_forecasts_recomputed=forecasts,
        active_cnn_forecasts_verified=active,exact022_fallback_forecasts_verified=fallback,
        monthly_cap_specific_fits_recomputed=fits,matched_blank_physical_support_scaler_initialization_pairs=matched_pairs,
        blank_parameter_fits_with_zero_G_verified=blank_zeros,
        finite_parameter_fits=finite,optimizer_reported_success_fits=success,
        optimizer_nonconverged_usable_fits=nonconverged,optimizer_status_counts=dict(statuses),fallback_reason_counts=dict(fallbacks),
        optimizer_iterations_min=min(iterations),optimizer_iterations_max=max(iterations),
        maximum_action_score_absolute_error=max_score_error,maximum_training_objective_absolute_error=max_objective_error,
        maximum_722_initial_logit_core_absolute_error=max_initial_core_error,manual_forward_argmax_roundoff_ties=argmax_roundoff_ties,
        maximum_conditional_shift_absolute_error=max_shift_error,
        training_hidden_activation_counts=dict(hidden_counts),training_abs_tanh_above_099_counts=dict(saturation),
        training_abs_tanh_above_099_rates={k:saturation[k]/n for k,n in hidden_counts.items()},
        saturation_is_training_numerical_diagnostic_not_trading_metric=True,
        reconstructed_new_initial_objectives=len(initials),old_initial_objective_observed=False,
        reference045_models_refitted=0,shared_frozen_fit_implementation=True,
        separate_geometry_scaling_rewards_forward_objective_rendering=True,
        external_validation=False,holdout_price_rows_read=0,final_test_opened=False)


def compare_additive_support(journals,additive):
    checked=0;fits=set()
    for kind in ['blank','physical']:
        for wm in ['W1','W2']:
            a=journals[(kind,wm)];b=additive[(kind,wm)]
            assert [p['session'] for p in a]==[p['session'] for p in b]
            for p,q in zip(a,b):
                assert (p['hod_zone'] is None)==(q['hod_zone'] is None)
                if p['hod_zone'] is None:continue
                for k in ['temporal_training_sessions_sha256','temporal_complete_training_sequences',
                    'temporal_fit_cutoff','temporal_fit_latest_end','temporal_channel_median','temporal_channel_scale',
                    'physical_context_fields','physical_context_skip_median','physical_context_skip_scale']:
                    assert p.get(k)==q.get(k),(kind,wm,p['session'],k,'immutable046design')
                fits.add((kind,wm,p['temporal_fit_cutoff']));checked+=1
    assert checked==6180 and len(fits)==288
    return dict(reference046_models_refitted=0,immutable046_design_publications_verified=checked,
        immutable046_design_monthly_fits_verified=len(fits),comparison_to914_is_multifactorial=True)


def main():
    run=read(f'results/{EXP}.json');cfg=read('configs/midnight_conditional_geometry_v39.json')
    assert run['config']==cfg and sha(f'results/{REFERENCE}.json')==cfg['reference_experiment_sha256']
    assert sha(f'results/{cfg["additive_reference_experiment"]}.json')==cfg['additive_reference_experiment_sha256']
    for filename,digest in cfg['frozen_source_sha256'].items():assert sha(filename)==digest
    assert sha(cfg['physical_context_input_audit'])==cfg['physical_context_input_audit_sha256']
    input_audit=read(cfg['physical_context_input_audit']);source=read(cfg['feature_input'])
    assert sha(cfg['feature_input'])==input_audit['feature_input_sha256']
    assert str(Path(input_audit['feature_input'])).replace('\\','/')==str(Path(cfg['feature_input'])).replace('\\','/')
    assert all(r['session']<'2025-01-01' for r in source)
    midnight=[r for r in source if r['mode']=='midnight'];valid=[r for r in midnight if r['valid']]
    assert len(midnight)==input_audit['midnight_snapshots']==2065
    assert len(valid)==input_audit['valid_midnight_conditional_rows']==2041
    assert sum(r['session']>=cfg['evaluation_start'] for r in valid)==input_audit['eligible_valid_geometry_rows']==1545
    vectors=0;scalars=0
    for wm in ['W1','W2']:
        values=manual_geometry(valid,wm)
        assert np.isfinite(values).all() and (values>=0).all()
        vectors+=len(values);scalars+=values.size
    assert vectors==input_audit['geometry_vectors_checked']==4082
    assert scalars==input_audit['geometry_scalar_values_checked']==12246
    assert input_audit['source_rows_at_or_after2025']==input_audit['invalid_geometry_rows']==0
    journals={(kind,wm):read(f'data/processed/{EXP}_midnight_conditional_{kind}__deviations_{wm}_journal.json')
        for kind in ['baseline','blank','physical'] for wm in ['W1','W2']}
    baseline={wm:read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    old={wm:read(f'data/processed/{REFERENCE}_midnight_budget_chronological__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    additive={(kind,wm):read(f'data/processed/{cfg["additive_reference_experiment"]}_midnight_geometry_{kind}__deviations_{wm}_journal.json')
        for kind in ['blank','physical'] for wm in ['W1','W2']}
    with threadpool_limits(limits=1):
        audit=reconstruct_conditional_audit(cfg,source,journals,baseline,old,read(cfg['feature_groups_file']))
        audit.update(compare_additive_support(journals,additive))
    audit.update(freeze=run['code_commit'],feature_input_sha256=sha(cfg['feature_input']),
        source_physical_geometry_vectors_recomputed=vectors,source_physical_geometry_scalars_recomputed=scalars,
        completed_experiment_sha256=sha(f'results/{EXP}.json'),immutable_reference_experiment_sha256=sha(f'results/{REFERENCE}.json'))
    output=ROOT/f'results/{EXP}_CONDITIONAL_VERIFICATION.json'
    if output.exists():assert json.loads(output.read_text())==audit,'Immutable physical verification differs'
    else:output.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
