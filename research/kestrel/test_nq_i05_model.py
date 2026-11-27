from copy import deepcopy
import unittest
import numpy as np
from . import nq_i05 as run
from . import nq_i02_model as model
from .nq_i05_features import build_candidates


def fake_models(cutoff):
    base=dict(mean=[0.]*9,scale=[1.]*9,beta=[0.]+[0.]*9,prior=.5);cal=dict(beta=[0.,1.],prior=.5)
    models={s:dict(base=deepcopy(base),calibration=deepcopy(cal)) for s in ['H','L']};meta={s:{stage:dict(cutoff=cutoff,latest_end=cutoff-1,ready=True) for stage in ['base','calibration']} for s in ['H','L']}
    return models,meta


class ModelTests(unittest.TestCase):
    def test_real_driver_score_and_policy_poison(self):
        t=np.array([0,60,120,180]);v=np.array([[0,10,12,9,11,5,60],[60,11,12,9,10,6,120],[120,10,13,8,10,8,180],[180,10,14,7,11,9,240]],float)
        def day(values):
            rr,first,clock,q=build_candidates(values,t,0,4000,100,{0:5});return dict(day='2020-01-02',start=0.,end=4000.,target_known=True,target=[14,7],first=[180,180],first1m=[180,180],candidates=rr,first_candidate=first,clock12=clock)
        original=day(v);poison=v.copy();poison[2:,1:6]=[50,80,30,40,900];other=day(poison);other.update(target=[99999,-99999],first=[-1,-1],target_known=False)
        for r in other['candidates']:r.update(y=999,current_final_quality='poison',day_event_total=9999)
        models,meta=fake_models(0);a=run.score_day(original,models,meta);b=run.score_day(other,models,meta)
        self.assertEqual(run.policy(a,'temporal',.5),run.policy(b,'temporal',.5));self.assertEqual(len(run.policy(a,'temporal',.5)),2)
        self.assertEqual(run.policy(a,'first_candidate',.5),run.policy(b,'first_candidate',.5))
        for r in run.policy(b,'temporal',.5).values():self.assertFalse(any(k in r for k in ['y','target','first','current_final_quality','day_event_total']))
        saved=deepcopy(run.policy(a,'temporal',.5));a['candidates'][0]['center']=888;self.assertNotEqual(saved['H']['center'],888)

    def test_monthly_driver_and_no_current_calibration_rows(self):
        days=[dict(day=d,start=t,end=t+100,candidates=[],target_known=True) for d,t in [('2020-01-02',0),('2020-01-03',200),('2020-02-03',400)]];calls=[]
        def fit(all_days,scored,cutoff):
            self.assertTrue(all(d['end']<cutoff for d in scored));calls.append((cutoff,[d['day'] for d in scored]));return fake_models(cutoff)
        scored,fits,final=run.prequential(days,fit)
        self.assertEqual(len(fits),2);self.assertEqual(calls[1][1],['2020-01-02','2020-01-03']);self.assertEqual(calls[-1][0],run.FINAL_CUTOFF)
        with self.assertRaises(AssertionError):run.prequential(list(reversed(days)),fit)

    def test_weight_and_unready_calibration(self):
        from .test_nq_i02_model import days
        pool=model.pool_days(days(),'H',100000);x,y,w,pos,neg=model.arrays(pool,False)
        self.assertAlmostEqual(w.sum(),140.)
        self.assertIsNone(model.calibrated(None,.9))

    def test_summary_adapter_keeps_original_day_count(self):
        row=dict(day='2026-01-02',method='temporal',target_known=False,minute_clock_certifiable=False,signals={})
        result=run.summarize([row],'temporal')
        self.assertEqual(result['sessions'],1);self.assertEqual(result['signals'],0);self.assertEqual(result['captures']['joint'],0)

    def test_summary_one_signal_all155_days_kept(self):
        day=dict(target_known=True,target=[12.,9.],first=[0.,0.],first1m=[0.,0.],end=4000.)
        signal=dict(side='H',emitted_at=60.,center=12.,current_close=11.,event=dict(kind='synthetic'))
        ss=run.enrich(day,{'H':signal},np.empty((0,8)))
        rows=[dict(day=str(i),method='temporal',target_known=i==0,minute_clock_certifiable=i==0,signals=ss if i==0 else {}) for i in range(155)]
        result=run.summarize(rows,'temporal')
        self.assertEqual(result['sessions'],155);self.assertEqual(result['signals'],1);self.assertEqual(result['captures']['H'],1);self.assertEqual(result['captures']['joint'],0);self.assertEqual(result['unknown_days'],154)


if __name__=='__main__':unittest.main()
