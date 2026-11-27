import unittest
import numpy as np
from .nq_n06_features import aggregate

def source(i,contract=1):
    return dict(day=str(i),known=True,end=float(i),available_at=float(i),contract=contract,open_contract=contract,close_contract=contract,
        open=100. if contract==1 else 10000.,close=101. if contract==1 else 10001.,range=10.)

class MultidayTests(unittest.TestCase):
    def test_roll_gap_never_enters_intraday_sums(self):
        rr=[source(i,1 if i<11 else 2) for i in range(1,21)];a=aggregate(rr,25,10.)
        np.testing.assert_array_equal(a['extra'],[1.,.5,2.]);self.assertEqual(len(set(a['source_contracts'])),2)
        bad=[{**r,'close_contract':3} for r in rr]
        with self.assertRaises(AssertionError):aggregate(bad,25,10.)

    def test_current_day_and_unknown_sessions_never_enter(self):
        rr=[source(i) for i in range(1,21)]+[{**source(21), 'known':False,'close':1e9},{**source(30),'close':1e10}]
        a=aggregate(rr,25,10.);b=aggregate(rr,29,10.)
        np.testing.assert_array_equal(a['extra'],b['extra']);self.assertEqual(a['max_source_session_end'],20)
        self.assertEqual(a['source_days'],[str(i) for i in range(1,21)])
        self.assertIsNone(aggregate(rr,10))

    def test_exact_cutoff_excluded_and_D20_parity(self):
        rr=[source(i) for i in range(1,21)]+[{**source(25),'range':1000.}]
        self.assertNotIn('25',aggregate(rr,25,10.)['source_days'])
        self.assertIn('25',aggregate(rr,26,10.)['source_days'])
        with self.assertRaises(AssertionError):aggregate(rr,25,11.)

if __name__=='__main__':unittest.main()
