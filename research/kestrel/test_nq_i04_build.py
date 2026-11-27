import unittest
import pandas as pd
from .nq_i04_build import aggregate


class AggregateTests(unittest.TestCase):
    def test_rowgroup_split_parity_and_future(self):
        d=pd.DataFrame(dict(ts_event=pd.to_datetime(['2026-01-02T00:00:01Z','2026-01-02T00:00:50Z','2026-01-02T00:01:01Z']),instrument_id=[1]*3,symbol=['NQH6']*3,open=[10,11,20],high=[12,14,22],low=[9,10,19],close=[11,13,21],volume=[2,3,8]))
        full=aggregate(d);split=aggregate(pd.concat([aggregate(d.iloc[:1]),aggregate(d.iloc[1:])]),True)
        pd.testing.assert_frame_equal(full,split)
        self.assertEqual(full.iloc[0].volume,5);self.assertEqual(full.iloc[0]['close'],13)
        d.loc[2,['high','close','volume']]=999
        pd.testing.assert_frame_equal(full.iloc[:1],aggregate(d).iloc[:1])


if __name__=='__main__':unittest.main()
