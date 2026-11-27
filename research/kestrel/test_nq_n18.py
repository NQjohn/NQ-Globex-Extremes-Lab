import unittest
import copy
import json
from unittest.mock import patch
import numpy as np
from .nq_n18_classifier import inputs,expand,fit,predict,TARGETS
from . import nq_n18 as driver
from .nq_n03 import record

def fixture(scale=30.,day='2020-01-02'):
    return dict(day=day,scale=scale,anchor=100.,past=np.array([110.,90.]),features=np.arange(11,dtype=float),target_known=True,target=np.array([130.,70.]),first=np.array([11.,9.]),pub=10.,end=20.)

class CandidateTests(unittest.TestCase):
    def test_grid_not_centered_on_truth_or_first(self):
        c=fixture();a=inputs(c);b=inputs({**c,'target':np.array([9999.,-9999.]),'first':np.array([999.,999.]),'post':'poison','target_known':False})
        for aa,bb in zip(a[0]+a[1],b[0]+b[1]):np.testing.assert_array_equal(aa,bb)
        for g in a[0]:np.testing.assert_allclose(g/.25,np.round(g/.25))
        self.assertTrue(np.all(a[0][0]>=110));self.assertTrue(np.all(a[0][1]<=90))

    def test_own_width_and_day_weight(self):
        a,b=fixture(30.),fixture(60.,'2020-01-03');x,w,y,counts,_=expand([a,b],21.)
        for j in range(2):
            n=len(inputs(a)[0][j]);self.assertAlmostEqual(w[j][:n].sum(),1.);self.assertAlmostEqual(w[j][n:].sum(),1.)
            np.testing.assert_array_equal(x[j][:n,-1],np.full(n,20/30))
            np.testing.assert_array_equal(x[j][n:,-1],np.full(len(x[j])-n,20/60))

    def test_future_and_boundary_labels(self):
        c=fixture();_,_,y,count,_=expand([c],21.)
        self.assertGreater(y['full_L'].sum(),0);self.assertEqual(y['future_L'].sum(),0);np.testing.assert_array_equal(y['full_H'],y['future_H'])
        c['first'][0]=10.;self.assertEqual(expand([c],21.)[2]['future_H'].sum(),0)

    def test_invalid_and_unclosed_label(self):
        for scale in [None,0.,-1.,np.nan]:self.assertIsNone(inputs({**fixture(),'scale':scale}))
        self.assertIsNone(inputs({**fixture(),'past':None}));self.assertIsNone(inputs({**fixture(),'features':np.zeros(10)}))
        with self.assertRaises(ValueError):expand([fixture()],20.)
        with self.assertRaises(ValueError):fit([fixture()],20.)

    def test_constant_model_lexicographic_tie(self):
        class Constant:
            def predict_proba(self,x):return np.full((len(x),2),.5)
        result=predict({k:Constant() for k in TARGETS},fixture())
        for pair in result[0].values():np.testing.assert_array_equal(pair,[110.,-30.])

    def test_driver_monthly_fence_fallback_and_current_outcome_poison(self):
        cc=[]
        for day in ['2020-01-02','2020-01-03','2020-02-03']:
            c=fixture(day=day);pub=driver.core.stamp(day,'00:00');c.update(pub=pub,end=pub+17*3600,clock='00:00',cohort='initial',contract=1,first=np.array([pub+300,pub-300]),future_target=np.array([130.,70.]),post=np.empty((0,3)),calendar_verified=True,anchor_age_seconds=0)
            cc.append(c)
        references=[record(c,'marginal_sum',i!=1,np.array([110.,90.]),None) for i,c in enumerate(cc)]
        class Constant:
            def predict_proba(self,x):return np.full((len(x),2),.5)
        def run(cases):
            saved={};calls=[]
            def fakefit(history,cutoff):
                self.assertTrue(all(c['end']<cutoff for c in history));calls.append([c['day'] for c in history])
                active=bool(history);return ({k:Constant() for k in TARGETS} if active else None),dict(cutoff=cutoff,latest_end=history[-1]['end'] if history else None,fit_days=calls[-1],models_ready=active,reason=None if active else 'warmup')
            with patch.object(driver,'verify',return_value=None),patch.object(driver,'cases',return_value=cases),patch.object(driver.Path,'read_text',return_value=json.dumps(references)),patch.object(driver.classifier,'fit',side_effect=fakefit),patch.object(driver.core,'digest',return_value='synthetic_freeze'),patch.object(driver.core,'save',side_effect=lambda p,x:saved.update({str(p):copy.deepcopy(x)})):
                driver.prepare()
            self.assertEqual(calls,[[],['2020-01-02','2020-01-03']]);return saved
        a=run(cc);poison=copy.deepcopy(cc);poison[-1].update(target=np.array([9999.,-9999.]),first=np.array([0.,0.]),post=np.array([[0.,99999.,-99999.]]))
        b=run(poison)
        rows=a[str(driver.PRIVATE/'development.json')];other=b[str(driver.PRIVATE/'development.json')]
        for x,y in zip(rows,other):
            self.assertEqual(x['levels'],y['levels']);self.assertEqual(x['forecast'],y['forecast'])
        january=[r for r in rows if r['day']=='2020-01-03' and r['method']!='reference11'];self.assertTrue(all(r['common_fallback'] and not r['forecast'] for r in january))
        february=[r for r in rows if r['day']=='2020-02-03' and r['method']!='reference11'];self.assertTrue(all(not r['common_fallback'] and r['forecast'] for r in february))

if __name__=='__main__':unittest.main()
