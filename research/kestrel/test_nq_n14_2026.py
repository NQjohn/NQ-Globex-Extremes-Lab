import json
import unittest
from unittest.mock import patch
import numpy as np
import pandas as pd
from . import nq_n14_2026 as run
from . import nq_n14_2026_cases as cases_module
from .report_nq_n14_2026 import flags

class Authorized2026Tests(unittest.TestCase):
    def test_frozen_period_dst_and_good_friday(self):
        f=run.verify();self.assertEqual(len(f['test_dates']),155)
        self.assertEqual(f['test_dates'][0],'2026-01-02');self.assertEqual(f['test_dates'][-1],'2026-08-06')
        c=pd.read_csv(run.CAL).set_index('session')
        self.assertEqual(pd.Timestamp(c.loc['2026-03-06','start']).hour,23)
        self.assertEqual(pd.Timestamp(c.loc['2026-03-09','start']).hour,22)
        self.assertEqual(pd.Timestamp(c.loc['2026-04-03','end']).tz_convert('America/New_York').strftime('%H:%M'),'09:15')
        self.assertFalse(bool(c.loc['2026-01-19','verified']))

    def test_abstention_cannot_capture(self):
        r=dict(forecast=False,hit=[True,True],first_H_future=True,first_L_future=True,boundary=False,strict_joint=False)
        self.assertFalse(flags(r)['union']);self.assertFalse(flags(r)['future_union'])

    def test_poison_current_future_bars_cannot_change_prediction_inputs(self):
        # Poison only after midnight on one case, retaining its already known prefix.
        base=cases_module.cases();day='2026-02-02';pub=run.core.stamp(day,'00:00')
        read=pd.read_parquet
        def poisoned(path,*args,**kwargs):
            d=read(path,*args,**kwargs)
            if str(path)==str(run.NEW):
                d=d.copy();times=run.core.epoch_seconds(d.timestamp);ends=run.core.epoch_seconds(d.available_at)
                mask=(run.core.daykeys(times)==day)&(ends>pub)
                for col in ['open','high','low','close']:d.loc[mask,col]+=5000
            return d
        with patch.object(pd,'read_parquet',side_effect=poisoned):other=cases_module.cases()
        a=next(c for c in base if c['day']==day and c['clock']=='00:00');b=next(c for c in other if c['day']==day and c['clock']=='00:00')
        np.testing.assert_array_equal(a['features'],b['features']);np.testing.assert_array_equal(a['past'],b['past'])
        self.assertEqual(a['scale'],b['scale']);self.assertEqual(a['anchor'],b['anchor']);self.assertFalse(np.array_equal(a['target'],b['target']))

if __name__=='__main__':unittest.main()
