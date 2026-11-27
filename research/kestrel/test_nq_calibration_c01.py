import unittest
import numpy as np
from .nq_calibration_c01 import fit_probability,summarize

class CalibrationTests(unittest.TestCase):
    def test_insufficient_support_abstains(self):
        self.assertIsNone(fit_probability([dict(mass=.1,outcome=False,end=i) for i in range(300)],.2))
        self.assertIsNone(fit_probability([dict(mass=.1,outcome=i%3==0,end=i) for i in range(100)],.2))

    def test_monotone_causal_fit_pool(self):
        h=[dict(mass=.1 if i%2 else .3,outcome=i%4==0,end=i) for i in range(800)]
        a=fit_probability(h,.1);b=fit_probability(h,.3)
        self.assertGreaterEqual(b['probability'],a['probability']);self.assertEqual(a['fit_n'],756)
        self.assertEqual(a['max_label_end'],799)
        np.testing.assert_allclose(a['probability'],fit_probability(h[-756:],.1)['probability'])

    def test_abstention_cannot_improve_global(self):
        rr=[dict(day=f'2024-01-{i+1:02d}',probability=.8 if i<2 else None,constant_probability=.1,outcome=i==0) for i in range(10)]
        m=summarize(rr);t=m['thresholds'][-1]
        self.assertEqual(t['conditional'],.5);self.assertEqual(t['global_rate'],.1);self.assertEqual(t['abstentions'],8)
        self.assertEqual(sum(b['n'] for b in m['reliability']),2)

if __name__=='__main__':unittest.main()
