"""Reconstruct closed future support, projection and CDF masses after frozen042.

Only aggregates are written. The learned sampler supplies learned weights;
support chronology, source-label identities, projection and CDF calculations
are reconstructed separately. This is not an external data/feed validation.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtr
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.run_extensions_v7 import publication_query
from src.models.extension_distributions import MonthlyDistribution
from src.models.future_transport_v34 import FutureTransportDistribution
from src.models.indicator_research import matrix,median_values,impute
from src.prediction.zones import width

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-042'


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):return hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()


def support_hash(rows):
    return hashlib.sha256(json.dumps([r['session'] for r in rows],separators=(',',':')).encode()).hexdigest()


def independent_neighbor_support(history,current,columns,min_train):
    raw=matrix(history,columns);median=median_values(raw)
    x=impute(raw,median);q=impute(matrix([current],columns),median)[0]
    spread=np.maximum(np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0),1e-6)
    spread[x.shape[1]//2:]=1.
    ids=np.argsort(np.sum(((x-q)/spread)**2,axis=1),kind='stable')[:max(min_train,int(np.ceil(len(history)/4)))]
    return [history[i] for i in ids]


def independent_projection(support,current):
    """Rebuild from source future labels, without the model's mapping helpers."""
    anchors=np.array([r['anchor'] for r in support]);scales=np.array([r['atr'] for r in support])
    highs=np.array([r['future_hod'] for r in support]);lows=np.array([r['future_lod'] for r in support])
    known=np.array([r['observed'] for r in support])
    assert np.isfinite(np.r_[anchors,scales,highs,lows,known.ravel()]).all()
    assert (scales>0).all() and (highs>=lows).all()
    assert ((known[:,1]<=anchors)&(anchors<=known[:,0])).all()
    assert np.array_equal(np.maximum(known[:,0],highs),np.array([r['hod'] for r in support]))
    assert np.array_equal(np.minimum(known[:,1],lows),np.array([r['lod'] for r in support]))
    excursions=np.maximum(np.column_stack([highs-anchors,anchors-lows]),0)/scales[:,None]
    barriers=np.array([current['observed'][0]-current['anchor'],current['anchor']-current['observed'][1]])/current['atr']
    assert (barriers>=0).all()
    return np.maximum(excursions-barriers,0)


def independent_mass(y,w,current,row):
    neff=1/np.sum(w*w);center=np.sum(y*w[:,None],axis=0)
    std=np.sqrt(np.sum(w[:,None]*(y-center)**2,axis=0))
    bandwidth=np.maximum(std*neff**(-1/6),.25/current['atr'])
    span=np.floor(width(row['width_model'],current['anchor'])*4)/4/current['atr']
    start=np.array([row['hod_zone'][0]-current['observed'][0],current['observed'][1]-row['lod_zone'][1]])/current['atr']
    assert (start>=-1e-9).all()
    marginal=(ndtr((start+span-y)/bandwidth)-ndtr((start-y)/bandwidth))/np.maximum(ndtr(y/bandwidth),1e-15)
    marginal=np.clip(np.where(y<=1e-9,(start<=1e-9)&(start+span>=0),marginal),0,1)
    return float(np.sum(w*marginal[:,0]*marginal[:,1])),bandwidth,float(neff)


