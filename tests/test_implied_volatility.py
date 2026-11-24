import pandas as pd
from src.features.implied_volatility import prepare_iv,iv_snapshot

def test_lagged_iv_cannot_use_an_observation_before_its_assumed_release():
    raw=pd.DataFrame(dict(observation_date=['2024-03-07','2024-03-08'],VXNCLS=[20.,30.],VIXCLS=[15.,20.]))
    d=prepare_iv(raw)
    # Thursday + two business dates is Monday 18h NY, after DST change.
    assert d.iloc[0].available_at==pd.Timestamp('2024-03-11T22:00Z')
    cutoff=pd.Timestamp('2024-03-11T21:59Z')
    f,available,_=iv_snapshot(d,cutoff,100.,10.,{})
    assert available is None
    f,available,date=iv_snapshot(d,pd.Timestamp('2024-03-11T22:00Z'),100.,10.,{})
    assert date=='2024-03-07' and f['vxn_vix_ratio']==20/15
