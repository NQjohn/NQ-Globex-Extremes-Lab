import unittest
import numpy as np
from .nq_n12_bridge import prefix,posterior,bridges

class BridgeTests(unittest.TestCase):
    def test_posterior_known_odds(self):
        w=posterior(np.array([-1.,1.]),.5,.5,1.)
        expected=np.exp(-2)/(1+np.exp(-2));self.assertAlmostEqual(w[0],expected)
        np.testing.assert_allclose(posterior(np.ones(4),.3,.2,1),np.full(4,.25))
    def test_bridge_terminal_and_determinism(self):
        y=np.array([-1.,0.,1.]);a=bridges('2020-01-01',y,100,101,10,1,.25,20)
        np.testing.assert_array_equal(a,bridges('2020-01-01',y,100,101,10,1,.25,20))
        np.testing.assert_allclose(a[:,-1],[90,100,110],rtol=0,atol=1e-10)
    def test_source_future_poison(self):
        t=np.arange(72)*300;a=np.column_stack([t,100+t*.001,101+t*.001,99+t*.001,t+300,np.ones(72)])
        q=prefix(a,21600,0,1,40)
        self.assertEqual(q,prefix(np.vstack([a,[21600,1e20,1e20,-1e20,21900,1],[21000,1e20,1e20,-1e20,21300,2]]),21600,0,1,40))
        self.assertIsNone(prefix(a[:-1],21600,0,1,40))
    def test_bridge_variance_and_covariance(self):
        # Independent distributional check: a bridge has correlated interiors.
        a=bridges('variance_check',np.zeros(16000),0,0,1,2,.25,20)
        expected_variance=2*.75*.5*.5
        expected_covariance=2*.75*.25*(1-.5)
        self.assertAlmostEqual(float(np.var(a[:,9])),expected_variance,delta=.015)
        self.assertAlmostEqual(float(np.cov(a[:,4],a[:,9],ddof=0)[0,1]),expected_covariance,delta=.015)

if __name__=='__main__':unittest.main()
