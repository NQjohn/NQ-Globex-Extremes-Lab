import unittest
import numpy as np
from . import nq_c05_2026 as adapter
from .test_nq_c05 import fixture


class AdapterTests(unittest.TestCase):
    def test_equivalence_and_current_label_poison(self):
        day='2026-03-09';pub=adapter.core.stamp(day,'00:00');start=adapter.core.stamp(day,'18:00')
        a,_=fixture();a[:,[0,7]]+=start
        c=dict(day=day,pub=pub,contract=1,scale=100,past=np.array([140,80]),target=np.array([145,50]),target_known=True,first=np.array([pub+300,pub+600]),post='unused')
        spans=[(start,pub+17*3600)];base=[150,50]
        got=adapter.query(c,a,spans,base)
        expected=adapter.original.snapshot(a,adapter.original.intervals(c,spans),pub,1,100,c['past'],base,__import__('datetime').date.fromisoformat(day).toordinal())
        self.assertEqual(got,expected)
        self.assertEqual(got,adapter.query({**c,'target_known':False,'target':None,'first':None,'post':None},a,spans,base))
        future=np.array([[pub,1,1e9,1e10,-1e10,1e9,1,pub+300]])
        self.assertEqual(got,adapter.query(c,np.r_[a,future],spans,base))


if __name__=='__main__':unittest.main()
