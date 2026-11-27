import unittest
import numpy as np
from .nq_i03_support import catalogue


class SupportTests(unittest.TestCase):
    def test_prefix_poison_and_strict_records(self):
        a=np.array([[0,1,10,12,9,11,5,300],[300,1,11,12,9,10,5,600],[600,1,10,13,8,12,5,900]],dtype=float)
        r,q=catalogue(a,[0,300,600],600,'test')
        poisoned=a.copy();poisoned[2,2:7]=999
        self.assertEqual(r,catalogue(poisoned,[0,300,600],600,'test')[0])
        self.assertEqual(len(r['records']),2);self.assertEqual(len(r['all_closes']),4)
        self.assertEqual(q['complete_prefix_closes'],2)

    def test_gap_and_unavailable_break_prefix(self):
        a=np.array([[0,1,10,12,9,11,5,300],[600,1,10,13,8,12,5,900]],dtype=float)
        r,q=catalogue(a,[0,300,600],900,'test');self.assertTrue(q['prefix_broken']);self.assertEqual(len(r['all_closes']),2)
        a[0,7]=301;r,q=catalogue(a,[0,600],900,'test');self.assertEqual(r['all_closes'],[])
        with self.assertRaises(AssertionError):catalogue(np.vstack([a,a[0]]),[0,600],900,'test')


if __name__=='__main__':unittest.main()
