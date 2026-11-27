import unittest
import numpy as np
from .nq_n09_prefix import prefix_features,from_case

def bars():
    return np.array([[0,10,8,9,300,1],[300,12,8,11,600,1],[600,12,7,8,900,1],[900,11,6,10,1200,1]],float)

class PrefixTests(unittest.TestCase):
    def test_semivariances_adjacent_and_last_extreme_bar_availability(self):
        p=prefix_features(bars(),1200,0,1,2,[12,6])
        np.testing.assert_array_equal(p['semivariance'],[2.,2.25])
        np.testing.assert_allclose(p['ages'],[300/3600,0]);self.assertEqual(p['high_bar_available_at'],900)
        self.assertEqual(p['adjacent_changes'],3)

    def test_poison_future_bars_other_contract_and_final_labels(self):
        a=bars();future=np.array([[1200,1e15,-1e15,1e10,1500,1],[600,1e20,-1e20,1e9,900,2]],float)
        c=dict(pub=1200.,contract=1,scale=2.,past=np.array([12.,6.]),target=np.array([20.,0.]),first=np.array([99999.,99999.]),target_known=True)
        p=from_case(c,a,0);poison={**c,'target':np.array([1e30,-1e30]),'first':np.array([-1e30,-1e30]),'target_known':False,'strict_joint':True,'both_future':True}
        q=from_case(poison,np.vstack([a,future]),0)
        for key in ['semivariance','ages','observed_prefix']:np.testing.assert_array_equal(p[key],q[key])
        self.assertEqual(p['prefix_bars'],q['prefix_bars'])

    def test_missing_prefix_and_gap_are_not_future_quality(self):
        self.assertIsNone(prefix_features(bars(),100,0,1,2)['ages'])
        one=prefix_features(bars()[:1],300,0,1,2,[10,8]);self.assertIsNone(one['semivariance']);np.testing.assert_array_equal(one['ages'],[0,0])
        p=prefix_features(bars()[[0,2]],900,0,1,2,[12,7]);self.assertIsNone(p['semivariance']);self.assertIsNotNone(p['ages'])
        flat=bars().copy();flat[:,3]=9;np.testing.assert_array_equal(prefix_features(flat,1200,0,1,2)['semivariance'],[0,0])

if __name__=='__main__':unittest.main()
