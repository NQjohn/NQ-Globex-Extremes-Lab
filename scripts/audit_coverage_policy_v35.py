"""Post-score reconstruction of frozen043 policy fits and private journals.

Refitting shares production fit code; independent checks reconstruct raw-price
rewards, proposals, node objectives, leaf frequencies and query routes. This
is not an external statistical or source/feed validation.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.run_extensions_v7 import publication_query
from src.models.coverage_policy_v35 import CoveragePolicyRectangle
from src.models.distribution_forest_v15 import coverage_embedding
from src.models.indicator_research import matrix,impute
from src.prediction.zones import width

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-043'
GRID=np.array([0,.0625,.125,.25,.5,.75,1.25,2.])
A,B=np.meshgrid(GRID,GRID,indexing='ij');A=A.ravel();B=B.ravel()


def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8'))


def sha(relative):return hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()


def manual_rewards(rows,wm):
    """Same finite actions, constructed directly from closed source prices."""
    atr=np.array([r['atr'] for r in rows])[:,None]
    known=np.array([r['observed'] for r in rows])
    highs=np.array([r['hod'] for r in rows])[:,None]
    lows=np.array([r['lod'] for r in rows])[:,None]
    start=np.maximum(np.round((known[:,0,None]+atr*A)*4)/4,known[:,0,None])
    upper=np.minimum(np.round((known[:,1,None]-atr*B)*4)/4,known[:,1,None])
    caps=np.array([50. if wm=='W1' else 50.*r['anchor']/27000. for r in rows])
    span=(np.floor(caps*4)/4)[:,None]
    return ((start<=highs)&(highs<=start+span)&(upper-span<=lows)&(lows<=upper)).astype(float)


def independent_proposals(x,tree_index,path):
    seed=int.from_bytes(hashlib.sha256(f'271828|{tree_index}|{path}'.encode()).digest()[:8],'little')
    rng=np.random.default_rng(seed)
    features=np.sort(rng.choice(x.shape[1],max(1,int(.8*x.shape[1])),replace=False))
    u=rng.random(len(features))
    lo=x[:,features].min(axis=0);hi=x[:,features].max(axis=0)
    thresholds=lo+(hi-lo)*u
    keep=hi>lo
    return features[keep],thresholds[keep]


def verify_tree(tree,x,rewards,criterion,tree_index,path='',depth=0):
    """Recheck all proposals/objectives and leaf data, independently of fit_tree."""
    assert tree['samples']==len(x)
    should_leaf=depth>=6 or len(x)<40
    chosen=None
    if not should_leaf:
        features,thresholds=independent_proposals(x,tree_index,path)
        if len(features):
            left=x[:,features]<=thresholds
            nleft=left.sum(axis=0)
            keep=(nleft>=20)&(len(x)-nleft>=20)
            if keep.any():
                features=features[keep];thresholds=thresholds[keep]
                left=left[:,keep];nleft=nleft[keep]
                total=rewards.sum(axis=0);ls=left.T.astype(float)@rewards;rs=total-ls
                if criterion=='decision':gains=ls.max(axis=1)+rs.max(axis=1)-total.max()
                else:
                    assert criterion=='l2'
                    gains=np.sum(ls**2,axis=1)/nleft+np.sum(rs**2,axis=1)/(len(x)-nleft)-np.sum(total**2)/len(x)
                j=int(np.argmax(gains))
                if gains[j]>0:chosen=(int(features[j]),float(thresholds[j]),float(gains[j]),left[:,j])
    if chosen is None:
        assert 'feature' not in tree
        assert np.array_equal(tree['scores'],rewards.mean(axis=0))
        return 1,1
    feature,threshold,gain,mask=chosen
    assert tree['feature']==feature and tree['threshold']==threshold
    assert abs(tree['gain']-gain)<1e-9
    assert mask.sum()>=20 and (~mask).sum()>=20
    a,b=verify_tree(tree['left'],x[mask],rewards[mask],criterion,tree_index,path+'L',depth+1)
    c,d=verify_tree(tree['right'],x[~mask],rewards[~mask],criterion,tree_index,path+'R',depth+1)
    return 1+a+c,b+d


def route_scores(trees,q,fallback):
    if not trees:return fallback
    outputs=[]
    for tree in trees:
        node=tree
        while 'feature' in node:
            node=node['left'] if q[node['feature']]<=node['threshold'] else node['right']
        outputs.append(node['scores'])
    return np.sum(outputs,axis=0)/len(outputs)


def reconstruct_policy_audit(cfg,feature_rows,journals,baseline_references,groups):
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
    for wm in ['W1','W2']:
        assert [r['session'] for r in baseline_references[wm]]==sessions
        for p,b in zip(journals[('baseline',wm)],baseline_references[wm]):
            for k in ['hod_zone','lod_zone','width_cap','state_probabilities','state_climatology','predictive_rectangle_mass']:
                assert p.get(k)==b.get(k),(wm,p['session'],k,'baseline022')
    columns=[c for g in cfg['feature_sets']['deviations'] for c in groups[g]]
    models={k:CoveragePolicyRectangle(columns,k) for k in ['l2','decision']}
    month_support={};fits=0;nodes=0;leaves=0;trees=0;forecasts=0;max_error=0.;reward_rows=0
    for i,r in enumerate(rows):
        if r['session']<cfg['evaluation_start']:continue
        h=[p for p in rows[:i] if p['training_valid'] and p['end']<=r['cutoff']][-cfg['train_window']:]
        ready=r['valid'] and len(h)>=cfg['min_train']
        q=publication_query(r)
        for criterion,model in models.items():
            for wm in ['W1','W2']:
                p=lookup[(criterion,wm)][r['session']]
                assert (p['hod_zone'] is not None)==ready
                if not ready:continue
                scores,meta=model.scores(h,q,wm);fitted=model.models[wm]
                key=(criterion,wm)
                if key not in month_support or month_support[key][0]!=r['session'][:7]:
                    assert all(s['end']<=r['cutoff'] for s in h)
                    reward=manual_rewards(h,wm)
                    embedding=coverage_embedding(h)[:,0:64 if wm=='W1' else 128]
                    if wm=='W2':embedding=embedding[:,64:128]
                    assert np.array_equal(reward,embedding)
                    assert np.array_equal(reward.mean(axis=0),fitted['fallback_scores'])
                    fitx=impute(matrix(h,columns),fitted['median'])
                    with threadpool_limits(limits=1):
                        counts=[verify_tree(t,fitx,reward,criterion,j) for j,t in enumerate(fitted['trees'])]
                    nn=sum(a for a,b in counts);nl=sum(b for a,b in counts)
                    assert nn==meta['coverage_policy_total_nodes'] and nl==meta['coverage_policy_total_leaves']
                    assert len(fitted['trees'])==meta['coverage_policy_tree_count']==(0 if len(h)<180 else 128)
                    digest=hashlib.sha256(json.dumps([s['session'] for s in h],separators=(',',':')).encode()).hexdigest()
                    month_support[key]=(r['session'][:7],list(h),digest)
                    fits+=1;nodes+=nn;leaves+=nl;trees+=len(fitted['trees']);reward_rows+=len(h)
                _,support,digest=month_support[key]
                assert meta['coverage_policy_training_sessions_sha256']==digest==p['coverage_policy_training_sessions_sha256']
                assert p['training_samples']==len(support) and pd.Timestamp(p['training_latest_end'])==max(s['end'] for s in support)
                assert pd.Timestamp(p['model_fit_cutoff'])==meta['model_fit_cutoff']<=r['cutoff']
                assert all(s['end']<=r['cutoff'] for s in support)
                route=impute(matrix([q],columns),fitted['median'])[0]
                rebuilt=route_scores(fitted['trees'],route,fitted['fallback_scores'])
                assert np.allclose(scores,rebuilt,rtol=0,atol=1e-12)
                error=float(np.max(np.abs(np.asarray(p['coverage_policy_scores'])-rebuilt)))
                assert error<1e-12;max_error=max(max_error,error)
                action=int(np.argmax(rebuilt))
                assert p['coverage_policy_selected_action']==action
                assert abs(p['coverage_policy_selected_score']-rebuilt[action])<1e-12
                cap=50. if wm=='W1' else 50.*q['anchor']/27000.;span=np.floor(cap*4)/4
                h0=max(float(np.round((q['observed'][0]+A[action]*q['atr'])*4)/4),q['observed'][0])
                l1=min(float(np.round((q['observed'][1]-B[action]*q['atr'])*4)/4),q['observed'][1])
                assert p['hod_zone']==[h0,h0+span] and p['lod_zone']==[l1-span,l1]
                assert p['width_cap']==cap==width(wm,q['anchor'])
                assert p['predictive_rectangle_mass'] is None and p['state_probabilities'] is None
                for k in ['coverage_policy_criterion','coverage_policy_tree_count','coverage_policy_total_nodes',
                    'coverage_policy_total_leaves','coverage_policy_actions','fallback']:
                    assert p[k]==meta[k]
                assert p['coverage_policy_score_is_calibrated'] is False and p['coverage_policy_is_density'] is False
                forecasts+=1
    assert forecasts==6180
    return dict(experiment_id=EXP,baseline022_controls_verified=2,
        policy_forecasts_recomputed=forecasts,monthly_cap_specific_fits_recomputed=fits,
        trees_with_all_proposals_objectives_and_leaf_frequencies_verified=trees,
        nodes_verified=nodes,leaves_verified=leaves,closed_training_reward_rows_recomputed=reward_rows,
        maximum_action_score_absolute_error=max_error,shared_frozen_fit_implementation=True,
        separate_reward_tree_objective_and_route_reconstruction=True,
        external_validation=False,holdout_price_rows_read=0,final_test_opened=False)


def main():
    # A completed run is mandatory; this script never launches experiments.
    run=read(f'results/{EXP}.json');cfg=read('configs/midnight_coverage_policy_v35.json')
    assert run['config']==cfg
    journals={(kind,wm):read(f'data/processed/{EXP}_midnight_policy_{kind}__deviations_{wm}_journal.json')
        for kind in ['baseline','l2','decision'] for wm in ['W1','W2']}
    baseline={wm:read(f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json') for wm in ['W1','W2']}
    audit=reconstruct_policy_audit(cfg,read(cfg['feature_input']),journals,baseline,read(cfg['feature_groups_file']))
    audit.update(freeze=run['code_commit'],feature_input_sha256=sha(cfg['feature_input']),
        completed_experiment_sha256=sha(f'results/{EXP}.json'))
    output=ROOT/f'results/{EXP}_POLICY_VERIFICATION.json'
    if output.exists():assert json.loads(output.read_text())==audit,'Immutable policy verification differs'
    else:output.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
