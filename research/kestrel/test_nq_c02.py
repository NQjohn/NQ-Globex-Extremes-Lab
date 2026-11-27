import unittest
import numpy as np
from .nq_c02 import calibrate,paired_union

class ConfidenceTests(unittest.TestCase):
    def test_original_paired_union_not_product(self):
        p=np.array([[12.,0.],[10.,-2.],[10.,0.],[10.,0.]])
        self.assertEqual(paired_union(p,np.array([12.,-2.]),np.array([10.,0.])),.5)
        self.assertEqual(paired_union(np.repeat(p[2:],3,axis=0),np.array([12.,-2.]),np.array([10.,0.])),0.)

    def test_insufficient_support_abstains(self):
        h=[dict(score=.2,y=i%2) for i in range(119)]
        self.assertIsNone(calibrate(h,.5)[0])
        h=[dict(score=.2,y=0) for _ in range(252)]
        self.assertIsNone(calibrate(h,.5)[0])

    def test_constant_score_calibrates_to_past_frequency(self):
        h=[dict(score=.2,y=int(i%4==0)) for i in range(252)]
        p,_,fallback=calibrate(h,.2);self.assertAlmostEqual(p,.25,places=6);self.assertFalse(fallback)

    def test_last252_and_deterministic(self):
        h=[dict(score=(i%5+1)/6,y=int(i%4==0)) for i in range(252)]
        self.assertEqual(calibrate([dict(score=.999,y=1)]*100+h,.3),calibrate(h,.3))

if __name__=='__main__':unittest.main()
