import unittest
import numpy as np
from .nq_n09_volume import prefix_volume,relative_volume

class VolumePrefixTests(unittest.TestCase):
    def test_future_prices_irrelevant_and_future_volume_poison_ignored(self):
        a=np.column_stack([np.arange(0,21600,300),np.ones(72)*10,np.arange(300,21900,300),np.ones(72)])
        p=prefix_volume(a,21600,0,1);self.assertEqual(p['total'],720)
        future=np.array([[21600,1e30,21900,1],[21000,1e30,21300,2]])
        self.assertEqual(prefix_volume(np.vstack([a,future]),21600,0,1),p)

    def test_no_zero_filling_and_zero_volume_is_observation(self):
        a=np.column_stack([np.arange(0,21600,300),np.ones(72),np.arange(300,21900,300),np.ones(72)])
        self.assertFalse(prefix_volume(a[:-1],21600,0,1)['available']);a[:,1]=0
        r=prefix_volume(a,21600,0,1);self.assertEqual(r['total'],0);self.assertFalse(r['available'])

    def test_normalizer_is_past_only_and_never_current_or_future(self):
        past=[dict(day=str(i),publication=float(i),available=True,total=100.,max_source_available_at=float(i)) for i in range(20)]
        current=dict(available=True,total=200.)
        p,meta=relative_volume(current,past+[dict(day='future',publication=1000.,available=True,total=1e30,max_source_available_at=1000.)],25.)
        self.assertAlmostEqual(p,np.log(2));self.assertEqual(meta['normalizer_n'],20);self.assertLess(meta['normalizer_latest_available_at'],25)
        self.assertIsNone(relative_volume(current,past[:10],25.)[0])

if __name__=='__main__':unittest.main()
