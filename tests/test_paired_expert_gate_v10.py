"""Synthetic fixtures only: no unit fixture is a market forecast or result."""
import copy

import numpy as np
import pandas as pd
import pytest

from src.models.paired_expert_gate_v10 import METHODS, PairedExpertGate, proposal_pairs


def fixtures(n=130):
    cut = pd.Timestamp('2024-07-01T04:00Z')
    rng = np.random.default_rng(21)
    names = ['expert_h','expert_l','expert_middle']
    journals = {wm:{name:[] for name in names} for wm in ['W1','W2']}
    features = {}
    canonical = []
    for i in range(n, -1, -1):
        pub = cut-pd.Timedelta(days=i)
        sid = str(pub.date())
        high_ext,low_ext = rng.choice([0.,10.,40.,70.],2)
        feature = {'observed_high':.1,'observed_low':-.1,'path_range':.2,
            'path_position':float(rng.random()),'path_rv':.1,'log_atr_price':np.log(.01)}
        features[sid] = feature
        truth = dict(mode='midnight',session=sid,cutoff=pub,end=pub+pd.Timedelta(hours=17),
            anchor=10000.,atr=100.,observed=[10010.,9990.],contract='NQU4',
            hod=10010.+high_ext,lod=9990.-low_ext,features=feature)
        canonical.append(truth)
        for wm in journals:
            cap = 50. if wm == 'W1' else 50.*10000/27000
            span = np.floor(cap/.25)*.25
            for j,name in enumerate(names):
                h0 = 10010.+[0.,50.,25.][j]
                l1 = 9990.-[50.,0.,25.][j]
                journals[wm][name].append(dict(truth,hod_zone=[h0,h0+span],
                    lod_zone=[l1-span,l1],width_cap=cap,state_probabilities=None,
                    training_latest_end=pub-pd.Timedelta(days=1)))
    current = {k:v for k,v in canonical[-1].items() if k not in ['hod','lod']}
    history = canonical[:-1]
    return journals,features,canonical,history,current


def model(kind,journals,features,canonical):
    return PairedExpertGate(kind,journals=journals,feature_rows=features,canonical_rows=canonical)


@pytest.mark.parametrize('kind', METHODS)
def test_current_truth_poison_does_not_change_pair_or_zones(kind):
    journals,features,canonical,history,current=fixtures()
    a=model(kind,journals,features,canonical).forecast(history,current,'W1')
    changed=copy.deepcopy(current)
    changed.update(hod=1e9,lod=-1e9,future_hod=1e9,true_extension_state=0,training_valid=False)
    poisoned=copy.deepcopy(journals)
    for experts in poisoned.values():
        for rows in experts.values():
            rows[-1].update(hod=1e9,lod=-1e9)
    changed_canonical=copy.deepcopy(canonical)
    changed_canonical[-1].update(hod=-1e9,lod=1e9)
    b=model(kind,poisoned,features,changed_canonical).forecast(history,changed,'W1')
    assert a==b
    assert a['state_probabilities'] is None and a['predictive_rectangle_mass'] is None
    assert a['metadata']['selected_expert'] is None


@pytest.mark.parametrize('kind', METHODS)
@pytest.mark.parametrize('wm',['W1','W2'])
def test_exact_side_copy_caps_ticks_and_closure(kind,wm):
    journals,features,canonical,history,current=fixtures()
    m=model(kind,journals,features,canonical)
    p=m.forecast(history,current,wm)
    h=p['metadata']['source_high_expert'];l=p['metadata']['source_low_expert']
    assert p['hod_zone']==journals[wm][h][-1]['hod_zone']
    assert p['lod_zone']==journals[wm][l][-1]['lod_zone']
    for lo,hi in [p['hod_zone'],p['lod_zone']]:
        assert lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=hi-lo<=p['width_cap']
    assert p['hod_zone'][0]>=current['observed'][0]
    assert p['lod_zone'][1]<=current['observed'][1]
    assert p['metadata']['training_latest_end']<=current['cutoff']
    assert p['metadata']['selector_latest_end']<=p['metadata']['gate_fit_cutoff']<=current['cutoff']
    for weight in p['metadata']['gate_training_total_weight'].values():
        assert weight==pytest.approx(len(history))


def test_proposals_are_label_free_all_diagonals_plus32_unique_crossings():
    pairs=proposal_pairs(17,np.random.default_rng(271828))
    assert pairs.shape==(49,2)
    np.testing.assert_array_equal(pairs[:17],np.column_stack([np.arange(17),np.arange(17)]))
    assert (pairs[17:,0]!=pairs[17:,1]).all()
    assert len({tuple(v) for v in pairs[17:]})==32
    np.testing.assert_array_equal(pairs,proposal_pairs(17,np.random.default_rng(271828)))


def test_future_history_is_rejected():
    journals,features,canonical,history,current=fixtures()
    history[-1]['end']=current['cutoff']+pd.Timedelta(seconds=1)
    with pytest.raises(ValueError,match='Future training'):
        model(METHODS[0],journals,features,canonical).forecast(history,current,'W1')


def test_past_expert_truth_must_match_canonical_closed_target():
    journals,features,canonical,history,current=fixtures()
    journals['W1']['expert_h'][0]['hod']+=1000
    with pytest.raises(ValueError,match='canonical target'):
        model(METHODS[1],journals,features,canonical).forecast(history,current,'W1')


def test_closed_source_cannot_have_trained_after_its_own_publication():
    journals,features,canonical,history,current=fixtures()
    r=journals['W1']['expert_h'][0]
    r['training_latest_end']=r['cutoff']+pd.Timedelta(hours=1)
    with pytest.raises(ValueError,match='out-of-sample'):
        model(METHODS[0],journals,features,canonical).forecast(history,current,'W1')


def test_no_source_zone_can_be_widened_or_shifted_off_tick():
    journals,features,canonical,history,current=fixtures()
    journals['W1']['expert_h'][-1]['hod_zone'][1]+=.25
    with pytest.raises(ValueError,match='width'):
        model(METHODS[0],journals,features,canonical).forecast(history,current,'W1')


def test_canonical_contract_prefix_and_final_scope_are_enforced():
    journals,features,canonical,history,current=fixtures()
    bad=copy.deepcopy(current);bad['contract']='NQZ4'
    with pytest.raises(ValueError,match='canonical publication'):
        model(METHODS[0],journals,features,canonical).forecast(history,bad,'W1')
    bad=copy.deepcopy(current);bad['session']='2025-01-02'
    with pytest.raises(ValueError,match='reserve closed'):
        model(METHODS[0],journals,features,canonical).forecast(history,bad,'W1')


def test_fallback_before120_copies_one_fixed_available_expert():
    journals,features,canonical,history,current=fixtures(80)
    p=model(METHODS[1],journals,features,canonical).forecast(history,current,'W1')
    assert p['metadata']['fallback'] is True
    assert p['metadata']['source_high_expert']==p['metadata']['source_low_expert']=='expert_h'
    assert p['hod_zone']==journals['W1']['expert_h'][-1]['hod_zone']
    assert p['lod_zone']==journals['W1']['expert_h'][-1]['lod_zone']
