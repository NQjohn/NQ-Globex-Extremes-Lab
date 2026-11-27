import unittest
import numpy as np
from .nq_n05 import fit_scale,transport,energy_score
from .nq_n03 import placement

class ScaleTests(unittest.TestCase):
    def test_future_label_rejected(self):
        h=[dict(x=np.zeros(11),error=np.ones(2),end=i) for i in range(60)]
        with self.assertRaises(AssertionError):fit_scale(h,np.zeros(11),40)
        self.assertIsNone(fit_scale(h[:30],np.zeros(11),100))

    def test_positive_guards_and_pool(self):
        h=[dict(x=np.zeros(11),error=np.array([1e-20,1e20]),end=i) for i in range(260)]
        a=fit_scale(h,np.zeros(11),300);b=fit_scale(h[-252:],np.zeros(11),300)
        np.testing.assert_allclose(a['scale'],[.05,2]);np.testing.assert_array_equal(a['scale'],b['scale'])
        self.assertEqual(a['training_n'],252);self.assertEqual(a['fit_end'],259);self.assertTrue(a['guard'].all())
        rng=np.random.default_rng(61)
        varied=[dict(x=rng.normal(size=11),error=rng.uniform(.1,.9,size=2),end=i) for i in range(260)]
        for r in varied[:8]:r['error']*=1000
        np.testing.assert_allclose(fit_scale(varied,np.zeros(11),300)['scale'],fit_scale(varied[-252:],np.zeros(11),300)['scale'])

    def test_identity_exact_control_and_historical_scale(self):
        rng=np.random.default_rng(5);h=[dict(error=rng.normal(size=2),scale_at_publication=np.array([.2,.4])) for _ in range(75)]
        identity=transport(h,np.ones(2),identity=True);np.testing.assert_array_equal([r['error'] for r in identity],[r['error'] for r in h])
        scaled=transport(h,np.array([.4,.2]));np.testing.assert_allclose([r['error'] for r in scaled],np.array([r['error'] for r in h])*[2,.5])
        c=dict(anchor=100.,scale=80.,past=None,y=np.zeros(2));raw=np.array([.1,-.2])
        a,m=placement(raw,c,h);b,n=placement(raw,c,identity);np.testing.assert_array_equal(a,b);self.assertEqual(m,n)

    def test_energy_empirical_formula(self):
        c=dict(anchor=100.,scale=80.,past=None,y=np.zeros(2));raw=np.zeros(2)
        self.assertAlmostEqual(energy_score(raw,c,[dict(error=np.zeros(2))]),0.)
        self.assertGreater(energy_score(raw,c,[dict(error=np.array([1.,0.]))]),0.)
        self.assertAlmostEqual(energy_score(raw,c,[dict(error=np.zeros(2)),dict(error=np.array([1.,0.]))]),.25)

if __name__=='__main__':unittest.main()
