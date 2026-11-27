import unittest
import numpy as np
from .nq_i04_support import candidates


class MinuteSupportTests(unittest.TestCase):
    def test_records_future_poison_and_gap(self):
        v=np.array([[0,10,12,9,11,5,60],[60,11,12,9,10,5,120],[120,10,13,8,12,5,180]],dtype=float);t=np.array([0,60,120])
        a,_,_=candidates(v,t,120,'x');p=v.copy();p[2,1:6]=999
        self.assertEqual(a,candidates(p,t,120,'x')[0]);self.assertEqual(len(a['records']),2);self.assertEqual(len(a['all_closes']),4)
        p[1,:]=np.nan;b,_,q=candidates(p,t,180,'x');self.assertEqual(len(b['all_closes']),2);self.assertTrue(q['prefix_broken'])


if __name__=='__main__':unittest.main()
