import unittest
import numpy as np
from .nq_n12_terminal import terminal_label

class TerminalTests(unittest.TestCase):
    def bars(self):return np.array([[0,100,101,99,300,1],[300,102,103,101,600,1],[1200,110,111,109,1500,1]],float)
    def test_exclude_pause_and_no_cross_pause_rv(self):
        a=self.bars();a=np.vstack([a,[600,1e10,1e10,0,900,1]])
        r=terminal_label(a,[0,300,1200],1,2,100)
        self.assertEqual(r['Y'],5);self.assertEqual(r['Q'],1);self.assertEqual(r['adjacent_pairs'],1)
    def test_missing_or_duplicate_terminal_and_late_availability(self):
        a=self.bars();self.assertIsNone(terminal_label(a[:-1],[0,300,1200],1,2,100))
        self.assertIsNone(terminal_label(np.vstack([a,a[-1]]),[0,300,1200],1,2,100))
        a[-1,4]+=1;self.assertIsNone(terminal_label(a,[0,300,1200],1,2,100))

if __name__=='__main__':unittest.main()
