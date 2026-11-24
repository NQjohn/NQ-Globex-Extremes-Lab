import numpy as np
import pandas as pd
import pytest
from src.models.extension_distributions import target_pairs,states,project_pairs,MonthlyDistribution
from src.prediction.weighted_rectangle import weighted_rectangle
from src.features.extension_context import path_features,liquidity_features
from src.models.baselines import joint_maximum_mass


def test_extensions_separate_zero_mass_and_keep_signed_18h_targets():
    base=dict(mode='midnight',observed=(110.,90.),atr=10.,anchor=100.)
    rows=[{**base,'hod':h,'lod':l} for h,l in [(110.,90.),(120.,90.),(110.,80.),(120.,80.)]]
    y=target_pairs(rows)
    assert states(y).tolist()==[0,1,2,3]
    np.testing.assert_array_equal(project_pairs(y,base),[[110,90],[120,90],[110,80],[120,80]])
    signed=target_pairs([dict(mode='globex_open',anchor=100.,atr=10.,hod=99.,lod=90.)])
    assert signed[0,0]==-.1 # An entire gap-down session may have HOD below prior close.
    projected=project_pairs(np.array([[-2.,1.]]),dict(mode='globex_open',anchor=100.,atr=10.))
    assert projected.tolist()==[[110.,80.]]


def test_weighted_joint_optimum_matches_exhaustive_weighted_grid():
    rng=np.random.default_rng(81)
    for _ in range(15):
        x=rng.normal(size=(15,2));w=rng.random(15);w/=w.sum();cap=.75
        (h,l),mass=weighted_rectangle(x,w,cap)
        actual=w[(x[:,0]>=h[0])&(x[:,0]<=h[1])&(x[:,1]>=l[0])&(x[:,1]<=l[1])].sum()
        hs=np.unique(np.ceil(x[:,0]*4)/4-cap);ls=np.unique(np.ceil(x[:,1]*4)/4-cap)
        expected=max(w[(x[:,0]>=a)&(x[:,0]<=a+cap)&(x[:,1]>=b)&(x[:,1]<=b+cap)].sum() for a in hs for b in ls)
        assert abs(mass-actual)<1e-10 and abs(actual-expected)<1e-10
        uniform,_=weighted_rectangle(x,np.ones(15),cap)
        assert uniform==joint_maximum_mass(x,cap)


def test_weighted_rectangle_keeps_caps_and_possible_support():
    (h,l),mass=weighted_rectangle([[100.,90.],[110.,85.]],[.8,.2],5.,observed=(100.,90.))
    assert h[0]>=100 and l[1]<=90 and h[1]-h[0]==l[1]-l[0]==5
    assert .79<=mass<=1


def test_path_and_period_levels_ignore_future_rows_and_roll_mismatch():
    t=pd.date_range('2024-02-01T23:00Z',periods=20,freq='5min')
    d=pd.DataFrame(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),open=100.,high=101.,low=99.,close=100.,volume=10))
    cutoff=t[10];before,_=path_features(d,cutoff,t[0],cutoff,10.)
    changed=d.copy();changed.loc[10:,'high']=100000.
    after,_=path_features(changed,cutoff,t[0],cutoff,10.)
    for k in before:assert before[k]==after[k] or np.isnan(before[k]) and np.isnan(after[k])
    records=[dict(end=pd.Timestamp('2024-02-01T22:00Z'),hod=110.,lod=90.,week='2024-01-29/2024-02-04',month='2024-02',contract='NQH4'),
        dict(end=pd.Timestamp('2024-02-02T22:00Z'),hod=999999.,lod=-999999.,week='2024-01-29/2024-02-04',month='2024-02',contract='NQH4')]
    f,_=liquidity_features(records,cutoff,'2024-02-02',100.,10.,current_contract='NQH4')
    assert f['week_to_date_high']==1 and f['month_to_date_low']==-1
    f,_=liquidity_features(records,cutoff,'2024-02-02',100.,10.,current_contract='NQM4')
    assert np.isnan(f['week_to_date_high']) and np.isnan(f['prior_day_high'])


def training_rows(n=220):
    rows=[]
    for i,t in enumerate(pd.date_range('2022-01-01',periods=n,tz='UTC')):
        h=110.+(10. if i%4 in [1,3] else 0.);l=90.-(10. if i%4 in [2,3] else 0.)
        rows.append(dict(mode='midnight',observed=(110.,90.),atr=10.,anchor=100.,hod=h,lod=l,
            end=t+pd.Timedelta(hours=17),session=t.strftime('%Y-%m-%d'),features=dict(x=float(i%9))))
    return rows


@pytest.mark.parametrize('kind',['leaf_forest','hurdle_forest','hurdle_logit_neighbors'])
def test_formation_models_do_not_read_current_realized_extreme(kind):
    past=training_rows();now=dict(mode='midnight',observed=(110.,90.),atr=10.,anchor=100.,
        session='2022-09-01',cutoff=pd.Timestamp('2022-09-01T00:00Z'),features=dict(x=4.),hod=999999.,lod=-999999.)
    model=MonthlyDistribution(['x'],kind)
    y,w,p,meta=model.samples(past,now)
    changed={**now,'hod':110.,'lod':90.}
    yy,ww,pp,_=model.samples(past,changed)
    np.testing.assert_array_equal(y,yy);np.testing.assert_allclose(w,ww);np.testing.assert_allclose(p,pp)
    assert len(p)==4 and abs(p.sum()-1)<1e-10 and (p>=0).all()
    assert meta['training_latest_end']<=meta['model_fit_cutoff']<=now['cutoff']


def test_one_global_thread_limit_is_numerically_identical_to_per_call_limit():
    from threadpoolctl import threadpool_limits
    past=training_rows();now=dict(mode='midnight',observed=(110.,90.),atr=10.,anchor=100.,
        session='2022-09-01',cutoff=pd.Timestamp('2022-09-01T00:00Z'),features=dict(x=4.))
    old=MonthlyDistribution(['x'],'hurdle_forest')
    a=old.samples(past,now)
    with threadpool_limits(limits=1):
        new=MonthlyDistribution(['x'],'hurdle_forest',manage_threads=False)
        b=new.samples(past,now)
    for i in [0,1,2]:np.testing.assert_array_equal(a[i],b[i])
    assert a[3]==b[3]
