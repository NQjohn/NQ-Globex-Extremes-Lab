import copy
import tempfile
from pathlib import Path
import unittest
from . import nq_n01 as core
from .nq_n14_prospective import predict_snapshot,append_record,read_chain,admit_closed_label,evaluate,epoch

class ProspectiveTests(unittest.TestCase):
    def fixture(self):
        pub='2030-01-03T05:00:00+00:00';end='2030-01-03T22:00:00+00:00';past=epoch('2029-12-01T22:00:00+00:00')
        rel='research/kestrel/nq_n14_prospective.py';sha=core.digest(core.ROOT/rel)
        state=dict(mode='research_enrolled',enrollment_start='2030-01-01',runtime_calendar_sha256='c'*64,feature_builder_sha256='f'*64,
            frozen_sources={rel:sha},ranges=[dict(day=str(i),end=past,range=100) for i in range(20)],histories={'18:00':[],'00:00':[]},banks={'18:00':[],'00:00':[]},bundle_hash='b'*64,last_record_hash=None,pending={},synthetic_tests_only=True)
        s=dict(session='2030-01-03',clock='00:00',publication_utc=pub,session_end_utc=end,contract=1,anchor=1000,D20=100,past=[1010,990],features=[0.]*11,
            max_feature_available_at='2030-01-03T04:55:00+00:00',max_received_at='2030-01-03T04:55:01+00:00',source_snapshot_sha256='s'*64,
            feature_builder_sha256='f'*64,calendar_sha256='c'*64,contract_selected_at_utc='2030-01-02T23:00:00+00:00',contract_selection_source_max_available_at='2030-01-02T22:00:00+00:00',calendar_verified_at_utc='2029-12-01T00:00:00+00:00',receipt_kind='synthetic')
        return state,s
    def test_strict_current_label_rejection_and_prepared_mode(self):
        state,s=self.fixture()
        with self.assertRaises(ValueError):predict_snapshot({**s,'target':[1000,990]},state,now=s['publication_utc'])
        with self.assertRaises(ValueError):predict_snapshot(s,{**state,'mode':'prepared'},now=s['publication_utc'])
        s['max_received_at']='2030-01-03T05:00:01+00:00'
        with self.assertRaises(AssertionError):predict_snapshot(s,state,now=s['publication_utc'])
    def test_duplicate_immutability_and_late_not_backdated(self):
        state,s=self.fixture();r,p=predict_snapshot(s,state,now='2030-01-03T05:00:01+00:00')
        r.update(ready=True,candidate=[1010,990],baseline=[1020,980])
        with tempfile.TemporaryDirectory() as d:
            saved,new=append_record(d,r,state,p,written_at='2030-01-03T05:00:02+00:00')
            self.assertFalse(saved['published']);self.assertIsNone(saved['candidate']);self.assertFalse(new['pending']['2030-01-03|00:00']['raw_on_time'])
            self.assertEqual(len(read_chain(d)),1)
            with self.assertRaises(ValueError):append_record(d,r,new,p,written_at='2030-01-03T05:00:03+00:00')
    def test_closed_labels_only_and_no_late_residual(self):
        state,s=self.fixture();r,p=predict_snapshot(s,state,now='2030-01-03T05:00:01+00:00');p.update(raw=[0.,0.],fit_end=epoch('2029-12-01T22:00:00+00:00'))
        with tempfile.TemporaryDirectory() as d:
            saved,state=append_record(d,r,state,p,written_at='2030-01-03T05:00:02+00:00')
            q=dict(session=s['session'],session_end_utc=s['session_end_utc'],certified_at_utc='2030-01-03T22:01:00+00:00',contract=1,target_known=True,H=1020,L=980,calendar_verified=True,complete_unique_grid_checked=True,source_sha256='a'*64)
            with self.assertRaises(AssertionError):admit_closed_label(state,q,now='2030-01-03T21:00:00+00:00')
            new=admit_closed_label(state,q,now=q['certified_at_utc']);self.assertEqual(len(new['histories']['00:00']),1);self.assertEqual(len(new['banks']['00:00']),0)
    def test_missing_publications_fail_all_planned_days(self):
        plan=[dict(session='2030-01-03',clock=c) for c in ['18:00','00:00']]
        out=evaluate(plan,[],{},required_sessions=1)
        self.assertTrue(all(v['neither']==1 and v['joint']==0 and v['H']==0 and v['L']==0 for v in out.values()))

if __name__=='__main__':unittest.main()
