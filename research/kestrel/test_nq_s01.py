from copy import deepcopy
import unittest
import numpy as np
from .nq_s01_policy import replay,widths


def fixture():
    expected=np.arange(40,dtype=float)*60
    closes=np.r_[np.linspace(100,120,22),[120,120,120,120,120,120,120,120,120,120,120,120,120,120,120,120,120,120]]
    a=np.array([[t,c,c+.25,c-.25,c,10.,t+60] for t,c in zip(expected,closes)])
    # A small strict record after a substantial preceding advance; then stall.
    a[24,2]=121.;a[24,4]=120.5;a[25:,2]=120.75;a[24:29,5]=40.
    return a,expected


class StallTests(unittest.TestCase):
    def test_first_close_cap_and_mirror(self):
        a,t=fixture();s,c,q=replay(a,t,10000.,100.,{h:10. for h in range(24)})
        self.assertIn('H',s['V']);r=s['V']['H'];self.assertEqual(r['center'],120.);self.assertNotEqual(r['center'],r['record']);self.assertGreaterEqual(r['emitted_at'],a[24,6]+120)
        b=a.copy();b[:,1]=300-a[:,1];b[:,2]=300-a[:,3];b[:,3]=300-a[:,2];b[:,4]=300-a[:,4]
        ss,_,_=replay(b,t,10000.,100.,{h:10. for h in range(24)})
        self.assertEqual(ss['V']['L']['emitted_at'],r['emitted_at']);self.assertEqual(ss['V']['L']['center'],300-r['center']);self.assertLessEqual(len(s['V']),2)

    def test_future_poison_and_missing_prefix(self):
        a,t=fixture();s,_,_=replay(a,t,10000.,100.,{h:10. for h in range(24)});old=deepcopy(s['V']['H']);pub=old['emitted_at']
        b=a.copy();b[b[:,0]>=pub,1:]=np.nan;ss,_,_=replay(b,t,10000.,100.,{h:10. for h in range(24)})
        self.assertEqual(old,ss['V']['H'])
        b=a.copy();b[5]=np.nan;ss,_,q=replay(b,t,10000.,100.,{h:10. for h in range(24)});self.assertEqual(ss,dict(G={},V={}));self.assertTrue(q['prefix_broken'])

    def test_unavailable_volume_and_pause(self):
        a,t=fixture();s,_,_=replay(a,t,10000.,100.,{});self.assertIn('H',s['G']);self.assertFalse(s['V'])
        tt=t.copy();tt[10:]+=3600;a[:,0]=tt;a[:,6]=tt+60;s,_,_=replay(a,tt,20000.,100.,{h:10. for h in range(24)});self.assertFalse(s['V'])

    def test_widths_not_double_price(self):
        self.assertEqual(widths(200.,200.),dict(point_fixed=10.,zone_fixed=20.,point_scaled=10.,zone_scaled=20.))
        self.assertEqual(widths(400.,200.)['point_scaled'],20.)
        for price in [20000.,33000.]:self.assertAlmostEqual((price/20000)*((400/price)/(200/20000)),2.)

    def test_driver_zero_signals_all_weeks_and_temporal_boundary(self):
        from .nq_s01 import summarize,score
        import pandas as pd
        days=[dict(day=str(t.date())) for t in pd.bdate_range('2026-01-02',periods=155)]
        ledger=[dict(day=d['day'],method=m,signals=[]) for d in days for m in ['G','V']]
        result=summarize(ledger,days);self.assertFalse(result['gate_passed']);self.assertEqual(result['results']['V']['no_signal_days'],155);self.assertIsNone(result['results']['V']['counts']['point_fixed']['precision']);self.assertGreater(result['results']['V']['weeks'],30)
        signal=dict(side='H',center=100.,emitted_at=1000.)
        day=dict(target_known=True,target=[110.,90.],first1m=[1000.,0.])
        self.assertTrue(score(signal,day,10)['hit']);self.assertFalse(score(signal,day,10)['strict_hit']);self.assertEqual(score(signal,day,10)['timing'],'near_formation')
        day['first1m']=None;self.assertEqual(score(signal,day,10)['timing'],'uncertified')


if __name__=='__main__':unittest.main()
