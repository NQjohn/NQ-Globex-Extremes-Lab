import unittest
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_n08_features import augmented,predict_raw,weekday_coordinates
from .nq_n03 import placement

class WeekdayTests(unittest.TestCase):
    def test_sunday_publication_is_monday_session(self):
        day='2024-03-11';pub=core.stamp(day,'18:00');local=pd.Timestamp(pub,unit='s',tz='UTC').tz_convert('America/New_York')
        self.assertEqual(local.weekday(),6);self.assertEqual(local.hour,18)
        np.testing.assert_array_equal(weekday_coordinates(day),[0,1]);self.assertFalse(np.array_equal(weekday_coordinates(day),weekday_coordinates(local.date().isoformat())))

    def test_dst_does_not_change_target_weekday(self):
        for before,after in [('2024-03-04','2024-03-11'),('2024-10-28','2024-11-04')]:
            a=pd.Timestamp(core.stamp(before,'18:00'),unit='s',tz='UTC');b=pd.Timestamp(core.stamp(after,'18:00'),unit='s',tz='UTC')
            self.assertNotEqual(a.hour,b.hour);np.testing.assert_array_equal(weekday_coordinates(before),weekday_coordinates(after))
            local=pd.Timestamp(core.stamp(after,'00:00'),unit='s',tz='UTC').tz_convert('America/New_York');self.assertEqual(local.date().isoformat(),after)

    def test_base_and_blank_and_current_label_poison(self):
        rng=np.random.default_rng(8);base=rng.normal(size=11);c=dict(day='2024-05-16',pub=100.,features=base,target=np.array([100,0]),y=np.ones(2))
        for kind in ['blank13','weekday13']:
            x=augmented(c,kind);np.testing.assert_array_equal(x[:11],base);self.assertEqual(x.shape,(13,))
            h=[dict(x=augmented({**c,'features':rng.normal(size=11)},kind),y=rng.normal(size=2),end=float(i)) for i in range(80)]
            a=predict_raw(h,c,kind);poison={**c,'target':np.array([1e12,-1e12]),'y':np.array([np.inf,np.nan]),'hod':-1e30,'lod':1e30}
            np.testing.assert_array_equal(a,predict_raw(h,poison,kind))
            with self.assertRaises(AssertionError):predict_raw(h+[dict(x=x,y=np.zeros(2),end=101.)],c,kind)
        np.testing.assert_array_equal(augmented(c,'blank13')[-2:],[0,0]);self.assertIsNone(augmented({**c,'features':None},'weekday13'))

    def test_placement_immutable_fixed_width(self):
        c=dict(anchor=100.,scale=80.,past=np.array([120.,90.]));residuals=[dict(error=np.array([i/100.,-.1])) for i in range(60)];raw=np.array([0.,0.])
        a,m=placement(raw,c,residuals);snapshot=a.copy();a[:]=1e9;b,n=placement(raw,c,residuals)
        np.testing.assert_array_equal(b,snapshot);self.assertEqual(m,n);np.testing.assert_array_equal((b+20)-(b-20),[40,40]);np.testing.assert_allclose(b*4,np.round(b*4))

if __name__=='__main__':unittest.main()
