import unittest
import numpy as np
from .nq_n10_events import events,placebo,distance,weights
from .joint_rectangle import maximum_rectangle

class EventTests(unittest.TestCase):
    def bars(self):
        t=np.arange(72)*300
        return np.column_stack([t,np.r_[100,103,103,100,105,np.full(67,105)],t+300,np.ones(72)])
    def test_observed_close_events_and_confirmation(self):
        r=events(self.bars(),21600,0,1,40)
        self.assertEqual(r['sequence'],[1,-1,1]);self.assertFalse(r['available'])
        self.assertEqual([e['available_at'] for e in r['events']],[600,1200,1500])
    def test_future_poison(self):
        a=self.bars();r=events(a,21600,0,1,40)
        np.testing.assert_equal(r,events(np.vstack([a,[21600,1e20,21900,1]]),21600,0,1,40))
        self.assertFalse(events(a[:-1],21600,0,1,40)['available'])
    def test_distance_placebo_and_weights(self):
        s=[1,1,-1,1,-1,-1];p=placebo(s,'2020-01-02')
        self.assertEqual(sorted(s),sorted(p));self.assertEqual(p,placebo(s,'2020-01-02'))
        self.assertEqual(distance([1,-1],[1,1,-1]),1);self.assertEqual(distance(s,s),0)
        ctx=dict(available=True,sequence=s,placebo=p)
        bank=[dict(context=ctx) for i in range(60)]
        w,active=weights(ctx,bank,'event');self.assertTrue(active);np.testing.assert_allclose(w,np.full(60,1/60))
        w,active=weights(ctx,bank[:59],'event');self.assertFalse(active)
    def test_optimizer_actually_uses_weights(self):
        points=np.array([[100.,0.],[200.,100.]])
        a,ma=maximum_rectangle(points,20,.25,weights=[.9,.1],enforce_order=True)
        b,mb=maximum_rectangle(points,20,.25,weights=[.1,.9],enforce_order=True)
        self.assertFalse(np.array_equal(a,b))
        self.assertTrue(np.all(abs(a-points[0])<=20));self.assertTrue(np.all(abs(b-points[1])<=20))
        self.assertAlmostEqual(ma,.9);self.assertAlmostEqual(mb,.9)
    def test_mixed_bank_mass_includes_contextless_donors(self):
        ctx=dict(available=True,sequence=[1]*4,placebo=[1]*4)
        other=dict(available=False,sequence=[],placebo=[])
        bank=[dict(context=ctx) for _ in range(60)]+[dict(context=other) for _ in range(40)]
        w,active=weights(ctx,bank,'event');self.assertTrue(active)
        np.testing.assert_allclose(w[60:],.005);self.assertAlmostEqual(w[:60].sum(),.8)

if __name__=='__main__':unittest.main()
