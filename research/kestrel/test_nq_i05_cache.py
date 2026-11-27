import unittest
import numpy as np
from .nq_i05_cache import interval_mask


class CacheTests(unittest.TestCase):
    def test_half_open_calendar_and_contracts(self):
        starts=np.array([0,120,300]);ends=np.array([60,180,360]);contracts=np.array([1,1,2])
        t=np.array([-1,0,59,60,120,179,180,300,359,360]);cid=np.array([1,1,1,1,1,2,1,1,2,2])
        self.assertEqual(interval_mask(t,cid,starts,ends,contracts).tolist(),[False,True,True,False,True,False,False,False,True,False])


if __name__=='__main__':unittest.main()
