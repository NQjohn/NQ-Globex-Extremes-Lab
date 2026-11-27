import unittest
import numpy as np
from .nq_n14_sum import optimize,candidate_grid

class MarginalDecisionTests(unittest.TestCase):
    def brute(self,p,w,past=None):
        xs,ys=candidate_grid(p,past=past);best=-1;point=None
        for a in xs:
            for b in ys[ys<=a+1e-8]:
                score=float(((abs(p-[a,b])<=20+1e-8)*w[:,None]).sum())
                if score>best+1e-10:best=score;point=[a,b]
        return point,best/w.sum()
    def test_small_weighted_cases_brute_and_prefix(self):
        rng=np.random.default_rng(14014)
        for n in [1,4,10]:
            for _ in range(12):
                p=np.sort(np.round(rng.uniform(-100,500,(n,2))*4)/4,axis=1)[:,::-1];w=rng.uniform(.1,2,n)
                for past in [None,np.array([200.,0.])]:
                    q=p.copy()
                    if past is not None:q[:,0]=np.maximum(q[:,0],past[0]);q[:,1]=np.minimum(q[:,1],past[1])
                    x,m=optimize(q,past=past,weights=w);b,score=self.brute(q,w,past)
                    np.testing.assert_array_equal(x,b);self.assertAlmostEqual(m['expected_side_count'],score)
                    self.assertAlmostEqual(m['union'],m['marginal_H']+m['marginal_L']-m['joint'])
    def test_crossed_independent_modes_need_order_optimization(self):
        p=np.array([[100,-300],[100,-200],[100,-100],[100,0],[300,200],[400,200],[500,200],[600,200],[1000,100],[1100,120]],float)
        x,m=optimize(p);b,score=self.brute(p,np.ones(len(p)))
        self.assertGreaterEqual(x[0],x[1]);np.testing.assert_array_equal(x,b);self.assertLess(m['expected_side_count'],.8)
    def test_future_point_not_part_of_frozen_input(self):
        p=np.array([[100,0],[200,100]],float);original=p.copy();x,m=optimize(p)
        np.testing.assert_array_equal(p,original);np.testing.assert_array_equal(x/.25,np.round(x/.25))
    def test_global_lexicographic_tie_against_full_tick_grid(self):
        # Independent full grid, not candidate_grid; optimum is interior to H's plateau.
        examples=[np.array([[1.,1.5]]),np.array([[0.,-2.],[0.,-1.],[3.,2.],[4.,2.]])]
        for p in examples:
            x,m=optimize(p,epsilon=.5,tick=.25);grid=np.arange(p.min()-.5,p.max()+.5+.125,.25);best=-1;chosen=None
            for a in grid:
                for b in grid[grid<=a]:
                    score=int((abs(p-[a,b])<=.5+1e-8).sum())
                    if score>best:best=score;chosen=[a,b]
            np.testing.assert_array_equal(x,chosen);self.assertAlmostEqual(m['expected_side_count'],best/len(p))
        np.testing.assert_array_equal(optimize(examples[0],epsilon=.5)[0],[1.,1.])
    def test_weighted_random_full_tick_grids(self):
        rng=np.random.default_rng(1414)
        for _ in range(10):
            p=rng.integers(-4,9,(5,2))*.25;p=np.sort(p,axis=1)[:,::-1];w=rng.integers(1,4,5)
            x,m=optimize(p,epsilon=.5,weights=w);grid=np.arange(p.min()-.5,p.max()+.5+.125,.25);best=-1;chosen=None
            for a in grid:
                for b in grid[grid<=a]:
                    score=int(((abs(p-[a,b])<=.5+1e-8)*w[:,None]).sum())
                    if score>best:best=score;chosen=[a,b]
            np.testing.assert_array_equal(x,chosen);self.assertAlmostEqual(m['expected_side_count'],best/w.sum())

if __name__=='__main__':unittest.main()
