"""Post048 shared-backbone replay and independent state/mass audit.

Only one original MonthlyDistribution is replayed. New calibrator optimization
shares frozen fit code; its selection, softmax, objective/gradient, projection,
weights and CDF are checked separately. Zone selection reuses frozen Scott.
No old2019-2024archive probabilities are refitted to rebuild their cache.
"""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtr
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.run_extensions_v7 import publication_query
from src.models.extension_distributions import MonthlyDistribution
from src.models.state_calibration_v40 import StateCalibrationDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-048'


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):return hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()


def preflight(cfg):
    """Source/hash checks only; no model fit or predictive score calculation."""
    assert sha(cfg['state_probability_archive'])==cfg['state_probability_archive_sha256']
    assert sha(cfg['state_probability_archive_manifest'])==cfg['state_probability_archive_manifest_sha256']
    manifest=read(cfg['state_probability_archive_manifest']);archive=read(cfg['state_probability_archive'])
    assert manifest['archive_sha256']==cfg['state_probability_archive_sha256'] and len(archive)==manifest['rows']==2065
    for filename,digest in manifest['source_files_sha256'].items():assert sha(filename)==digest
    assert manifest['holdout_price_rows_read']==0 and manifest['final_test_opened'] is False
    assert manifest['receipt_times_certified'] is False and manifest['predictive_metrics_calculated'] is False
    by_session={r['session']:r for r in archive};assert len(by_session)==2065
    assert all(r['mode']=='midnight' and r['session']<'2025-01-01' for r in archive)
    for wm in ['W1','W2']:
        reference=read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')
        assert len(reference)==1551
        for r in reference:
            a=by_session[r['session']]
            assert a['source']=='immutable_022'
            assert a['state_probabilities']==r['state_probabilities']
            assert a['forecast_available']==(r['hod_zone'] is not None)
    return archive,manifest


def closed_rows(archive,cutoff):
    result=[]
    for r in sorted(archive,key=lambda r:(r['session'],r['cutoff'])):
        if pd.Timestamp(r['end'])>cutoff or pd.Timestamp(r['label_available_at'])>cutoff:continue
        if not r['forecast_available']:continue
        publication=pd.Timestamp(r['cutoff'])
        assert pd.Timestamp(r['forecast_available_at'])<=publication
        for key in ['feature_source_latest','training_latest_end','model_fit_cutoff']:
            assert r.get(key) is None or pd.Timestamp(r[key])<=publication
        if not r['state_certifiable'] or r['realized_state'] is None:continue
        assert r['realized_state'] in (0,1,2,3)
        p=np.array(r['state_probabilities']);assert p.shape==(4,) and np.isfinite(p).all() and (p>=0).all()
        assert abs(p.sum()-1)<1e-9
        result.append(r)
    return result[-252:]


def manual_softmax(p,beta,kind):
    probabilities=np.atleast_2d(np.asarray(p));lp=np.log(np.maximum(probabilities,1e-12))
    x=np.ones((len(lp),1)) if kind=='bias' else np.column_stack([np.ones(len(lp)),lp])
    z=lp.copy();z[:,:3]+=x@np.asarray(beta).reshape(x.shape[1],3)
    maximum=z.max(axis=1,keepdims=True);exponent=np.exp(z-maximum)
    return exponent/exponent.sum(axis=1,keepdims=True),x,z


def manual_loss_gradient(beta,p,truth,kind):
    q,x,z=manual_softmax(p,beta,kind);n=len(p);truth=np.array(truth,dtype=int)
    maximum=z.max(axis=1);normalizer=maximum+np.log(np.exp(z-maximum[:,None]).sum(axis=1))
    value=(np.sum(normalizer-z[np.arange(n),truth])+5*np.sum(np.asarray(beta)**2))/n
    error=q.copy();error[np.arange(n),truth]-=1
    gradient=(x.T@error[:,:3]+10*np.asarray(beta).reshape(x.shape[1],3))/n
    return float(value),gradient.ravel()


def manual_reweight(y,w,q):
    state=(y[:,0]>1e-9).astype(int)+2*(y[:,1]>1e-9).astype(int)
    p=np.array([w[state==s].sum() for s in range(4)])
    supported=p>0;removed=float(np.asarray(q)[~supported].sum())
    projected=np.where(supported,q,0.)
    if projected.sum()<=0:return np.array(w).copy(),p,p.copy(),supported,removed,True
    projected=projected/projected.sum();weights=np.zeros(len(w))
    for s in range(4):
        mask=state==s
        if p[s]>0:weights[mask]=w[mask]/p[s]*projected[s]
    weights/=weights.sum()
    for s in range(4):
        mask=state==s
        if p[s]>0 and projected[s]>0:
            assert np.allclose(weights[mask]/weights[mask].sum(),w[mask]/p[s],rtol=0,atol=1e-12)
    return weights,p,projected,supported,removed,False


