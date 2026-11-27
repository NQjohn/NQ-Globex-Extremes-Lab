import unittest
import numpy as np
import pandas as pd
from .nq_n16_source import profile

def fixture(reverse=False):
    pub=pd.Timestamp('2020-07-02T04:00Z');t=pd.date_range(pub-pd.Timedelta(hours=6),periods=71*60,freq='5s')
    d=pd.DataFrame(dict(timestamp=t,session='2020-07-02',contract='NQU0',open=100.,high=100.,low=100.,close=100.,volume=1))
    a,b=(0,59) if not reverse else (59,0);d.loc[a,'high']=102.;d.loc[b,'low']=98.
    p=d.groupby(d.timestamp.dt.floor('5min')).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).reset_index();p['contract']='NQU0'
    return d,p,pub

class IntrabarSourceTests(unittest.TestCase):
    def test_identical_five_minute_ohlcv_opposite_order(self):
        a,p,t=fixture();b,q,_=fixture(True);pd.testing.assert_frame_equal(p,q)
        np.testing.assert_array_equal(a.close,b.close);np.testing.assert_array_equal(a.volume,b.volume)
        x=profile(a,p,'2020-07-02','NQU0',t);y=profile(b,q,'2020-07-02','NQU0',t)
        self.assertTrue(x['available']);self.assertAlmostEqual(x['value'],-295/300);self.assertAlmostEqual(y['value'],295/300)

    def test_future_and_foreign_poison_ignored(self):
        a,p,t=fixture();expected=profile(a,p,'2020-07-02','NQU0',t)
        future=a.iloc[:1].copy();future['timestamp']=t;future['high']=1e9
        foreign=a.copy();foreign['contract']='NQZ0';foreign['high']=1e9
        self.assertEqual(profile(pd.concat([a,future,foreign]),p,'2020-07-02','NQU0',t),expected)

    def test_mismatch_duplicate_and_no_substitution(self):
        a,p,t=fixture();self.assertFalse(profile(a.iloc[1:],p,'2020-07-02','NQU0',t)['available'])
        self.assertFalse(profile(pd.concat([a,a.iloc[:1]]),p,'2020-07-02','NQU0',t)['available'])
        self.assertFalse(profile(a,p,'2020-07-02','NQZ0',t)['available'])

    def test_flat_and_same_interval_not_tick_order(self):
        a,p,t=fixture();a[['open','high','low','close']]=100.;p[['open','high','low','close']]=100.
        z=profile(a,p,'2020-07-02','NQU0',t);self.assertEqual(z['value'],0.);self.assertEqual(z['same_interval_ties'],71)
        self.assertLessEqual(pd.Timestamp(z['max_source_available_at']),t)

if __name__=='__main__':unittest.main()
