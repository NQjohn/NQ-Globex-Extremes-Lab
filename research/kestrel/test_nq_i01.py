import unittest
from .nq_i01_policy import PolicyState,hour_normalizers


def event(side='H',horizon=1,ratio=1.5,body=.25,time=100):
    return dict(side=side,horizon=horizon,effort_ratio=ratio,body_fraction=body,status='confirmed',available_at=time,wick=110)


class PolicyTests(unittest.TestCase):
    def test_first_immutable_and_cap(self):
        p=PolicyState(10000);e=event();p.step([e],100,105,120,90);e['wick']=999
        p.step([event(time=200)],200,106,125,90)
        p.step([event('L',time=300)],300,100,125,80)
        self.assertEqual(p.signals['effort_rejection']['H']['center'],110)
        self.assertTrue(all(len(v)==2 for v in p.signals.values()))
        self.assertEqual(p.signals['matched_running_extreme']['H']['center'],120)

    def test_cutoff_and_qualifying_priority(self):
        p=PolicyState(3700);p.step([event(ratio=1),event(horizon=4)],100,105,120,90)
        self.assertEqual(p.signals['first_rejection']['H']['event']['horizon'],1)
        self.assertEqual(p.signals['effort_rejection']['H']['event']['horizon'],4)
        p.step([event('L',time=101)],101,105,120,90);self.assertNotIn('L',p.signals['effort_rejection'])

    def test_unavailable_or_nonqualifying_not_replaced(self):
        p=PolicyState(10000);p.step([event(ratio=None)],100,105,120,90)
        self.assertFalse(p.signals['effort_rejection']);self.assertTrue(p.signals['first_rejection'])
        p.step([event(ratio=1.499,time=200)],200,105,120,90);self.assertFalse(p.signals['effort_rejection'])
        p.step([event(ratio=1.5,body=.251,time=300)],300,105,120,90);self.assertFalse(p.signals['effort_rejection'])

    def test_hour_normalizer_closed_last20(self):
        h=[dict(end=i,volumes={9:i+1}) for i in range(25)]
        n,c=hour_normalizers(h,30)
        self.assertEqual(n[9],15.5);self.assertEqual(c[9],20);self.assertIsNone(n[10])
        with self.assertRaises(ValueError):hour_normalizers(h,24)
        self.assertIsNone(hour_normalizers(h[:9],30)[0][9])

    def test_same_price_prefix_opposite_future_unchanged(self):
        from copy import deepcopy
        from .nq_c03_events import EventBook
        def run(future):
            b=EventBook(99999);p=PolicyState(10000);refs={h:dict(high=110,low=90,available_at=0,bucket=str(h)) for h in [1,4]}
            prefix=[[100,105,95,100],[100,111,89,100]]
            for i,bar in enumerate(prefix+future):
                before=len(b.events);b.step(i*300,bar,refs)
                for e in b.events[before:]:e.update(effort_ratio=2,body_fraction=0)
                ee=[e for e in b.events if e.get('available_at')==(i+1)*300 and e['status']=='confirmed']
                p.step(ee,(i+1)*300,bar[3],max(x[1] for x in prefix),min(x[2] for x in prefix))
                if i==1:saved=deepcopy(p.signals)
            self.assertEqual(saved,p.signals);return p.signals
        a=run([[100,1000,99,900],[900,1100,899,1000]])
        b=run([[100,101,-1000,-900],[-900,-899,-1100,-1000]])
        self.assertEqual(a,b);self.assertTrue(all(len(v)==2 for v in a.values()))


if __name__=='__main__':unittest.main()