def manual_mass(y,w,current,row,wm):
    neff=1/np.sum(w*w);mean=np.sum(y*w[:,None],axis=0)
    bandwidth=np.maximum(np.sqrt(np.sum(w[:,None]*(y-mean)**2,axis=0))*neff**(-1/6),.25/current['atr'])
    cap=50. if wm=='W1' else 50.*current['anchor']/27000.;span=np.floor(cap*4)/4/current['atr']
    start=np.array([row['hod_zone'][0]-current['observed'][0],current['observed'][1]-row['lod_zone'][1]])/current['atr']
    marginal=(ndtr((start+span-y)/bandwidth)-ndtr((start-y)/bandwidth))/np.maximum(ndtr(y/bandwidth),1e-15)
    marginal=np.clip(np.where(y<=1e-9,(start<=1e-9)&(start+span>=0),marginal),0,1)
    return float(np.sum(w*marginal[:,0]*marginal[:,1])),bandwidth,float(neff)


class FixedSupport:
    def samples(self,*args):return self.payload


def state_metrics(probabilities,truth):
    p=np.array(probabilities);y=np.array(truth,dtype=int);one=np.eye(4)[y]
    assert len(y)==1528
    return dict(known_sessions=len(y),brier_multiclass=float(np.mean(np.sum((p-one)**2,axis=1))),
        log_loss=float(-np.mean(np.log(np.maximum(p[np.arange(len(y)),y],1e-12)))))


