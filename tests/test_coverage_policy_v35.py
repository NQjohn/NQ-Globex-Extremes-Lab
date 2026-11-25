import copy
import numpy as np
import pandas as pd
import pytest
from src.models.coverage_policy_v35 import (split_gains,candidates,fit_tree,tree_scores,
    CoveragePolicyRectangle,action_zones,ACTIONS,TREES,MIN_LEAF,DEPTH)
from src.models.distribution_forest_v15 import coverage_embedding
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_honest_density_v11 import sample_rows


def test_split_gains_match_manual_objectives():
    left=np.array([[5,2],[3,4]],float);counts=np.array([6,5]);total=np.array([8,6],float)
    a=split_gains(left,counts,total,10,'decision')
    b=split_gains(left,counts,total,10,'l2')
    assert np.array_equal(a,[1,1])
    for i in range(2):
        right=total-left[i]
        expected=sum(left[i]**2)/counts[i]+sum(right**2)/(10-counts[i])-sum(total**2)/10
        assert b[i]==pytest.approx(expected)
    with pytest.raises(ValueError):split_gains(left,counts,total,10,'invalid')


def test_path_candidates_are_stable_and_criterion_independent():
    x=np.arange(200,dtype=float).reshape(40,5)
    f,t=candidates(x,12,'LR');np.random.seed(92);np.random.random(100)
    ff,tt=candidates(x.copy(),12,'LR')
    assert np.array_equal(f,ff) and np.array_equal(t,tt)
    assert len(f)==int(.8*x.shape[1]) and np.all(np.diff(f)>0)
    assert np.all(t>=x[:,f].min(axis=0)) and np.all(t<x[:,f].max(axis=0))
    assert not np.array_equal(t,candidates(x,12,'RL')[1])


def test_decision_ignores_variance_that_cannot_improve_best_action():
    x=np.r_[np.zeros(40),np.ones(40)][:,None]
    rewards=np.column_stack([np.ones(80),x[:,0]])
    l2=fit_tree(x,rewards,'l2',0);decision=fit_tree(x,rewards,'decision',0)
    assert 'feature' in l2 and 'feature' not in decision
    assert l2['left']['samples']>=MIN_LEAF and l2['right']['samples']>=MIN_LEAF
    assert np.array_equal(tree_scores(decision,[0]),[1,.5])
    # Exact zero gains stop, as do depth and sample-count admissibility.
    assert 'feature' not in fit_tree(x[:39],rewards[:39],'l2',0)
    assert 'feature' not in fit_tree(x,rewards,'l2',0,depth=DEPTH)


def test_action_menu_matches_v15_rewards_with_each_rows_cap_and_ticks():
    h,_=sample_rows();reward=coverage_embedding(h)
    assert ACTIONS.shape==(64,2) and np.array_equal(ACTIONS[0],[0,0])
    for i,r in enumerate(h[:4]):
        for wi,wm in enumerate(['W1','W2']):
            for a in range(64):
                hz,lz,cap=action_zones(r,wm,a)
                success=hz[0]<=r['hod']<=hz[1] and lz[0]<=r['lod']<=lz[1]
                assert reward[i,wi*64+a]==success
                assert hz[1]-hz[0]<=cap and lz[1]-lz[0]<=cap


@pytest.mark.parametrize('criterion',['l2','decision'])
def test_direct_scores_label_poison_causality_cache_and_width(criterion):
    h,q=sample_rows();original=copy.deepcopy(h);model=CoveragePolicyRectangle(['x'],criterion)
    a,meta=model.scores(h,q,'W1')
    poison={**q,'hod':-1e20,'lod':1e20,'future_hod':1e30,'future_lod':-1e30,'training_valid':False,'true_extension_state':99}
    b,other=model.scores(h,poison,'W1')
    assert np.array_equal(a,b) and h==original
    assert meta['coverage_policy_tree_count']==TREES and np.all((a>=0)&(a<=1))
    for wm in ['W1','W2']:
        result=model.forecast(h,q,wm)
        scores,_=model.scores(h,q,wm)
        selected=int(np.argmax(scores));hz,lz,cap=action_zones(q,wm,selected)
        assert result['hod_zone']==hz and result['lod_zone']==lz
        assert result['metadata']['coverage_policy_selected_action']==selected
        assert result['predictive_rectangle_mass'] is None and result['state_probabilities'] is None
        for lo,hi in [hz,lz]:assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
    old=model.models['W1']
    later={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1)}
    model.scores(h[1:],later,'W1');assert model.models['W1'] is old
    with pytest.raises(ValueError,match='Future'):model.scores([{**r,'end':q['cutoff']+pd.Timedelta(days=2)} for r in h],q,'W1')
    with pytest.raises(ValueError,match='Backward'):model.scores(h,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
    with pytest.raises(ValueError,match='reserve'):model.scores(h,{**q,'session':'2025-01-01'},'W1')
    fallback=CoveragePolicyRectangle(['x'],criterion);scores,meta=fallback.scores(h[:100],q,'W2')
    assert meta['fallback'] and meta['coverage_policy_tree_count']==0
    assert np.array_equal(scores,coverage_embedding(h[:100])[:,64:].mean(axis=0))


def test_baseline_exact_original_scott():
    h,q=sample_rows();new=CoveragePolicyRectangle(['x'],'baseline');old=SmoothRectangle(['x'],'scott')
    for wm in ['W1','W2']:
        a=new.forecast(h,q,wm);b=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:
            assert np.array_equal(a[k],b[k])
