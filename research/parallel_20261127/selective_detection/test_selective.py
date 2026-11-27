import unittest
from copy import deepcopy
import numpy as np
from .features import candidates,closed_pool,weighted_quantile


class FeaturesTests(unittest.TestCase):
    def test_prefix_future_poison_and_current_close(self):
        t=np.arange(90,dtype=float)*60;a=np.array([[v,100.,101.,99.,100.,10.,v+60] for v in t]);r,_=candidates(a,t,0,10000,100.,{})
        old=[x for x in r if x['pub']<=3600];b=a.copy();b[b[:,0]>=3600,1:]=np.nan;s,q=candidates(b,t,0,10000,100.,{})
        self.assertEqual(old,[x for x in s if x['pub']<=3600]);self.assertTrue(q['prefix_broken']);self.assertTrue(all(x['center']==100. for x in old));self.assertTrue(all(len(x['x'])==14 for x in old))
        self.assertTrue(all(x['x'][-1]==0 and x['x'][-2]==0 for x in old))

    def test_closed_pool_and_weighted_quantile(self):
        days=[dict(end=i,known=True,side=np.array([0])) for i in range(130)]
        self.assertEqual(len(closed_pool(days,120,0)),120);self.assertLess(max(d['end'] for d in closed_pool(days,120,0)),120)
        self.assertEqual(weighted_quantile([.1,.2,.9],[1,1,1],.99),.9)
        self.assertFalse(.9>weighted_quantile([.9,.9],[1,1],.99))

    def test_symmetry_and_pause_window(self):
        t=np.arange(90,dtype=float)*60;c=100+np.arange(90)*.25;a=np.array([[v,z,z+.25,z-.25,z,10.,v+60] for v,z in zip(t,c)]);r,_=candidates(a,t,0,10000,100.,{})
        b=a.copy();b[:,1]=300-a[:,1];b[:,2]=300-a[:,3];b[:,3]=300-a[:,2];b[:,4]=300-a[:,4];s,_=candidates(b,t,0,10000,100.,{})
        hh=[x for x in r if x['side']==0];ll=[x for x in s if x['side']==1];self.assertEqual(len(hh),len(ll));np.testing.assert_allclose([x['x'] for x in hh],[x['x'] for x in ll],atol=1e-12)
        tt=t.copy();tt[40:]+=3600;a[:,0]=tt;a[:,6]=tt+60;r,_=candidates(a,tt,0,20000,100.,{});self.assertFalse(any(tt[40]+60<=x['pub']<=tt[69]+60 for x in r))


if __name__=='__main__':unittest.main()