def reconstruct_state_audit(cfg,source,archive,journals,reference,groups):
    assert cfg['experiment_id']==EXP and cfg['train_window']==504 and cfg['holdout_start']=='2025-01-01'
    rows=[]
    for original in source:
        assert original['session']<'2025-01-01'
        if original['mode']!='midnight':continue
        r=dict(original)
        for k in ['cutoff','end','feature_source_latest']:
            if r.get(k) is not None:r[k]=pd.Timestamp(r[k])
        assert r.get('feature_source_latest') is None or r['feature_source_latest']<=r['cutoff']
        rows.append(r)
    sessions=[r['session'] for r in rows if r['session']>=cfg['evaluation_start']];assert len(sessions)==1551
    lookup={key:{p['session']:p for p in journal} for key,journal in journals.items()}
    for journal in journals.values():assert [p['session'] for p in journal]==sessions
    refs={wm:{p['session']:p for p in reference[wm]} for wm in ['W1','W2']}
    for wm in ['W1','W2']:
        assert [p['session'] for p in reference[wm]]==sessions
        for p,b in zip(journals[('baseline',wm)],reference[wm]):
            for k in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                assert p.get(k)==b.get(k)
    archive_map={a['session']:a for a in archive}
    columns=[c for g in cfg['feature_sets']['deviations'] for c in groups[g]]
    base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
    calibrators={k:StateCalibrationDistribution([],k,archive_path=cfg['state_probability_archive']) for k in ['bias','matrix']}
    for calibrator in calibrators.values():calibrator.base=FixedSupport()
    placers={k:SmoothRectangle([],'scott') for k in ['baseline','bias','matrix']}
    for placer in placers.values():placer.model=FixedSupport()
    fits=set();forecasts=0;base_queries=0;base_zones=0;max_mass_error=0.;max_gradient_error=0.;max_objective_error=0.
    statuses=Counter();fallbacks=Counter();weight_digest=hashlib.sha256();projection_removed={k:[] for k in calibrators}
    diagnostics={k:dict(raw=[],unprojected=[],projected=[],truth=[],unsupported=0) for k in calibrators}
    unsupported_hits=Counter();unsupported_total=Counter()
    for i,r in enumerate(rows):
        if r['session']<cfg['evaluation_start']:continue
        h=[p for p in rows[:i] if p['training_valid'] and p['end']<=r['cutoff']][-cfg['train_window']:]
        ready=r['valid'] and len(h)>=cfg['min_train'];q=publication_query(r)
        for kind in ['baseline','bias','matrix']:
            for wm in ['W1','W2']:assert (lookup[(kind,wm)][r['session']]['hod_zone'] is not None)==ready
        if not ready:continue
        y,w,p,bm=base.samples(h,q);before_y=y.copy();before_w=w.copy();base_queries+=1;weight_digest.update(w.tobytes())
        assert np.array_equal(p,archive_map[r['session']]['state_probabilities'])
        placers['baseline'].model.payload=(y,w,p,bm)
        for wm in ['W1','W2']:
            output=placers['baseline'].forecast(h,q,wm);record=refs[wm][r['session']]
            for key in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
                assert np.array_equal(output[key],record[key])
            base_zones+=1
        for kind,calibrator in calibrators.items():
            fit=calibrator.fit_calibrator(q);meta=fit['meta'];key=(kind,r['session'][:7])
            if key not in fits:
                training=closed_rows(archive,r['cutoff']);digest=hashlib.sha256(json.dumps([t['session'] for t in training],separators=(',',':')).encode()).hexdigest()
                assert len(training)==meta['state_calibration_samples']
                assert digest==meta['state_calibration_sessions_sha256']
                assert meta['state_calibration_latest_end']==max((pd.Timestamp(t['end']) for t in training),default=None)
                if fit['beta'] is not None:
                    pp=np.array([t['state_probabilities'] for t in training]);truth=np.array([t['realized_state'] for t in training])
                    value,g=manual_loss_gradient(fit['beta'],pp,truth,kind)
                    error=abs(value-meta['state_calibration_optimizer_objective']);assert error<1e-10
                    max_objective_error=max(max_objective_error,error)
                    error=abs(float(np.max(np.abs(g)))-meta['state_calibration_gradient_inf_norm']);assert error<1e-10
                    max_gradient_error=max(max_gradient_error,error)
                statuses[f'{kind}/{meta["state_calibration_optimizer_status"]}']+=1;fits.add(key)
            requested=p.copy() if fit['reason'] is not None else manual_softmax(p,fit['beta'],kind)[0][0]
            ww,raw,projected,supported,removed,projection_failed=manual_reweight(y,w,requested)
            assert np.allclose(raw,p,rtol=0,atol=1e-14)
            reason=fit['reason'] or ('no_supported_calibrated_mass' if projection_failed else None)
            if reason is not None:ww=w.copy();projected=p.copy();fallbacks[f'{kind}/{reason}']+=1
            prob=np.bincount((y[:,0]>1e-9).astype(int)+2*(y[:,1]>1e-9).astype(int),weights=ww,minlength=4)
            # Reuse the frozen transform with the already shared backbone,
            # avoiding duplicate forests and preserving exact selection arithmetic.
            calibrator.base.payload=(y,w,p,bm)
            exact_y,exact_weights,exact_probabilities,exact_meta=calibrator.samples(h,q)
            assert np.array_equal(exact_y,y)
            assert np.allclose(exact_weights,ww,rtol=0,atol=1e-12)
            assert np.allclose(exact_probabilities,prob,rtol=0,atol=1e-12)
            prob=exact_probabilities
            projected_rows=[];projection_removed[kind].append(removed)
            placers[kind].model.payload=(y,exact_weights,prob,bm)
            for wm in ['W1','W2']:
                record=lookup[(kind,wm)][r['session']];projected_rows.append(record['state_probabilities'])
                assert record['state_calibration_kind']==kind and record['state_archive_sha256']==cfg['state_probability_archive_sha256']
                for field in ['state_calibration_parameter_count','state_calibration_samples','state_calibration_sessions_sha256',
                    'state_calibration_optimizer_success','state_calibration_optimizer_status','state_calibration_optimizer_iterations',
                    'state_calibration_optimizer_function_evaluations','state_calibration_parameters_finite',
                    'state_calibration_nonconverged_parameters_usable','state_calibration_forecast_receipts_certified']:
                    assert record[field]==meta[field]
                assert pd.Timestamp(record['state_calibration_fit_cutoff'])==meta['state_calibration_fit_cutoff']<=r['cutoff']
                assert (record['state_calibration_latest_end'] is None and meta['state_calibration_latest_end'] is None) or pd.Timestamp(record['state_calibration_latest_end'])==meta['state_calibration_latest_end']
                for field in ['state_calibration_optimizer_message','state_calibration_optimizer_error_type']:
                    assert record.get(field)==meta.get(field)
                for field in ['state_calibration_optimizer_objective','state_calibration_gradient_inf_norm']:
                    if record.get(field) is None:assert meta.get(field) is None
                    else:assert abs(record[field]-meta[field])<1e-10
                assert record['state_calibration_fallback']==(reason is not None) and record['state_calibration_fallback_reason']==reason
                assert np.array_equal(record['state_calibration_supported_states'],supported)
                for field,value in [('state_calibration_base_probabilities',p),('state_calibration_unprojected_probabilities',requested),
                    ('state_calibration_projected_probabilities',projected),('state_probabilities',prob)]:
                    assert np.allclose(record[field],value,rtol=0,atol=1e-12)
                assert abs(record['state_calibration_removed_mass']-removed)<1e-12
                if fit['beta'] is None:assert record['state_calibration_beta'] is None
                else:assert np.allclose(record['state_calibration_beta'],fit['beta'],rtol=0,atol=1e-12)
                output=placers[kind].forecast(h,q,wm)
                for field in ['hod_zone','lod_zone','width_cap']:
                    assert np.array_equal(output[field],record[field])
                mass,bw,neff=manual_mass(y,exact_weights,q,record,wm)
                assert np.allclose(record['kernel_bandwidth_atr'],bw,rtol=0,atol=1e-12)
                assert abs(record['effective_support']-neff)<1e-9
                error=abs(record['predictive_rectangle_mass']-mass);assert error<1e-12
                max_mass_error=max(max_mass_error,error)
                if reason is not None:
                    for field in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass']:
                        assert record[field]==refs[wm][r['session']][field]
                forecasts+=1
            assert projected_rows[0]==projected_rows[1]
            # AFTER prediction only: realized diagnostics never enter fitting.
            if r['hod'] is not None and r['lod'] is not None:
                truth=int((r['hod']-r['observed'][0])/r['atr']>1e-9)+2*int((r['observed'][1]-r['lod'])/r['atr']>1e-9)
                diagnostic=diagnostics[kind]
                for name,value in [('raw',p),('unprojected',requested),('projected',prob)]:diagnostic[name].append(value.copy())
                diagnostic['truth'].append(truth);diagnostic['unsupported']+=int(not supported[truth])
                if not supported[truth]:
                    for wm in ['W1','W2']:
                        record=lookup[(kind,wm)][r['session']];unsupported_total[f'{kind}/{wm}']+=1
                        hit=record['hod_zone'][0]<=r['hod']<=record['hod_zone'][1] and record['lod_zone'][0]<=r['lod']<=record['lod_zone'][1]
                        unsupported_hits[f'{kind}/{wm}']+=int(hit)
            assert np.array_equal(y,before_y) and np.array_equal(w,before_w)
    assert forecasts==6180 and base_queries==1545 and base_zones==3090 and len(fits)==144
    metric_report={kind:{name:state_metrics(d[name],d['truth']) for name in ['raw','unprojected','projected']} for kind,d in diagnostics.items()}
    return dict(experiment_id=EXP,baseline022_controls_verified=2,new_state_forecasts_recomputed=forecasts,
        original_backbone_queries_shared=base_queries,baseline_zones_replayed=base_zones,monthly_shared_cap_calibration_fits_recomputed=len(fits),
        original_y_and_weights_immutable_snapshots_verified=base_queries,base_weight_snapshot_sequence_sha256=weight_digest.hexdigest(),
        optimizer_status_counts=dict(statuses),fallback_query_counts=dict(fallbacks),
        maximum_training_objective_absolute_error=max_objective_error,maximum_gradient_norm_absolute_error=max_gradient_error,
        maximum_selected_rectangle_CDF_mass_absolute_error=max_mass_error,
        state_metrics_on_known_sessions=metric_report,
        removed_probability_mass={k:dict(mean=float(np.mean(v)),max=float(np.max(v))) for k,v in projection_removed.items()},
        realized_state_unsupported_known_sessions={k:d['unsupported'] for k,d in diagnostics.items()},
        unsupported_realized_state_publications_by_cap=dict(unsupported_total),
        joint_covered_despite_unsupported_realized_state_by_cap=dict(unsupported_hits),
        unsupported_state_does_not_imply_zone_failure=True,
        calibration_fit_implementation_shared=True,Scott_zone_selection_implementation_shared=True,
        exact_weight_transform_shared_for_zone_roundoff_replay=True,
        independent_closed_selection_softmax_objective_gradient_projection_weights_bandwidth_CDF=True,
        source_archive_2019_2024_probabilities_refitted=False,external_validation=False,
        joint_coverage_denominator=1551,state_metric_known_denominator=1528,holdout_price_rows_read=0,final_test_opened=False)


def main():
    run=read(f'results/{EXP}.json');cfg=read('configs/midnight_state_calibration_v40.json');assert run['config']==cfg
    archive,manifest=preflight(cfg)
    journals={(kind,wm):read(f'data/processed/{EXP}_midnight_state_{kind}__deviations_{wm}_journal.json')
        for kind in ['baseline','bias','matrix'] for wm in ['W1','W2']}
    reference={wm:read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    with threadpool_limits(limits=1):
        audit=reconstruct_state_audit(cfg,read(cfg['feature_input']),archive,journals,reference,read(cfg['feature_groups_file']))
    audit.update(freeze=run['code_commit'],feature_input_sha256=sha(cfg['feature_input']),
        archive_sha256=cfg['state_probability_archive_sha256'],archive_manifest_sha256=cfg['state_probability_archive_manifest_sha256'],
        completed_experiment_sha256=sha(f'results/{EXP}.json'))
    output=ROOT/f'results/{EXP}_STATE_VERIFICATION.json'
    if output.exists():assert json.loads(output.read_text())==audit,'Immutable state verification differs'
    else:output.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
