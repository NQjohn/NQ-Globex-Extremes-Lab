from copy import deepcopy
import itertools
import unittest
import numpy as np
from .nq_i08 import modal,project,forecast,fit_action


class ModalTests(unittest.TestCase):
    def test_variable_D20_zeros_independent_rectangle_enumeration(self):
        rng=np.random.default_rng(10826)
        for k in range(50):
            scales=rng.choice([50.,100.,200.],8);ext=rng.integers(0,161,(8,2)).astype(float);ext[:2]=0;y=ext/scales[:,None];e=20/scales;point,mass=modal(y,e)
            # Independent exhaustive lower-corner characterization, no solver grid.
            xs=sorted(set([0.]+[max(0.,(ext[i,0]-20)/scales[i]) for i in range(8)]));ys=sorted(set([0.]+[max(0.,(ext[i,1]-20)/scales[i]) for i in range(8)]));brute=[]
            for a,b in itertools.product(xs,ys):brute.append((int(np.all(abs(scales[:,None]*[a,b]-ext)<=20+1e-8,axis=1).sum()),a,b))
            best=min(brute,key=lambda r:(-r[0],r[1],r[2]));self.assertEqual(mass,best[0]);np.testing.assert_allclose(point,best[1:],atol=1e-12)

    def test_guard_tick_and_common_replay(self):
        self.assertEqual(project([.00125,.00125],1000.,900.,100.),[1000.,900.])
        centers=project([.3,.3],1000.,900.,100.);self.assertEqual(centers,[1030.,870.]);self.assertTrue(np.all(abs(np.array(centers)-[1010.,850.])<=20))
        for point in [[float('nan'),0.],[float('inf'),0.],[0.,100.]]:self.assertIsNone(project(point,1000.,900.,100.))
        snap=dict(published=True,high=1000.,low=900.);r,status=forecast(snap,100.,None,[1010.,890.]);self.assertEqual(r,{'R':[1000.,900.],'U':[1000.,900.],'M':[1000.,900.]})
        r,status=forecast(snap,100.,[.1,.1],[1010.,890.]);self.assertEqual(r['U'],[1010.,890.]);self.assertEqual(r['M'],[1010.,890.]);self.assertEqual(len(r['M']),2)

    def test_closed_pool_and_future_poison(self):
        days=[dict(day=str(i),end=i*100.,scale=100.,y=[0.,0.],target=[100.,90.],snapshot=dict(features=[0.]*5,high=100.,low=90.)) for i in range(120)]
        future=dict(day='future',end=100000.,y='poison',snapshot='poison');a,m=fit_action(days+[future],100000.);self.assertEqual(len(m['fit_days']),120);self.assertEqual(a,[0.,0.]);self.assertNotIn('future',m['fit_days'])
        snap=dict(published=True,high=100.,low=90.,target='poison',first='poison');r,_=forecast(snap,100.,a,[100.,90.]);snap.update(target=999,first=-1,final_quality=False);self.assertEqual(r,forecast(snap,100.,a,[100.,90.])[0])


if __name__=='__main__':unittest.main()
