import unittest
import numpy as np
from .nq_n13_tree import modal,fit,predict

class ModalTreeTests(unittest.TestCase):
    def test_variable_rectangle_optimum_brute_force(self):
        rng=np.random.default_rng(1313)
        for n in [1,4,9]:
            for _ in range(15):
                y=np.round(rng.random((n,2))*3,2);y[0]=0;e=20/rng.uniform(30,600,n)
                lo=np.maximum(0,y-e[:,None]);hi=y+e[:,None];options=[]
                for a in sorted(set(lo[:,0])):
                    for b in sorted(set(lo[:,1])):options.append((int(np.all((np.array([a,b])>=lo)&(np.array([a,b])<=hi),axis=1).sum()),a,b))
                expected=sorted(options,key=lambda r:(-r[0],r[1],r[2]))[0];p,k=modal(y,e)
                self.assertEqual(k,expected[0]);np.testing.assert_allclose(p,expected[1:],atol=0,rtol=0)
    def test_distinct_split_criterion_same_modal_leaves(self):
        y=np.repeat(np.array([[0.,0.],[1.,1.],[10.,10.]]),[3,3,2],axis=0)
        x=np.column_stack([[0]*6+[1]*2,[0]*3+[1]*3+[0,1]]);e=np.full(8,.1)
        a=fit(x,y,e,'l2_modal',max_depth=1,min_leaf=2);b=fit(x,y,e,'coverage_modal',max_depth=1,min_leaf=2)
        self.assertEqual(a['feature'],0);self.assertEqual(b['feature'],1)
        for t in [a,b]:
            for leaf in [t['left'],t['right']]:
                ids=leaf['indices'];p,k=modal(y[ids],e[ids]);np.testing.assert_array_equal(p,leaf['point'])
    def test_ticks_preserve_continuous_capture(self):
        D=np.array([40.,100.,250.]);known=np.array([100.,90.]);targets=np.array([[105,87],[110,85],[120,70]],float)
        y=np.column_stack([(targets[:,0]-known[0])/D,(known[1]-targets[:,1])/D]);p,k=modal(y,20/D)
        levels=np.column_stack([known[0]+p[0]*D,known[1]-p[1]*D]);continuous=np.all(abs(levels-targets)<=20+1e-9,axis=1)
        tick=np.round(levels/.25)*.25;rounded=np.all(abs(tick-targets)<=20+1e-9,axis=1)
        self.assertTrue(np.all(rounded[continuous]));self.assertTrue(np.all(p>=0))
    def test_label_poison_after_fit_and_constant_node(self):
        x=np.ones((60,11));y=np.zeros((60,2));t=fit(x,y,np.full(60,.1),'coverage_modal')
        self.assertNotIn('feature',t);a=predict(t,x[0])[0];y[:]=1e20;np.testing.assert_array_equal(a,predict(t,x[0])[0])

if __name__=='__main__':unittest.main()
