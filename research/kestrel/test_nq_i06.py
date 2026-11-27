from copy import deepcopy
import unittest
from .nq_i06_policy import decision,publish
from .nq_i06_labels import closed_targets,prediction_day,training_day


def fixture():
    rows=[dict(side='H',emitted_at=60.*(i+1),center=100.,current_close=99.,event=dict(kind='synthetic'),features=[0.]*9,y=y,probability=p) for i,(y,p) in enumerate(zip([0,1,0,1],[.1,.8,.7,.6]))]
    return dict(day='2020-01-02',start=0.,end=10000.,contract=1,target_known=True,target=[100,90],first=[0,0],first1m=[0,0],candidates=rows)


class ContinuationTests(unittest.TestCase):
    def test_strict_future_next_and_policy_not_oracle(self):
        d=fixture();y,indices=closed_targets(d,20000);self.assertEqual(y,[1,0,1,0]);self.assertEqual(indices,[1,2,3,None])
        previous=prediction_day(d)
        for r,q in zip(previous['candidates'],[.2,.5,.3,.9]):r['probability']=q
        y,indices=closed_targets(d,20000,previous);self.assertEqual(indices,[1,2,None,None]);self.assertEqual(y,[1,0,0,0]);self.assertNotEqual(y[2],d['candidates'][3]['y']);self.assertNotEqual(y[1],max(r['y'] for r in d['candidates'][2:]))
        with self.assertRaises(AssertionError):closed_targets(d,10000)

    def test_fallback_and_no_future_last_candidate(self):
        self.assertEqual(decision(.3,.2,.4,2,60,10000),(False,'comparison2'))
        self.assertEqual(decision(.3,.2,None,2,60,10000),(True,'fallback1'))
        self.assertEqual(decision(None,None,None,2,60,10000),(True,'fallback0'))
        self.assertEqual(decision(.2,.8,.9,2,6400,10000),(True,'terminal'))
        self.assertEqual(decision(.2,.8,.9,2,6401,10000),(False,'after_cutoff'))
        d=prediction_day(fixture())
        for r in d['candidates']:r.update(probability=.9,q1_probability=.9,is_last_candidate=True)
        self.assertEqual(publish(d).signals,{})

    def test_poison_labels_future_and_immutability_cap(self):
        d=prediction_day(fixture())
        for r in d['candidates']:r.update(probability=.2,q1_probability=.2)
        state=publish(d);saved=deepcopy(state.signals)
        poisoned=deepcopy(d)
        for r in poisoned['candidates']:
            r.update(y=999,continuation_index=999,target=999,first=999,current_quality='poison')
            if r['emitted_at']>120:r.update(center=900.,current_close=900.,probability=.99)
        self.assertEqual(saved['H']['emitted_at'],120.)
        self.assertEqual(saved,publish(poisoned).signals);d['candidates'][1]['event']['changed']=True;self.assertEqual(saved,state.signals)
        other=deepcopy(d['candidates'][0]);other.update(side='L',center=90.,current_close=91.,p_emit=.9);d['candidates'].insert(1,other)
        self.assertEqual(len(publish(d).signals),2)
        for r in saved.values():self.assertFalse(any(k in r for k in ['y','continuation_index','target','first']))

    def test_inference_has_no_outcomes_and_separate_p_emit(self):
        d=fixture();training=training_day(d,20000);pred=prediction_day(d)
        self.assertFalse(any(k in pred for k in ['target','first','target_known']));self.assertTrue(all(r['y'] is None for r in pred['candidates']));self.assertEqual(training['candidates'][0]['y'],1);self.assertEqual(training['candidates'][0]['p_emit'],.1)

    def test_real_scoring_driver_and_monthly_causality(self):
        from . import nq_i06 as run
        from .test_nq_i05_model import fake_models
        source=fixture();models,meta=fake_models(0)
        a=run.base.score_day(prediction_day(source),models,meta)
        poisoned=deepcopy(source);poisoned.update(target_known=False,target=[9999,-9999],first=[9999,9999])
        for r in poisoned['candidates']:
            r['y']=999
            if r['emitted_at']>120:r.update(center=900.,current_close=900.,probability=.99)
        b=run.base.score_day(prediction_day(poisoned),models,meta)
        self.assertEqual(publish(a,1).signals,publish(b,1).signals)
        days=[dict(day=d,start=t,end=t+100,contract=1,candidates=[],target_known=True) for d,t in [('2020-01-02',0),('2020-01-03',200),('2020-02-03',400)]];calls=[]
        def fit(all_days,scored,cutoff):
            self.assertTrue(all(d['end']<cutoff for d in scored));calls.append((cutoff,len(scored)));return fake_models(cutoff)
        scored,archive,final=run.prequential(days,1,fit)
        self.assertEqual(calls,[(0,0),(400,2),(run.FINAL,3)]);self.assertEqual(len(archive),2)


if __name__=='__main__':unittest.main()
