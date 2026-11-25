import numpy as np
import pandas as pd
import pytest
from src.models.distribution_forest_v15 import density_embedding,coverage_embedding,DistributionRectangle,GRID
from tests.test_honest_density_v11 import sample_rows


def test_embedding_detects_same_mean_different_joint_shape():
    a=np.array([[0.,0.],[1.,1.]])
    b=np.array([[0.,1.],[1.,0.]])
    assert np.array_equal(a.mean(axis=0),b.mean(axis=0))
    assert not np.allclose(density_embedding(a).mean(axis=0),density_embedding(b).mean(axis=0))
    assert np.array_equal(density_embedding(a),density_embedding(a))
    assert density_embedding(a).shape==(2,96)


def test_coverage_embedding_matches_actual_price_zones():
    rows,_=sample_rows()
    rows[0].update(hod=rows[0]['observed'][0]+50,lod=rows[0]['observed'][1]-50)
    a=coverage_embedding(rows)
    assert a[0,0]==1
    assert a[0,64]==0
    assert a.shape==(210,128) and set(np.unique(a))<={0,1}
    for i,r in enumerate(rows[:5]):
        for wm_index,cap in [(0,50),(1,50*r['anchor']/27000)]:
            span=np.floor(cap*4)/4
            for j,hs in enumerate(GRID):
                for k,ls in enumerate(GRID):
                    h0=max(round((r['observed'][0]+hs*r['atr'])*4)/4,r['observed'][0])
                    l1=min(round((r['observed'][1]-ls*r['atr'])*4)/4,r['observed'][1])
                    truth=h0<=r['hod']<=h0+span and l1-span<=r['lod']<=l1
                    assert a[i,wm_index*64+j*8+k]==truth


@pytest.mark.parametrize('objective',['fourier','coverage'])
def test_causal_forecast_mass_caps_and_scope(objective):
    history,q=sample_rows();model=DistributionRectangle(['x'],objective)
    for wm,cap in [('W1',50),('W2',50*q['anchor']/27000)]:
        p=model.forecast(history,q,wm)
        pp=model.forecast(history,{**q,'hod':-1e20,'lod':1e20,'training_valid':False},wm)
        assert p['hod_zone']==pp['hod_zone'] and p['lod_zone']==pp['lod_zone']
        assert 0<=p['predictive_rectangle_mass']<=1+1e-12
        assert sum(p['state_probabilities'])==pytest.approx(1)
        assert p['metadata']['training_latest_end']<=p['metadata']['model_fit_cutoff']<=q['cutoff']
        for lo,hi in [p['hod_zone'],p['lod_zone']]:
            assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
    with pytest.raises(ValueError,match='Future'):
        model.forecast([{**history[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q,'W1')
    fresh=DistributionRectangle(['x'],objective)
    with pytest.raises(ValueError,match='reserve'):
        fresh.forecast(history,{**q,'session':'2025-01-01'},'W1')
    with pytest.raises(ValueError,match='Backward'):
        model.forecast(history,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)},'W1')
