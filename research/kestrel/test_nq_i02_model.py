import unittest
import numpy as np
from .nq_i02_model import fit_base,fit_calibration,predict_base,calibrated,select_signals,pool_days,arrays


def days(n=140):
    return [dict(day=str(i),end=i*100+90,target_known=True,candidates=[dict(side=s,y=int((i+j)%2),features=[float((i+j)%5)]*9,emitted_at=i*100+50,raw=.2 if(i+j)%2==0 else .8,base_latest_end=i*100-1,base_cutoff=i*100) for s in ['H','L'] for j in range(1+i%3)]) for i in range(n)]


class ModelTests(unittest.TestCase):
    def test_day_weights_and_future_pool(self):
        d=days();p=pool_days(d,'H',100000);x,y,w,pos,neg=arrays(p,False);cursor=0
        for day,rr in p:self.assertAlmostEqual(sum(w[cursor:cursor+len(rr)]),1);cursor+=len(rr)
        self.assertAlmostEqual(sum(w),140)
        d.append(dict(day='future',end=1e9,target_known=True,candidates='poison'))
        self.assertEqual(len(pool_days(d,'H',100000)),140)

    def test_base_future_labels_ignored_and_finite(self):
        d=days();model,meta=fit_base(d,'H',100000);self.assertTrue(meta['ready'])
        other,othermeta=fit_base(d+[dict(day='future',end=1e9,target_known=True,candidates='poison')],'H',100000)
        self.assertEqual(model,other);self.assertEqual(meta,othermeta)
        self.assertTrue(0<predict_base(model,[1.]*9)<1);self.assertIsNone(predict_base(model,None))

    def test_prequential_calibration_and_monotonicity(self):
        model,meta=fit_calibration(days(),'H',100000);self.assertTrue(meta['ready']);self.assertGreaterEqual(model['beta'][1],0)
        self.assertLessEqual(calibrated(model,.2),calibrated(model,.8))
        bad=days();bad[-1]['candidates'][0]['base_latest_end']=1e9
        with self.assertRaises(AssertionError):fit_calibration(bad,'H',100000)

    def test_first_crossing_cap_and_no_final_count_input(self):
        r=[dict(side='H',emitted_at=10,probability=.49,center=100),dict(side='H',emitted_at=20,probability=.65,center=110),dict(side='H',emitted_at=30,probability=.99,center=999),dict(side='L',emitted_at=20,probability=.7,center=90)]
        a=select_signals(r,.65,10000);self.assertEqual(a['H']['center'],110);self.assertEqual(len(a),2)
        for row in r:row.update(y=999,day_final_total=999)
        clean=select_signals(r,.65,10000)
        self.assertEqual({s:z['center'] for s,z in a.items()},{s:z['center'] for s,z in clean.items()})
        self.assertTrue(all('y' not in z and 'day_final_total' not in z for z in clean.values()))
        self.assertFalse(select_signals(r,.65,3600))
        r[1]['center']=999;self.assertEqual(a['H']['center'],110)

    def test_driver_monthly_and_calibration_fences(self):
        import copy,json
        from unittest.mock import patch
        from . import nq_i02 as driver
        data=[]
        for day in ['2020-01-02','2020-01-03','2020-02-03']:
            start=driver.core.stamp(day,'18:00');pub=start+6*3600
            data.append(dict(day=day,start=start,end=start+23*3600,target_known=True,clock12={},candidates=[dict(side=s,features=[1.]*9,y=1,center=100,current_close=95,emitted_at=pub) for s in ['H','L']]))
        def execute(days):
            saved={};cutoffs=[]
            def fakebundle(all_days,scored,cutoff):
                self.assertTrue(all(d['end']<cutoff for d in scored));cutoffs.append(cutoff)
                past=[d for d in all_days if d['end']<cutoff];latest=max((d['end'] for d in past),default=None)
                base=dict(beta=[0.]*10,mean=[0.]*9,scale=[1.]*9,prior=.5) if past else None
                calib=dict(beta=[0.,1.],prior=.5) if past else None
                return {s:dict(base=base,calibration=calib) for s in ['H','L']},{s:dict(base=dict(cutoff=cutoff,latest_end=latest,ready=bool(past)),calibration=dict(cutoff=cutoff,latest_end=latest,ready=bool(past),prior=.5)) for s in ['H','L']}
            with patch.object(driver,'verify'),patch.object(driver.Path,'read_text',return_value=json.dumps(days)),patch.object(driver,'bundle',side_effect=fakebundle),patch.object(driver.core,'digest',return_value='synthetic'),patch.object(driver.core,'save',side_effect=lambda p,x:saved.update({p.name:copy.deepcopy(x)})):
                driver.prepare()
            self.assertEqual(cutoffs,[data[0]['start'],data[2]['start'],driver.FINAL_CUTOFF]);return saved
        before=execute(data);changed=copy.deepcopy(data)
        for r in changed[-1]['candidates']:r.update(y=0,day_final_total=999)
        after=execute(changed)
        for x,y in zip(before['prequential_scores.json'][-1]['candidates'],after['prequential_scores.json'][-1]['candidates']):self.assertEqual((x['raw'],x['probability']),(y['raw'],y['probability']))


if __name__=='__main__':unittest.main()
