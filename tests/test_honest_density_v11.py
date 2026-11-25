import numpy as np
import pandas as pd
import pytest
from src.models.honest_density_v11 import HonestDensity
from src.models.extension_distributions import target_pairs, project_pairs
from src.prediction.weighted_rectangle import weighted_rectangle


def sample_rows():
    rng=np.random.default_rng(72); rows=[]
    for i in range(210):
        t=pd.Timestamp('2018-01-01',tz='UTC')+pd.Timedelta(days=i)
        h,l=rng.exponential(35,size=2)
        rows.append(dict(mode='midnight',session=str(t.date()),end=t,
            cutoff=t-pd.Timedelta(hours=17),atr=80+i/10,anchor=10000,
            observed=[10020,9980],hod=10020+h,lod=9980-l,
            features={'x':float(rng.normal())}))
    q=dict(rows[-1],session='2019-01-01',cutoff=pd.Timestamp('2019-01-01',tz='UTC'))
    return rows,q


@pytest.mark.parametrize('kind',['honest','transport'])
@pytest.mark.parametrize('scale',['atr','points','sqrt_points'])
def test_causality_mass_and_width(kind,scale):
    history,q=sample_rows(); model=HonestDensity(['x'],kind,scale)
    z=model.encode(history)
    for i,p in enumerate(history):
        assert np.allclose(model.decode(z[i:i+1],p)[0],target_pairs([p])[0])
    y,w,prob,meta=model.samples(history,q)
    poisoned={**q,'hod':float('nan'),'lod':float('inf'),'training_valid':False}
    yy,ww,pp,mm=model.samples(history,poisoned)
    assert np.array_equal(y,yy) and np.array_equal(w,ww)
    assert np.isfinite(y).all() and (y>=0).all()
    assert w.sum()==pytest.approx(1) and prob.sum()==pytest.approx(1)
    assert meta['training_latest_end']<=q['cutoff']
    for cap in [50,18.51]:
        zones,mass=weighted_rectangle(project_pairs(y,q),w,cap,q['observed'])
        for lo,hi in zones:
            assert hi-lo<=cap and lo*4==round(lo*4) and hi*4==round(hi*4)
        assert 0<=mass<=1+1e-10
    with pytest.raises(ValueError,match='Future'):
        model.samples([{**history[0],'end':q['cutoff']+pd.Timedelta(days=1)}],q)
    with pytest.raises(ValueError,match='Backward'):
        model.samples(history,{**q,'cutoff':q['cutoff']-pd.Timedelta(days=1)})
