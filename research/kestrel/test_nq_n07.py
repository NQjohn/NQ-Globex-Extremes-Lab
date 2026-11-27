import unittest
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
from .nq_n07_density import interval_mass,leaf_weights,masses,JointMixture

def training():
    rng=np.random.default_rng(17)
    return [dict(day=f'old{i}',end=float(i),x=rng.normal(size=11),extensions=np.maximum(rng.normal(.3,.4,size=2),0)) for i in range(80)]

def current():
    return dict(day='2020-01-15',pub=200.,features=np.zeros(11),scale=80.,past=np.array([120.,90.]),target=np.array([150.,70.]))

class JointDensityTests(unittest.TestCase):
    def test_zero_atoms_and_negative_interval(self):
        m=interval_mass([0,.1,-.2],.1,[0.],.3)[:,0]
        np.testing.assert_array_equal(m,[1,0,0]);self.assertEqual(interval_mass([-.05],.1,[0.],.3)[0,0],1)
        self.assertEqual(interval_mass([0],1e6,[.4],.2)[0,0],1)

    def test_integral_matches_independent_quadrature(self):
        c=.7;b=.4;a=.2;span=.3
        expected=quad(lambda t:np.exp(-.5*((t-c)/b)**2)/(b*np.sqrt(2*np.pi)*ndtr(c/b)),a,a+span)[0]
        self.assertAlmostEqual(interval_mass([a],span,[c],b)[0,0],expected,places=12)
        expected_negative=quad(lambda t:np.exp(-.5*((t-c)/b)**2)/(b*np.sqrt(2*np.pi)*ndtr(c/b)),0,.2)[0]
        self.assertAlmostEqual(interval_mass([-.1],.3,[c],b)[0,0],expected_negative,places=12)

    def test_paired_mixture_not_product_of_marginals(self):
        y=np.array([[0.,2.],[2.,0.]]);w=np.array([.5,.5]);past=np.array([100.,80.]);scale=160.
        actual=masses(y,w,np.array([.1,.1]),scale,past,np.array([100.]),np.array([80.]))[0,0]
        marginal=interval_mass([0],.25,y[:,0],.1)[0]@w
        self.assertLess(actual,1e-20);self.assertGreater(marginal*marginal,.24)

    def test_leaf_weights_manual(self):
        leaves=np.array([[1,3],[1,4],[2,4]]);q=np.array([1,4]);w=leaf_weights(leaves,q)
        np.testing.assert_allclose(w,[.25,.5,.25]);self.assertAlmostEqual(w.sum(),1)

    def test_common_support_ticks_and_immutability(self):
        f=JointMixture();p=f.predict(training(),current());u=p['uniform'];v=p['leaf_forest']
        self.assertEqual(u['support_sha256'],v['support_sha256']);self.assertEqual(u['candidate_shape'],v['candidate_shape'])
        for r in p.values():
            np.testing.assert_array_equal(r['zones'][:,1]-r['zones'][:,0],[40,40])
            np.testing.assert_allclose(r['zones']/.25,np.round(r['zones']/.25));self.assertGreaterEqual(r['zones'][0,0],120);self.assertLessEqual(r['zones'][1,1],90)
            self.assertGreaterEqual(r['levels'][0],r['levels'][1]);self.assertLessEqual(r['mass'],1)
        saved=u['levels'].copy();u['levels'][:]=1e9
        np.testing.assert_array_equal(f.predict(training(),current())['uniform']['levels'],saved)

    def test_monthly_snapshot_and_future_rejection(self):
        h=training();f=JointMixture();a=f.predict(h,current());h.append(dict(day='later',end=201.,x=np.ones(11),extensions=np.array([10.,10.])))
        q={**current(),'day':'2020-01-20','pub':210.};b=f.predict(h,q)
        self.assertEqual(a['uniform']['support_sha256'],b['uniform']['support_sha256']);self.assertEqual(f.fit_count,1)
        q={**q,'day':'2020-02-01','pub':220.};d=f.predict(h,q)
        self.assertNotEqual(a['uniform']['support_sha256'],d['uniform']['support_sha256']);self.assertEqual(f.fit_count,2)
        with self.assertRaises(AssertionError):JointMixture().predict(h+[dict(day='future',end=300.,x=np.zeros(11),extensions=np.ones(2))],current())

    def test_current_final_extremes_poison_does_not_change_prediction(self):
        h=training();c=current();a=JointMixture().predict(h,c)
        poison={**c,'target':np.array([1e12,-1e12]),'y':np.array([np.nan,np.inf]),'first':np.array([-1e9,-1e9]),'future_target':np.array([1e15,1e15]),'post':'POISON','hod':-1e30,'lod':1e30}
        b=JointMixture().predict(h,poison)
        for method in a:
            np.testing.assert_array_equal(a[method]['levels'],b[method]['levels']);np.testing.assert_array_equal(a[method]['weights'],b[method]['weights']);self.assertEqual(a[method]['mass'],b[method]['mass'])

if __name__=='__main__':unittest.main()