def reconstruct_support_audit(cfg,feature_rows,journals,baseline_references,groups):
    """No files written; journals[(kind,cap)] contain completed042 rows."""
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
    columns=[c for g in cfg['feature_sets']['deviations'] for c in groups[g]]
    source_index={r['session']:i for i,r in enumerate(rows)}
    expected_sessions=[r['session'] for r in rows if r['session']>=cfg['evaluation_start']]
    assert len(expected_sessions)==1551
    lookup={}
    for key,journal in journals.items():
        assert [p['session'] for p in journal]==expected_sessions
        lookup[key]={p['session']:p for p in journal}
    baseline_controls=0
    for wm in cfg['width_models']:
        a=journals[('baseline',wm)];b=baseline_references[wm]
        assert [r['session'] for r in a]==expected_sessions==[r['session'] for r in b]
        for p,q in zip(a,b):
            for key in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                assert p.get(key)==q.get(key),(wm,p['session'],key,'baseline022')
        baseline_controls+=1
    original=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
    learned=FutureTransportDistribution(columns,'learned')
    monthly_support=None;month=None;forecasts=0;transport_weight_queries=0;fits=0
    max_projection_error=0.;max_mass_error=0.;fallback_queries=0
    per_kind={'transport':0,'learned':0}
    for sid in expected_sessions:
        i=source_index[sid];r=rows[i];q=publication_query(r)
        h=[p for p in rows[:i] if p['training_valid'] and p['end']<=r['cutoff']][-cfg['train_window']:]
        ready=r['valid'] and len(h)>=cfg['min_train']
        for kind in ['transport','learned']:
            for wm in cfg['width_models']:
                p=lookup[(kind,wm)][sid]
                assert (p['hod_zone'] is not None)==ready
        if not ready:continue
        assert all(p['end']<=q['cutoff'] for p in h)
        _,ow,_,om=original.samples(h,q,cfg['min_train'])
        if len(h)<180:
            support=independent_neighbor_support(h,q,columns,cfg['min_train'])
            assert np.array_equal(ow,np.full(len(support),1/len(support)))
            fallback_queries+=1
        else:
            if month!=sid[:7]:
                monthly_support=list(h);month=sid[:7];fits+=1
            support=monthly_support
            query=impute(matrix([q],columns),original.median)
            matching=original.leaves==original.forest.apply(query)[0]
            independent_weights=(matching/matching.sum(axis=0)).mean(axis=1)
            independent_weights/=independent_weights.sum()
            assert np.array_equal(ow,independent_weights)
        assert all(p['end']<=q['cutoff'] for p in support)
        y=independent_projection(support,q)
        ly,lw,lp,lm=learned.samples(h,q,cfg['min_train'])
        assert learned.support_sessions==[p['session'] for p in support]
        error=float(np.max(np.abs(ly-y)));max_projection_error=max(max_projection_error,error)
        assert error<1e-12
        expected_hash=support_hash(support)
        for kind,w,m in [('transport',ow,om),('learned',lw,lm)]:
            state=(y[:,0]>1e-9).astype(int)+2*(y[:,1]>1e-9).astype(int)
            prob=np.bincount(state,weights=w,minlength=4)
            if kind=='learned':assert np.allclose(lp,prob,rtol=0,atol=1e-12)
            for wm in cfg['width_models']:
                p=lookup[(kind,wm)][sid]
                assert p['future_transport']==kind and p['future_labels_from_closed_sessions_only'] is True
                assert p['future_support_count']==len(support) and p['future_support_sessions_sha256']==expected_hash
                assert bool(p['fallback'])==(len(h)<180)
                assert p['future_partition_target']==('log1p_future_excursions' if kind=='learned' else 'log1p_original_extensions')
                assert pd.Timestamp(p['training_latest_end'])==m['training_latest_end']
                assert (p.get('model_fit_cutoff') is None and m.get('model_fit_cutoff') is None) or pd.Timestamp(p['model_fit_cutoff'])==m['model_fit_cutoff']
                assert np.allclose(p['state_probabilities'],prob,rtol=0,atol=1e-12)
                mass,bw,neff=independent_mass(y,w,q,{**p,'width_model':wm})
                assert np.allclose(p['kernel_bandwidth_atr'],bw,rtol=0,atol=1e-12)
                assert abs(p['effective_support']-neff)<1e-9
                mass_error=abs(p['predictive_rectangle_mass']-mass);max_mass_error=max(max_mass_error,mass_error)
                assert mass_error<1e-12
                forecasts+=1;per_kind[kind]+=1
            if kind=='transport':transport_weight_queries+=1
    assert forecasts==6180 and per_kind=={'transport':3090,'learned':3090}
    return dict(experiment_id=EXP,baseline022_controls_verified=baseline_controls,
        future_support_and_mass_forecasts_recomputed=forecasts,forecasts_by_kind=per_kind,
        transport_original_weight_queries_verified=transport_weight_queries,
        monthly_support_fits_per_model=fits,fallback_queries=fallback_queries,
        maximum_projection_absolute_error=max_projection_error,maximum_mass_absolute_error=max_mass_error,
        independent_support_projection_and_cdf_reconstruction=True,
        learned_weights_reused_from_frozen_sampler=True,external_validation=False,
        holdout_price_rows_read=0,final_test_opened=False)


def main():
    # A completed frozen result is mandatory. Never launch the runner here.
    run=read(f'results/{EXP}.json');cfg=read('configs/midnight_future_transport_v34.json')
    assert run['config']==cfg
    source=read(cfg['feature_input']);target_audit=read('data/manifests/future_target_audit_v34.json')
    assert str(Path(target_audit['feature_input'])).replace('\\','/')==str(Path(cfg['feature_input'])).replace('\\','/')
    assert sha(cfg['feature_input'])==target_audit['feature_input_sha256']
    midnight=[r for r in source if r['mode']=='midnight']
    closed=[r for r in midnight if r['training_valid']]
    assert all(r['session']<'2025-01-01' for r in source)
    assert len(midnight)==target_audit['midnight_snapshots']==2065
    assert len(closed)==target_audit['closed_training_valid_labels']==2019
    identity_error=0.
    for r in closed:
        rebuilt=independent_projection([r],r)[0]
        original=np.array([r['hod']-r['observed'][0],r['observed'][1]-r['lod']])/r['atr']
        identity_error=max(identity_error,float(np.max(np.abs(rebuilt-original))))
    assert abs(identity_error-target_audit['future_to_full_identity_max_error'])<1e-15
    assert target_audit['final_test_rows_read']==0
    journals={(kind,wm):read(f'data/processed/{EXP}_midnight_future_{kind}__deviations_{wm}_journal.json')
        for kind in ['baseline','transport','learned'] for wm in ['W1','W2']}
    baseline={wm:read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    audit=reconstruct_support_audit(cfg,source,journals,baseline,read(cfg['feature_groups_file']))
    audit.update(freeze=run['code_commit'],feature_input_sha256=sha(cfg['feature_input']),
        completed_experiment_sha256=sha(f'results/{EXP}.json'),
        closed_future_target_identities_recomputed=len(closed),
        future_to_full_identity_max_error=identity_error)
    output=ROOT/f'results/{EXP}_SUPPORT_VERIFICATION.json'
    if output.exists():assert json.loads(output.read_text())==audit,'Immutable support verification differs'
    else:output.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
