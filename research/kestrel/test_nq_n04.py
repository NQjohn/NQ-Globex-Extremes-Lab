import unittest
import numpy as np
from .nq_n04 import nonlinear,PARAMS

class NonlinearTests(unittest.TestCase):
    def test_deterministic_fit_and_rolling_pool(self):
        rng=np.random.default_rng(26);history=[dict(x=rng.normal(size=11),y=rng.normal(size=2)) for _ in range(260)];x=np.zeros(11)
        a=nonlinear(history,x);b=nonlinear(history[-252:],x)
        np.testing.assert_array_equal(a,b);np.testing.assert_array_equal(a,nonlinear(history,x))

    def test_fits_two_targets_without_validation_early_stopping(self):
        rng=np.random.default_rng(7);h=[dict(x=rng.normal(size=11),y=np.array([2.,-1.])) for _ in range(60)]
        np.testing.assert_allclose(nonlinear(h,np.zeros(11)),[2,-1])
        self.assertFalse(PARAMS['early_stopping']);self.assertEqual(PARAMS['max_iter'],80)

if __name__=='__main__':unittest.main()
