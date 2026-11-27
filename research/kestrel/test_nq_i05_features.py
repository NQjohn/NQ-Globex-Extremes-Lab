import unittest
import numpy as np
from .nq_i05_features import build_candidates


class FeatureTests(unittest.TestCase):
    def test_issued_prefix_unchanged_when_readable_future_changes(self):
        t=np.array([0,60,120,180]);v=np.array([[0,10,12,9,11,5,60],[60,11,12,9,10,6,120],[120,10,13,8,10,8,180],[180,10,14,7,11,9,240]],float)
        original=build_candidates(v,t,0,4000,100,{0:5});p=v.copy();p[2:,1:6]=[50,80,30,40,900]
        other=build_candidates(p,t,0,4000,100,{0:5})
        self.assertEqual([r for r in original[0] if r['emitted_at']<=120],[r for r in other[0] if r['emitted_at']<=120])

    def test_future_poison_ties_and_proximity(self):
        t=np.array([0,60,120]);v=np.array([[0,10,12,9,11,5,60],[60,11,12,9,10,6,120],[120,10,40,8,10,8,180]],float)
        a=build_candidates(v,t,0,3720,100,{0:5})
        p=v.copy();p[2,1:6]=999;b=build_candidates(p,t,0,3720,100,{0:5})
        self.assertEqual(a,b);self.assertEqual(a[0][2]['features'][1],0.);self.assertEqual(a[0][0]['features'][8],0.)
        c=build_candidates(v,t,0,4000,100,{0:5});self.assertFalse(any(r['side']=='H' and r['emitted_at']==180 for r in c[0]))

    def test_missing_scale_and_minute(self):
        t=np.array([0,60,120]);v=np.array([[0,10,12,9,11,5,60],[60,11,12,9,10,6,120],[120,10,13,8,10,8,180]],float)
        a=build_candidates(v,t,0,4000,None,{});self.assertTrue(all(r['features'] is None for r in a[0]));self.assertEqual(len(a[1]),2)
        v[1,:]=np.nan;b=build_candidates(v,t,0,4000,100,{});self.assertEqual(len(b[0]),2);self.assertTrue(b[3]['prefix_broken'])


if __name__=='__main__':unittest.main()
