from copy import deepcopy
import unittest
import numpy as np
from .remaining_envelope import donor,prefix_state,replay,scores


class EnvelopeTests(unittest.TestCase):
    def make(self):
        t=np.arange(130,dtype=float)*60
        a=np.array([[tt,100.,101.,99.,100.,1.,tt+60] for tt in t])
        return a,t

    def test_suffix_excludes_emission_bar_and_scale_gap(self):
        a,t=self.make();a[70,2]=111.;d=donor(a,t,'past',10000,1700)
        self.assertEqual(d['future'][70,0],1.);self.assertEqual(d['future'][69,0],11.)
        _,_,_,s=prefix_state(a,t);self.assertEqual(s[60],.25)
        tt=t.copy();tt[50:]+=60;aa=a.copy();aa[:,0]=tt;aa[:,6]=tt+60;_,_,_,ss=prefix_state(aa,tt);self.assertFalse(np.isfinite(ss[60]))

    def test_closed_donors_first_signal_and_future_poison(self):
        a,t=self.make();history=[]
        for k in range(40):
            d=donor(a,t,str(k),-1000-k,1700);history.append(d)
        poisoned=dict(day='future',end=0,end_clock=1700,sigma='poison',future='poison')
        signals,_,q=replay(a,t,0,10000,1700,history+[poisoned]);self.assertEqual(set(signals['V']),{'H','L'});self.assertNotIn('future',q['bank_days'])
        old=deepcopy(signals);b=a.copy();b[b[:,0]>=old['V']['H']['emitted_at'],1:]=np.nan;again,_,_=replay(b,t,0,10000,1700,history+[poisoned]);self.assertEqual(again,old)

    def test_barrier_identity_and_matched_pool(self):
        a,t=self.make();d=donor(a,t,'past',-1000,1700);p,ids=scores([d]*40,50,1700,.25);self.assertEqual(p['T'],p['V']);self.assertEqual(len(ids),40)
        i=60;record=a[:i+1,2].max();close=a[i,4];target=a[:,2].max();self.assertEqual(abs(target-close)<=10,record<=close+10 and d['future'][i,0]<=10)
        b=a.copy();b[10]=np.nan;s,_,q=replay(b,t,0,10000,1700,[d]*40);self.assertFalse(s['T']);self.assertTrue(q['prefix_broken'])

    def test_streaming_metadata_and_zero_signal_summary(self):
        import io,json
        from pathlib import Path
        from unittest.mock import patch
        import pandas as pd
        from .run import stream_list,summarize
        objects=[dict(day='2025-01-01',padding='x'*90000),dict(day='2025-01-02')]
        with patch.object(Path,'open',return_value=io.StringIO(json.dumps(objects))):self.assertEqual(list(stream_list(Path('synthetic'))),objects)
        days=[dict(day=str(t.date()),target_known=True) for t in pd.bdate_range('2026-01-02',periods=155)]
        rows=[dict(day=d['day'],method=m,signals=[]) for d in days for m in ['T','V']]
        e=summarize(rows,[],days);self.assertEqual(e['policies']['V']['no_signal_days'],155);self.assertIsNone(e['policies']['V']['counts']['point']['precision']);self.assertFalse(e['exploratory_usable_gate'])


if __name__=='__main__':unittest.main()
