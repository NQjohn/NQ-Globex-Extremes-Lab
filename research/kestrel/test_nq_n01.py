import ast
from pathlib import Path
import unittest
import numpy as np
from .joint_rectangle import maximum_rectangle,centers,RangeMaximum
from .nq_n01 import prefix,contract_plan,predict,cohort,epoch_seconds

class JointNQTests(unittest.TestCase):
    def test_ISO_calendar_units_not_assumed_nanoseconds(self):
        import pandas as pd
        iso=['2017-01-02T23:00:00+00:00','2024-12-31T22:00:00+00:00']
        expected=[pd.Timestamp(x).timestamp() for x in iso]
        np.testing.assert_array_equal(epoch_seconds(iso),expected)
        np.testing.assert_array_equal(epoch_seconds(pd.DatetimeIndex(iso).as_unit('us')),expected)

    def test_rectangle_matches_weighted_brute_force(self):
        rng=np.random.default_rng(26)
        for _ in range(12):
            p=rng.normal(size=(9,2));w=rng.random(9);e=.4;t=.25
            c,m=maximum_rectangle(p,e,t,w)
            brute=max(np.sum(w*np.all(abs(p-[x,y])<=e+1e-8,axis=1)) for x in centers(p[:,0],e,t) for y in centers(p[:,1],e,t))
            self.assertAlmostEqual(m,brute/w.sum())
            self.assertAlmostEqual(np.sum(w*np.all(abs(p-c)<=e+1e-8,axis=1))/w.sum(),m)

    def test_higher_level_not_below_lower_level(self):
        p=np.array([[0.,0.],[1.,.5]])
        c,m=maximum_rectangle(p,20,.25,enforce_order=True)
        self.assertGreaterEqual(c[0],c[1])
        self.assertEqual(m,1.)

    def test_joint_optimum_not_required_to_be_observed_pair(self):
        p=np.array([[0,0],[0,.6],[.6,0],[.6,.6]])
        c,m=maximum_rectangle(p,.4,.1)
        self.assertEqual(m,1.)
        self.assertFalse(np.any(np.all(abs(p-c)<1e-8,axis=1)))

    def test_lazy_max_and_prefix_query(self):
        t=RangeMaximum(5);t.add(0,5,1);t.add(2,5,2);t.add(0,2,4)
        self.assertEqual(t.best(),(5.,0));self.assertEqual(t.best(3),(5.,0))
        t.add(0,2,-4);self.assertEqual(t.best(),(3.,2));self.assertEqual(t.best(2),(1.,0))

    def test_no_completed_opening_bar_at_exact_open(self):
        a=np.zeros((2,8));a[:,0]=[0,300];a[:,7]=[300,600]
        self.assertEqual(len(prefix(a,300)),1)
        self.assertEqual(prefix(a,300)[0,0],0)

    def test_contract_uses_previous_volume_even_when_current_missing(self):
        a=np.array([[0,1,1,1,1,1,100,300],[0,2,1,1,1,1,1,300]],float)
        g={'2020-01-02':a,'2020-01-03':a[:,[0,1,2,3,4,5,6,7]].copy()}
        g['2020-01-03'][:,6]=[1,1000]
        plan=contract_plan(g,['2020-01-02','2020-01-03','2020-01-06'])
        self.assertEqual(plan['2020-01-03'],1)
        self.assertEqual(plan['2020-01-06'],2)

    def test_past_extreme_clamping_does_not_repaint_future(self):
        pool=[dict(x=np.zeros(7),y=np.array([.5,-.5])) for _ in range(60)]
        levels,_=predict(pool,np.zeros(7),100,1000,np.array([1100,900]),'joint_context')
        self.assertGreaterEqual(levels[0],1100);self.assertLessEqual(levels[1],900)

    def test_internal_evaluation_is_not_final_holdout(self):
        self.assertEqual(cohort('2023-12-31'),'validation');self.assertEqual(cohort('2024-01-01'),'evaluation')

    def test_select_reads_development_only_and_no_signal_inputs(self):
        source=Path(__file__).with_name('nq_n01.py').read_text(encoding='utf-8');tree=ast.parse(source)
        node=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='select')
        self.assertNotIn('evaluation_private.json',ast.get_source_segment(source,node))
        self.assertNotIn('events_r2',source);self.assertNotIn('gold_',source)

if __name__=='__main__':unittest.main()
