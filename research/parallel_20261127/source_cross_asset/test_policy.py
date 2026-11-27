from copy import deepcopy
import unittest
import numpy as np
import pandas as pd
from .policy import replay


def fixture():
    day=pd.Timestamp('2026-11-02',tz='America/New_York');start=(day-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).timestamp();end=(day+pd.Timedelta(hours=17)).timestamp();tt=np.arange(start,end,60);n=np.array([[t,99.5,100.,99.,99.5,1.,t+60] for t in tt]);e=n.copy();pub=(day+pd.Timedelta(hours=10)).timestamp();i=int(np.flatnonzero(tt+60==pub)[0]);n[i,1:5]=[102.,103.,100.,101.];e[i,1:5]=[99.5,99.75,99.,99.5];return n,e,tt,end,pub


class PolicyTests(unittest.TestCase):
    def test_current_price_and_symmetry(self):
        n,e,t,end,pub=fixture();s,c,q=replay(n,e,t,end);self.assertEqual(s['D']['H']['emitted_at'],pub);self.assertEqual(s['D']['H']['center'],101.);self.assertEqual(s['B'],s['D'])
        def mirror(a):
            b=a.copy();b[:,1]=300-a[:,1];b[:,2]=300-a[:,3];b[:,3]=300-a[:,2];b[:,4]=300-a[:,4];return b
        ss,_,_=replay(mirror(n),mirror(e),t,end);self.assertEqual(ss['D']['L']['emitted_at'],pub);self.assertEqual(ss['D']['L']['center'],199.)

    def test_confirmation_control_and_common_missingness(self):
        n,e,t,end,pub=fixture();i=int(np.flatnonzero(t+60==pub)[0]);e[i,2]=101.;s,_,_=replay(n,e,t,end);self.assertIn('H',s['B']);self.assertNotIn('H',s['D'])
        e[10]=np.nan;s,_,q=replay(n,e,t,end);self.assertEqual(s,dict(B={},D={}));self.assertTrue(q['common_prefix_broken'])

    def test_future_poison_and_budget(self):
        n,e,t,end,pub=fixture();s,_,_=replay(n,e,t,end);old=deepcopy(s)
        n[t>=pub,1:]=np.nan;e[t>=pub,1:]=np.nan;new,_,_=replay(n,e,t,end);self.assertEqual(old,new);self.assertTrue(all(len(v)<=2 for v in new.values()))


if __name__=='__main__':unittest.main()
