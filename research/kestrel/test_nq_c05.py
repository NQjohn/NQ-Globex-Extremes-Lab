import unittest
import numpy as np
from .nq_c05_projection import candle,snapshot
from .nq_c04_projection import decide


def fixture(a=100,b=110):
    z=[]
    for i in range(72):
        left,right=(0,48) if i<48 else (60,72) if i>=60 else (48,60)
        op=a+(b-a)*(i-left)/(right-left);cl=a+(b-a)*(i-left+1)/(right-left)
        z.append([i*300,1,op,max(op,cl)+1,min(op,cl)-1,cl,1,(i+1)*300])
    return np.array(z),[('H4',np.arange(48)*300,0,14400),('H1',np.arange(60,72)*300,18000,21600)]


class C05Tests(unittest.TestCase):
    def test_candles_formula_direction(self):
        a,iv=fixture();legs,r=snapshot(a,iv,21600,1,100,[140,80],[150,50],2)
        self.assertEqual([l['value'] for l in legs],[145,145]);self.assertEqual(r['projection']['levels'],[145,50])
        self.assertEqual([l['source_slots'] for l in legs],[48,12])
        a,iv=fixture(110,100);legs,r=snapshot(a,iv,21600,1,100,[130,70],[150,50],2)
        self.assertEqual([l['value'] for l in legs],[65,65]);self.assertEqual(r['projection']['levels'],[150,65])

    def test_missing_duplicate_roll_late_bounds(self):
        a,iv=fixture()
        for bad in [a[:-1],np.r_[a,a[-1:]],np.column_stack([a[:,:1],np.full((72,1),2),a[:,2:]])]:
            legs,r=snapshot(bad,iv,21600,1,100,[140,80],[150,50],2)
            self.assertEqual(legs,[]);self.assertEqual(r['projection']['levels'],r['placebo']['levels'])
        late=a.copy();late[-1,7]+=1
        self.assertIsNone(candle(late,iv[1][1],18000,21600,21600,1,'H1'))
        self.assertIsNone(candle(a,[],18000,21600,21600,1,'H1'))

    def test_zero_nan_inf_common(self):
        for x,y in [(100,100),(np.nan,110),(100,np.inf)]:
            a,iv=fixture(x,y)
            legs,r=snapshot(a,iv,21600,1,100,[140,80],[150,50],2)
            for m in r:self.assertEqual(r[m]['levels'],[150,50])
        a,iv=fixture();_,r=snapshot(a,iv,21600,1,np.inf,[140,80],[150,50],2)
        self.assertEqual(r['projection']['levels'],r['placebo']['levels'])

    def test_span_tick_and_fallback_status_inputs(self):
        for last,expected in [(140,[120,80]),(140.25,[130,80])]:
            legs=[dict(id=str(i),available_at=i,value=v) for i,v in enumerate([100,last])]
            self.assertEqual(decide(legs,20,[115,90],[130,80],2)['projection']['levels'],expected)

    def test_future_poison(self):
        a,iv=fixture();base=snapshot(a,iv,21600,1,100,[140,80],[150,50],2)
        future=np.array([[21600,1,1e9,1e10,-1e10,1e9,1,21900]])
        self.assertEqual(base,snapshot(np.r_[a,future],iv,21600,1,100,[140,80],[150,50],2))
        self.assertEqual(base,snapshot(a,iv,21600,1,100,[140,80],[150,50],2))

    def test_dst_intervals_and_driver_outcome_poison(self):
        import copy
        import pandas as pd
        from unittest.mock import patch
        from . import nq_c05 as driver
        from .nq_n03 import record
        for day in ['2024-03-08','2024-03-11','2024-11-04']:
            pub=driver.core.stamp(day,'00:00');start=driver.core.stamp(day,'18:00')
            iv=driver.intervals(dict(day=day,pub=pub),[(start,pub+17*3600)])
            self.assertEqual([len(v[1]) for v in iv],[48,12])
            self.assertEqual(pd.Timestamp(iv[0][2],unit='s',tz='UTC').tz_convert('America/New_York').hour,18)
            self.assertEqual(pd.Timestamp(iv[1][2],unit='s',tz='UTC').tz_convert('America/New_York').hour,23)
        day='2020-01-02';pub=driver.core.stamp(day,'00:00');start=driver.core.stamp(day,'18:00')
        a,_=fixture();a[:,[0,7]]+=start
        c=dict(day=day,pub=pub,end=pub+17*3600,clock='00:00',cohort='initial',contract=1,scale=100,anchor=110,past=np.array([140,80]),target_known=True,target=np.array([145,50]),first=np.array([pub+300,pub+600]),future_target=np.array([145,50]),post=np.empty((0,3)),calendar_verified=True,anchor_age_seconds=0)
        baseline=record(c,'marginal_sum',False,np.array([150,50]),None);baseline['raw_prediction']=None
        cal=pd.DataFrame([dict(session=day,start=pd.Timestamp(start,unit='s',tz='UTC').isoformat(),end=pd.Timestamp(c['end'],unit='s',tz='UTC').isoformat())])
        def run(case):
            saved={}
            with patch.object(driver,'verify'),patch.object(driver,'source',return_value={1:a}),patch.object(driver,'baseline_rows',return_value={day:baseline}),patch.object(driver,'cases',return_value=[case]),patch.object(driver.pd,'read_csv',return_value=cal.copy()),patch.object(driver.core,'digest',return_value='synthetic'),patch.object(driver.core,'save',side_effect=lambda p,x:saved.update({p.name:copy.deepcopy(x)})):
                driver.prepare()
            return saved['development.json']
        before=run(c);after=run({**c,'target_known':False,'target':np.array([1e9,-1e9]),'first':np.array([0,0]),'post':np.array([[0,1e9,-1e9]])})
        for x,y in zip(before,after):
            self.assertEqual(x['levels'],y['levels']);self.assertEqual(x['forecast'],y['forecast']);self.assertFalse(x['forecast']);self.assertFalse(x['joint'])


if __name__=='__main__':unittest.main()
