import unittest
from copy import deepcopy
import numpy as np
from .nq_i09_policy import clocks,publication,fit_actions,emit_side


class PolicyTests(unittest.TestCase):
    def test_clocks_closed_pool_and_known_slots(self):
        history=[dict(day=str(i),start=i*10000,end=i*10000+9000,target_known=True,first=[i*10000+1200,i*10000+1800]) for i in range(120)]
        future=dict(day='poison',end=1200000,target_known=True,first='poison')
        off,meta=clocks(history+[future],1200000)
        self.assertEqual(off,[1140.,1740.]);self.assertEqual(len(meta['days']),120)
        self.assertEqual(publication(np.array([0,60,180]),0,4000,180),120.)
        self.assertIsNone(publication(np.array([0]),0,1800,60))

    def test_future_reward_original_denominator(self):
        days=[]
        for i in range(120):
            days.append(dict(day=str(i),end=i,target_known=True,scale=100.,target=[120.,80.],snapshots=[dict(published=True,high=100.),dict(published=True,low=100.)],pubs=[10.,20.],first1m=[30.,40.] if i<30 else None))
        actions,meta=fit_actions(days,120)
        self.assertEqual(meta['pool_total'],120);self.assertEqual(meta['future_reward_donors'],30)
        self.assertEqual(meta['F_mass'],.25)
        for d in days:d['first1m']=None
        actions,meta=fit_actions(days,120);self.assertEqual(actions,dict(C=None,F=None))

    def test_immutable_independent_sides_and_guard(self):
        snap=dict(published=True,high=100.,low=90.,current_close=99.,source_last_available=60.)
        actions=dict(C=[.1,.1],F=[.2,.2])
        first,status=emit_side('x',0,60,1,snap,100.,actions,'v');saved=deepcopy(first)
        snap['high']=999.;actions['C'][0]=999
        emit_side('x',1,120,1,dict(published=False),100.,actions,'v')
        self.assertEqual(first,saved)
        self.assertEqual(first['C']['payload']['center'],110.)
        self.assertEqual(first['C']['payload']['zone'],[90.,130.])
        bad,status=emit_side('x',0,60,1,dict(published=True,high=100.),100.,dict(C=[float('nan'),0],F=[0,0]),'v')
        self.assertEqual(status,'common_side_reference');self.assertEqual(bad['F']['payload']['center'],100.)

    def test_driver_later_prefix_and_truth_poison(self):
        from .nq_i09 import snapshots,emit_day,metric
        expected=np.arange(0,360,60,dtype=float)
        rows=np.array([[t,100.,101.,99.,100.,1.,t+60] for t in expected])
        pubs=[120.,240.];actions=dict(C=[.1,.1],F=[.2,.2])
        day=dict(day='x',pubs=pubs,contract=1,scale=100.,snapshots=snapshots(rows,expected,pubs,10000.,100.),target_known=True,target=[110.,90.],first=[300.,300.],first1m=[300.,300.])
        old,_=emit_day(day,actions,'v')
        poisoned=rows.copy();poisoned[poisoned[:,0]>=120,1:]=np.nan
        changed=deepcopy(day);changed.update(snapshots=snapshots(poisoned,expected,pubs,10000.,100.),target='poison',first='poison',first1m='poison',target_known=False)
        new,_=emit_day(changed,actions,'v')
        for m in ['C','F']:
            self.assertEqual(old[m][0],new[m][0]);self.assertIsNone(new[m][1])
        self.assertEqual(metric(changed,new['C'],1)['joint'],0)
        # The minute starting at publication is outside the earlier prefix.
        np.testing.assert_equal(day['snapshots'][0],changed['snapshots'][0])

    def test_guard_negative_coefficient_and_zero_after_tick(self):
        for point,record in [([-.1,0.],100.),([0.,0.],.1)]:
            signals,status=emit_side('x',0,60,1,dict(published=True,high=record),100.,dict(C=point,F=[0,0]),'v')
            self.assertEqual(status,'common_side_reference')


if __name__=='__main__':unittest.main()
