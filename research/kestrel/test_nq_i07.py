from copy import deepcopy
import unittest
import numpy as np
from .nq_i07_snapshot import snapshot,levels


class SnapshotTests(unittest.TestCase):
    def test_real_builder_excludes_open0925_and_opposite_future(self):
        from . import nq_i07 as run
        pub=run.core.stamp('2021-01-05','09:25');expected=pub+np.array([-120.,-60.,0.,60.]);v=np.array([[pub-120,100,102,99,101,10,pub-60],[pub-60,101,103,100,102,11,pub],[pub,102,999,1,800,12,pub+60],[pub+60,800,1000,1,900,15,pub+120]],float)
        class Constant:
            def __init__(self,value):self.value=value
            def predict(self,x):return np.full(len(x),self.value)
        models={'U':[Constant(.1),Constant(.1)],'P':[Constant(.2),Constant(.2)]}
        def output(case):
            snap=run.prefix_snapshot(case['bars'],expected,pub,pub+3600,100.)
            return snap,run.forecast(snap,pub,pub+3600,100.,models)
        original=dict(bars=v,target_known=True,target=[1000.,1.],first=[pub+120,pub+120]);poisoned=deepcopy(original);poisoned['bars'][2:,1:6]=[5000,9000,.01,1000,999999];poisoned.update(target_known=False,target=[99999,-99999],first=[-1,-1],final_quality='poison')
        self.assertEqual(output(original),output(poisoned));self.assertEqual(output(original)[0]['high'],103.);self.assertEqual(output(original)[0]['low'],99.)

    def test_closed_fit_pool_ignores_future_label_poison(self):
        from . import nq_i07 as run
        days=[dict(day=str(i),end=i*100.,y=[.1,.2],snapshot=dict(features=[float(i)]*5)) for i in range(120)]
        days.append(dict(day='future',end=1e9,y='poison',snapshot='poison'))
        days.append(dict(day='exact_cutoff',end=100000.,y='poison',snapshot='poison'))
        models,meta=run.fit_models(days,100000.)
        self.assertTrue(meta['ready']);self.assertEqual(len(meta['fit_days']),120);self.assertNotIn('future',meta['fit_days'])
        self.assertNotIn('exact_cutoff',meta['fit_days'])
        self.assertTrue(all(len(v)==2 for v in models.values()))

    def test_absence_and_immutable_width40_payload(self):
        from . import nq_i07 as run
        day=dict(target_known=True,target=[110.,90.],first=[300.,300.],first1m=[300.,300.],pub=120.)
        self.assertTrue(all(v==0 for v in run.metric(day,None,5).values()))
        price=[110.,90.];payload,sha=run.emission_payload('test','P',120.,1,price,dict(current_close=100.,source_last_available=120.),'synthetic')
        price[0]=999.;self.assertEqual(payload['centers'],[110.,90.]);self.assertEqual([b-a for a,b in payload['zones']],[40.,40.]);self.assertEqual(len(payload['centers']),2)
        import hashlib,json
        self.assertEqual(sha,hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest())
        missing,_=run.emission_payload('test','P',120.,1,None,{},'synthetic');self.assertFalse(missing['published']);self.assertIsNone(missing['publication'])

    def test_prefix_and_future_poison(self):
        expected=np.array([0,60]);v=np.array([[0,100,102,99,101,10,60],[60,101,103,100,102,11,120]],float)
        result=snapshot(v,expected,120,4000,100.)
        self.assertTrue(result['published']);self.assertEqual(result['source_last_available'],120.)
        self.assertAlmostEqual(result['features'][4],np.sqrt(2)/100)
        self.assertEqual(result,snapshot(v.copy(),expected,120,4000,100.))
        p=v.copy();p[1,6]=121;self.assertFalse(snapshot(p,expected,120,4000,100.)['published'])

    def test_pause_not_synthetic_return(self):
        t=np.array([0,180]);v=np.array([[0,100,102,99,101,10,60],[180,190,192,189,191,10,240]],float)
        result=snapshot(v,t,240,4000,100.)
        self.assertEqual(result['transitions_used'],1);self.assertEqual(result['pause_transitions_excluded'],1);self.assertEqual(result['path_points'],1.);self.assertEqual(result['RV_points'],1.)
        self.assertAlmostEqual(result['features'][2],.91);self.assertEqual(result['features'][3],1.)

    def test_common_fallback_guard_and_ticks(self):
        for value in [float('nan'),float('inf'),1000.]:
            out,status=levels({'U':[0.,0.],'P':[value,value]},100.,90.,100.)
            self.assertEqual(out,{'U':[100.,90.],'P':[100.,90.]});self.assertEqual(status,'invalid_common_reference')
        out,status=levels({'U':[.1,.1],'P':[.2,.2]},1000.,900.,100.)
        for h,l in out.values():self.assertGreaterEqual(h,1000);self.assertLessEqual(l,900);self.assertEqual(h/.25,round(h/.25));self.assertEqual(l/.25,round(l/.25))
        self.assertFalse(snapshot(np.empty((0,7)),np.array([]),120,100,100.)['published'])


if __name__=='__main__':unittest.main()
