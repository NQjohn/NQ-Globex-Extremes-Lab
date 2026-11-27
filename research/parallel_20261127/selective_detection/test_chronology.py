"""Extra synthetic chronology checks; no change to the registered execution."""
import unittest
from unittest.mock import patch
import numpy as np
from . import run


class ChronologyTests(unittest.TestCase):
    def test_score_bank_is_closed_day_normalized_and_ignores_truth(self):
        bank=[]
        for i in range(60):bank.append(dict(day=str(i),end=i,scores={('PATH',0):np.full(100,.1) if i<30 else np.array([.9])},truth='never read'))
        poison=dict(day='current',end=60,scores='poison')
        value,meta=run.threshold(bank+[poison],60,0,'PATH')
        self.assertEqual(value,.9);self.assertEqual(len(meta['days']),60);self.assertLess(meta['latest_end'],60)

    def test_fit_equal_day_weights_and_excludes_current_poison(self):
        days=[dict(day=str(i),end=i,known=True,side=np.array([0,0]),x=np.ones((2,14)),y=np.array([1,0])) for i in range(120)]
        future=dict(day='poison',end=120,known=True,side='poison',x='poison',y='poison')
        seen={}
        class Fake:
            def __init__(self,**kw):pass
            def fit(self,x,y,sample_weight):seen.update(x=x,y=y,w=sample_weight);return self
        with patch.object(run,'HistGradientBoostingClassifier',Fake):model,meta=run.fit(days+[future],120,0,'TIME')
        self.assertTrue(meta['ready']);self.assertEqual(meta['rows'],240);self.assertAlmostEqual(seen['w'].sum(),120);np.testing.assert_allclose(seen['w'],.5);self.assertFalse(seen['x'][:,3:].any());self.assertTrue(seen['x'][:,:3].all())


if __name__=='__main__':unittest.main()
