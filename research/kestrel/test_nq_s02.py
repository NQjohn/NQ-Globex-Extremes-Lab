from copy import deepcopy
import unittest
import numpy as np
from .nq_s02_policy import replay


def fixture():
    tt=np.arange(55,dtype=float)*60;c=np.full(55,100.);c[14:40]=88.;a=np.array([[t,v,101.,min(v,99.),v,10.,t+60] for t,v in zip(tt,c)])
    return a,tt


class ClockTests(unittest.TestCase):
    def test_matched_clocks_symmetry_and_strict_stages(self):
        a,t=fixture();s,tr,q=replay(a,t,10000,100.,140.);self.assertIn('H',s['T']);self.assertEqual(s['T'],s['V']);r=s['T']['H'];self.assertEqual(r['emitted_at'],42*60);self.assertEqual(r['center'],100.);self.assertLess(r['armed_at'],r['retraced_at']);self.assertLess(r['retraced_at'],r['emitted_at'])
        b=a.copy();b[:,1]=300-a[:,1];b[:,2]=300-a[:,3];b[:,3]=300-a[:,2];b[:,4]=300-a[:,4];ss,_,_=replay(b,t,10000,100.,140.);self.assertEqual(ss['T']['L']['emitted_at'],r['emitted_at']);self.assertEqual(ss['T']['L']['center'],200.)

    def test_poison_gap_and_between_step_invalidation(self):
        a,t=fixture();s,_,_=replay(a,t,10000,100.,140.);old=deepcopy(s['T']['H']);b=a.copy();b[b[:,0]>=old['emitted_at'],1:]=np.nan;ss,_,_=replay(b,t,10000,100.,140.);self.assertEqual(old,ss['T']['H'])
        b=a.copy();b[20,2]=112.;ss,_,_=replay(b,t,10000,100.,140.);self.assertNotIn('H',ss['T'])
        b=a.copy();b[3]=np.nan;ss,_,q=replay(b,t,10000,100.,140.);self.assertFalse(ss['T']);self.assertTrue(q['prefix_broken'])

    def test_overshoot_one_step_per_minute_and_missing_normalizer(self):
        a,t=fixture();a=a[:1];t=t[:1];a[0,5]=1000.;s,tr,q=replay(a,t,10000,100.,140.);self.assertEqual(q['steps']['V'],1);self.assertEqual(q['final_volume_residue'],20.)
        s,_,_=replay(a,t,10000,None,140.);self.assertEqual(s,dict(T={},V={}))

    def test_pullback_must_leave_the_retest_band(self):
        a,t=fixture();a[14:40,4]=94.;a[14:40,1]=94.;a[14:40,3]=94.
        s,_,_=replay(a,t,10000,100.,140.)
        self.assertNotIn('H',s['T']);self.assertNotIn('H',s['V'])


if __name__=='__main__':unittest.main()
