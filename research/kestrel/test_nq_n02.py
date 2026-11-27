import unittest
import numpy as np
from scipy.special import ndtr
from .nq_n02 import joint_probability,predict

class NQDensityTests(unittest.TestCase):
    def test_joint_mixture_not_product_of_mixed_marginals(self):
        f=np.array([[100.,100.],[200.,200.]])
        p,_=joint_probability(np.array([100.,200.]),f,np.array([1.,1.]))
        self.assertLess(p,1e-10)

    def test_gradient_matches_finite_difference(self):
        f=np.array([[100.,50.],[120.,60.],[130.,70.]])
        x=np.array([119.,59.]);bw=np.array([15.,11.]);p,g=joint_probability(x,f,bw)
        numeric=[]
        for j in range(2):
            d=np.zeros(2);d[j]=1e-4
            numeric.append((joint_probability(x+d,f,bw)[0]-joint_probability(x-d,f,bw)[0])/(2e-4))
        np.testing.assert_allclose(g,numeric,atol=1e-9)
        self.assertGreaterEqual(p,0);self.assertLessEqual(p,1)

    def test_midnight_atoms_are_not_smoothed_as_future_extremes(self):
        f=np.array([[90.,60.]])
        x=np.array([100.,50.]);past=np.array([100.,50.]);bw=np.array([2.,2.])
        mass,_=joint_probability(x,f,bw,past)
        self.assertGreater(mass,.9999)

    def test_midnight_censored_gradient(self):
        f=np.array([[105.,40.],[115.,35.]])
        x=np.array([106.,44.]);past=np.array([100.,50.]);bw=np.array([8.,7.]);p,g=joint_probability(x,f,bw,past)
        numeric=[]
        for j in range(2):
            d=np.zeros(2);d[j]=1e-4
            numeric.append((joint_probability(x+d,f,bw,past)[0]-joint_probability(x-d,f,bw,past)[0])/(2e-4))
        np.testing.assert_allclose(g,numeric,atol=1e-9)

    def test_levels_on_tick_and_ordered(self):
        pool=[dict(x=np.zeros(7),y=np.array([.8,-.8])+i/10000) for i in range(60)]
        levels,mass=predict(pool,np.zeros(7),100,1000,None,'kde_global')
        np.testing.assert_allclose(levels/.25,np.round(levels/.25));self.assertGreaterEqual(levels[0],levels[1])
        self.assertGreaterEqual(mass,0);self.assertLessEqual(mass,1)

if __name__=='__main__':unittest.main()
