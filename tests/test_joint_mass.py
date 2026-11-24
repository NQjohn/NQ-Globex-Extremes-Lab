import numpy as np
from src.models.baselines import joint_maximum_mass,maximum_mass
from src.backtesting.walk_forward import walk_forward
from tests.test_calendar_rollovers import fixture_data
from src.data.audited_dataset import prepare_snapshots


def test_joint_rectangle_uses_pairing_instead_of_separate_modes():
    points=np.asarray([(100,0)]*4+[(200,50)]*4+[(100,50)]*3)
    h=maximum_mass(points[:,0],0); l=maximum_mass(points[:,1],0)
    independent=sum(h[0]<=a<=h[1] and l[0]<=b<=l[1] for a,b in points)
    h,l=joint_maximum_mass(points,0)
    paired=sum(h[0]<=a<=h[1] and l[0]<=b<=l[1] for a,b in points)
    assert independent==3 and paired==4


def test_joint_tick_cap_and_observed_censoring():
    h,l=joint_maximum_mass([[100.1,99.9],[101.2,98.8]],.49,observed=(102.,98.))
    assert h[0]<=102<=h[1] and l[0]<=98<=l[1]
    for low,high in [h,l]:
        assert high-low<=.49 and high-low==.25
        assert low*4==round(low*4) and high*4==round(high*4)


def test_joint_sweep_matches_exhaustive_grid_optimum():
    rng=np.random.default_rng(441)
    for _ in range(20):
        points=rng.normal(size=(15,2))
        cap=.75
        h,l=joint_maximum_mass(points,cap)
        actual=sum(h[0]<=a<=h[1] and l[0]<=b<=l[1] for a,b in points)
        starts=[np.unique(np.ceil(points[:,j]/.25)*.25-cap) for j in [0,1]]
        counts=[sum(hi<=a<=hi+cap and lo<=b<=lo+cap for a,b in points) for hi in starts[0] for lo in starts[1]]
        assert actual==max(counts)
        best=None; best_count=-1
        for hi in starts[0]:
            subset=points[(points[:,0]>=hi)&(points[:,0]<=hi+cap)]
            if not len(subset): continue
            lo,up=maximum_mass(subset[:,1],cap)
            count=sum(lo<=b<=up for b in subset[:,1])
            if count>best_count:
                best_count=count; best=((float(hi),float(hi+cap)),(lo,up))
        assert (h,l)==best


def test_conditional_model_has_no_future_label_dependency():
    data,cal=fixture_data()
    examples,_,_=prepare_snapshots(data,cal)
    ex=examples['midnight']
    before=walk_forward(ex,'conditional_joint_mass',min_train=5,evaluation_start='2024-03-05')
    altered=[dict(p) for p in ex]
    altered[-1].update(hod=100000.,lod=-100000.)
    after=walk_forward(altered,'conditional_joint_mass',min_train=5,evaluation_start='2024-03-05')
    for key in ['hod_zone','lod_zone','width_cap','training_samples']:
        assert before[-1][key]==after[-1][key]
