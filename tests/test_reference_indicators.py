import numpy as np
import pandas as pd
from src.features.reference_indicators import quant_frame,rejection_signals,auto_lit_profile,josh_closed
from scripts.rebuild_native_preholdout import aggregate


def test_native_aggregation_preserves_open_close_and_volume_at_equal_bins():
    d=pd.DataFrame(dict(timestamp=pd.to_datetime(['2024-01-02T00:00:00Z']*30),session=['2024-01-02']*30,
        contract=['NQH4']*30,open=np.arange(30.),high=np.arange(30.)+1,low=np.arange(30.)-1,
        close=np.arange(30.)+.5,volume=np.ones(30,dtype=int)))
    z=aggregate(d).iloc[0]
    assert z.open==0 and z.close==29.5 and z.volume==30 and z.high==30 and z.low==-1


def test_quant_moments_sweeps_and_future_invariance():
    t=pd.date_range('2024-01-02T23:00Z',periods=30,freq='1min')
    p=np.arange(30.)+100
    d=pd.DataFrame(dict(timestamp=t,open=p,high=p+1,low=p-1,close=p,volume=np.ones(30)))
    z=quant_frame(d)
    assert z.iloc[10].vwap==105 and abs(z.iloc[10].sd-np.std(p[:11]))<1e-10
    changed=d.copy();changed.loc[20:,['high','low','close']]+=10000
    after=quant_frame(changed)
    pd.testing.assert_frame_equal(z.iloc[:20],after.iloc[:20])


def test_rejection_is_confirmed_and_contiguity_gated():
    t=np.arange(6,dtype=np.int64)*15000000000
    o=np.array([100.,100.,94.,94.,100.,100.]);h=np.array([101.,101.,100.,100.,101.,101.])
    l=np.array([99.,99.,90.,90.,99.,99.]);c=np.array([100.,100.,96.,96.,100.,100.])
    z=rejection_signals(o,h,l,c,t,np.ones(6),np.ones(6)*110,np.ones(6)*95,15,2,4,4)
    assert z[2,0] and not z[3,0]
    t[2:]+=15000000000
    changed=rejection_signals(o,h,l,c,t,np.ones(6),np.ones(6)*110,np.ones(6)*95,15,2,4,4)
    assert not changed[2,0]


def test_auto_lit_is_unavailable_until_all_profile_bars_close():
    o=np.array([101.,100.,100.,102.,102.,102.]);c=np.array([100.,100.,103.,102.,102.,102.])
    h=np.maximum(o,c)+1;l=np.minimum(o,c)-1
    poc,_,_=auto_lit_profile(o,h,l,c,np.ones(6),np.ones(6))
    assert np.isnan(poc[:4]).all() and np.isfinite(poc[4])
    changed=h.copy();changed[5]=10000
    other,_,_=auto_lit_profile(o,changed,l,c,np.ones(6),np.ones(6))
    assert poc[4]==other[4]


def test_josh_delayed_event_keeps_price_but_not_backdated_availability():
    n=22;o=np.ones(n)*99;c=np.ones(n)*99;h=np.ones(n)*100;l=np.ones(n)*98
    o[20]=98;c[20]=98;h[20]=100;l[20]=90
    o[21]=99;c[21]=101;h[21]=102;l[21]=91
    signals,prices=josh_closed(o,h,l,c,np.arange(n,dtype=np.int64)*300000000000,np.zeros(n,dtype=np.int64),
        np.ones(n),np.ones(n)*20,np.ones(n)*100,np.ones(n),np.ones(n)*110,np.ones(n)*95,np.ones(n)*10)
    assert signals[20,0]==0 and signals[21,0]==1 and prices[21,0]==90
