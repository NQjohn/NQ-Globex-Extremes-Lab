import unittest
import numpy as np
from .nq_n15_payoff import optimize
from .nq_n14_sum import optimize as n14

class PayoffTests(unittest.TestCase):
    def test_exhaustive_independent_tick_grid(self):
        rng=np.random.default_rng(15015)
        for _ in range(500):
            past=np.array([1.,-1.]);p=rng.integers(-5,6,(8,2));p.sort(axis=1);p=p[:,::-1].astype(float);p[:,0]=np.maximum(p[:,0],past[0]);p[:,1]=np.minimum(p[:,1],past[1]);w=rng.integers(1,5,8)
            point,m=optimize(p,past,epsilon=1,tick=1,weights=w)
            best=-1;expected=None
            # Same compact support envelope, every tick independently enumerated.
            # A zero-payoff side has no lexicographic minimum on an unbounded line.
            low=int(min(p.min()-1,past.min()));high=int(max(p.max()+1,past.max()))
            for h in range(1,high+1):
                for l in range(low,0):
                    active=np.column_stack([p[:,0]>past[0],p[:,1]<past[1]])
                    score=np.sum(w[:,None]*active*(abs(p-[h,l])<=1))/w.sum()
                    if score>best+1e-10:best=score;expected=[h,l]
            self.assertAlmostEqual(m['expected_extension_side_captures'],best);np.testing.assert_array_equal(point,expected)

    def test_atoms_and_original_denominator(self):
        p=np.array([[10.,0.],[12.,-2.]])
        _,m=optimize(p,np.array([10.,0.]),epsilon=1,tick=1)
        self.assertEqual(m['extension_mass_H'],.5);self.assertEqual(m['extension_mass_L'],.5)
        self.assertEqual(m['expected_extension_side_captures'],1.)
        _,m=optimize(np.repeat(p[:1],3,axis=0),np.array([10.,0.]),epsilon=1,tick=1)
        self.assertEqual(m['expected_extension_side_captures'],0.)

    def test_all_extended_reproduces_n14(self):
        p=np.array([[12.,-2.],[15.,-5.],[14.,-7.]])
        a,_=optimize(p,np.array([10.,0.]),epsilon=1,tick=1);b,_=n14(p,epsilon=1,tick=1,past=np.array([10.,0.]));np.testing.assert_array_equal(a,b)

if __name__=='__main__':unittest.main()
