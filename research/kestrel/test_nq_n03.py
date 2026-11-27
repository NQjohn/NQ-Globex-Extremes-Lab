import unittest
import numpy as np
from .nq_geometry_cases import cr_errors
from .nq_n03 import ridge,placement,scenarios

class GeometryTests(unittest.TestCase):
    def test_identity_random_signed_errors(self):
        rng=np.random.default_rng(3)
        for _ in range(1000):
            target=np.sort(rng.normal(size=2)*100)[::-1];levels=np.sort(rng.normal(size=2)*100)[::-1]
            self.assertAlmostEqual(max(abs(target-levels)),cr_errors(levels,target)['joint_error'])

    def test_ridge_only_supplied_past_and_translation(self):
        rng=np.random.default_rng(8);h=[dict(x=rng.normal(size=7),y=rng.normal(size=2)) for _ in range(80)];x=np.zeros(7)
        a=ridge(h,x);shift=np.array([4.,-2.]);hh=[dict(x=r['x'],y=r['y']+shift) for r in h]
        np.testing.assert_allclose(ridge(hh,x),a+shift)
        np.testing.assert_array_equal(ridge(h,x),a)

    def test_full_session_midnight_projection_ticks(self):
        c=dict(anchor=100.,scale=80.,past=np.array([140.,70.]))
        points=scenarios(np.array([0.,-4.]),c);np.testing.assert_array_equal(points,[[140,70]])
        levels,_=placement(np.array([0.,-4.]),c,[dict(error=np.zeros(2)) for _ in range(60)])
        self.assertGreaterEqual(levels[0],140);self.assertLessEqual(levels[1],70)
        np.testing.assert_allclose(levels/.25,np.round(levels/.25))

    def test_positive_range_extreme_log_guards(self):
        c=dict(anchor=100.,scale=80.,past=None)
        p=scenarios(np.array([[0,-100],[0,100]]),c)
        self.assertTrue(np.isfinite(p).all());self.assertTrue(np.all(p[:,0]>p[:,1]))

if __name__=='__main__':unittest.main()
