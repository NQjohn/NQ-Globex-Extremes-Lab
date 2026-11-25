"""Synthetic unit fixtures only; never used for research performance."""
import copy
import numpy as np
import pandas as pd
import pytest
from src.models.coverage_score_v9 import CoverageScoreDistribution


def examples(n=190):
    rng=np.random.default_rng(4);cut=pd.Timestamp('2024-01-02T05:00Z')
    rows=[]
    for i in range(n,0,-1):
        h,l=np.maximum(rng.normal(50,40,2),0)
        rows.append(dict(mode='midnight',session='2023-12-01',cutoff=cut-pd.Timedelta(days=i),
            end=cut-pd.Timedelta(days=i)+pd.Timedelta(hours=17),anchor=16000.,atr=120.,
            observed=[16020.,15980.],hod=16020.+float(h),lod=15980.-float(l),features={'a':float(rng.normal())}))
    current=dict(mode='midnight',session='2024-01-02',cutoff=cut,end=cut+pd.Timedelta(hours=17),
        anchor=16000.,atr=120.,observed=[16020.,15980.],features={'a':.1})
    return rows,current


def test_joint_ranker_never_reads_current_truth():
    history,current=examples();m=CoverageScoreDistribution(['a']);m.prepare(history,current)
    a=m.predict(current,'W1');changed=copy.deepcopy(current)
    changed.update(hod=1e9,lod=-1e9,future_hod=1e9,true_extension_state=0,training_valid=False)
    assert a==m.predict(changed,'W1')
    assert a['metadata']['coverage_score_is_calibrated'] is False


@pytest.mark.parametrize('wm',['W1','W2'])
def test_width_prefix_and_ticks(wm):
    history,current=examples();m=CoverageScoreDistribution(['a']);m.prepare(history,current)
    p=m.predict(current,wm)
    for lo,hi in [p['hod_zone'],p['lod_zone']]:
        assert 0<=hi-lo<=p['width_cap']
        assert lo*4==round(lo*4) and hi*4==round(hi*4)
    assert p['hod_zone'][0]>=current['observed'][0]
    assert p['lod_zone'][1]<=current['observed'][1]


def test_rejects_future_training_label():
    history,current=examples();history[-1]['end']=current['cutoff']+pd.Timedelta(seconds=1)
    with pytest.raises(ValueError):CoverageScoreDistribution(['a']).prepare(history,current)
