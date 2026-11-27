import unittest
import copy
import numpy as np
from .nq_i02_features import candidate


class FeatureTests(unittest.TestCase):
    def test_nine_prefix_inputs_and_latest_observed_age(self):
        e=dict(available_at=600,reference_available_at=0,sweep_start=300,reference=110,horizon=1,effort_ratio=2)
        r=candidate('H',e,600,0,10000,100,{'H':120,'L':90},{'H':600,'L':300},100,True)
        self.assertEqual(len(r['features']),9);self.assertEqual(r['features'][1],0);self.assertEqual(r['features'][2],.2);self.assertEqual(r['features'][3],.1)
        e['reference']=999
        self.assertEqual(r['event']['reference'],110)

    def test_unavailable_prefix_scale_and_volume_mask(self):
        e=dict(available_at=600,reference_available_at=0,sweep_start=300,reference=110,horizon=1,effort_ratio=None)
        args=['H',e,600,0,10000,100,{'H':120,'L':90},{'H':300,'L':300},100]
        r=candidate(*args,True);self.assertEqual(r['features'][4:6],[0,0])
        self.assertIsNone(candidate(*args,False)['features'])
        args[5]=np.nan;self.assertIsNone(candidate(*args,True)['features'])

    def test_no_final_fields_or_event_total_and_future_age_fence(self):
        e=dict(available_at=600,reference_available_at=0,sweep_start=300,reference=110,horizon=1,effort_ratio=2)
        args=['H',e,600,0,10000,100,{'H':120,'L':90},{'H':300,'L':300},100,True]
        a=candidate(*args)
        for future in [dict(target=1e9,first=0,day_final_event_total=999),dict(target=-1e9,first=99999,day_final_event_total=1)]:
            changed=copy.deepcopy(args);changed[1].update(future)
            self.assertEqual(a['features'],candidate(*changed)['features'])
        args[7]={'H':900,'L':300}
        with self.assertRaises(ValueError):candidate(*args)


if __name__=='__main__':unittest.main()
