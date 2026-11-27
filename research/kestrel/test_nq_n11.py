import unittest
import numpy as np
from .nq_n11 import support

class ReferenceTests(unittest.TestCase):
    def test_contract_time_and_current_target_poison(self):
        history=[dict(day=str(i),contract=1,end=i,target=[100+i,90-i]) for i in range(1,21)]
        c=dict(day='today',contract=1,pub=30,clock='00:00',past=[125,92])
        a=support(history,c)
        self.assertEqual(a,support(history,{**c,'target':[1e20,-1e20],'first':[1e20,1e20],'target_known':False}))
        self.assertEqual(a,support(history+[dict(day='future',contract=1,end=99,target=[1e20,-1e20]),dict(day='other',contract=2,end=21,target=[1e20,-1e20])],c))
        self.assertEqual({r['window'] for r in a[0]},{1,5,20,'prefix'})
        for h,l in a[1]:self.assertGreaterEqual(h,l)
    def test_no_current_prefix_at18_and_unavailable_windows(self):
        c=dict(day='today',contract=1,pub=30,clock='18:00',past=[125,92])
        self.assertEqual(support([],c),([],[]))
        history=[dict(day='old',contract=1,end=10,target=[100,90])]
        refs,pairs=support(history,c);self.assertEqual(len(refs),2);self.assertEqual(pairs,[(100.,90.)])

if __name__=='__main__':unittest.main()
