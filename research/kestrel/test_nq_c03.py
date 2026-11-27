import copy
import json
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
from .nq_c03_events import EventBook,window_status,qualifying_event,matched_days
from .nq_c03_source import ReferenceIndex

def reference(low=100.,high=120.,available=0.,bucket='old'):
    return dict(low=low,high=high,available_at=available,bucket=bucket)

class EventTests(unittest.TestCase):
    def test_pilot_acceptance_cases(self):
        path=Path(__file__).with_name('c03_pilot_acceptance.json');data=json.loads(path.read_text())
        for c in data['cases']:
            with self.subTest(case=c['id']):
                e=c['expected']
                if 'bars' in c:
                    side='L' if c['side']=='LOD' else 'H';b=EventBook(-1000);b.prev=c['previous_close'];b.previous_t=-300;level=c['reference'];current=level
                    for bar in c['bars']:
                        current=bar.get('new_reference',current);ref=reference(low=current if side=='L' else current-10,high=current if side=='H' else current+10)
                        b.step(bar['start_minute']*60,np.array([bar.get('open',bar['close']),bar['high'],bar['low'],bar['close']]),{1:ref,4:None})
                    events=[r for r in b.events if r['side']==side]
                    if 'attempt' in e:self.assertEqual(bool(events),e['attempt'])
                    if 'confirmed_at_minute' in e:
                        self.assertEqual(events[0]['status'],'confirmed');self.assertEqual(events[0]['available_at'],e['confirmed_at_minute']*60)
                    if 'wick_price' in e:self.assertEqual(events[0]['wick'],e['wick_price'])
                    if 'initial_sweep_wick' in e:self.assertEqual(events[0]['wick'],e['initial_sweep_wick']);self.assertEqual(events[0]['running_extreme'],99.5)
                    if 'confirmation_reference' in e:self.assertEqual(events[0]['reference'],e['confirmation_reference'])
                    if 'initial_attempt_status' in e:self.assertEqual(events[0]['status'],e['initial_attempt_status']);self.assertIsNone(events[0]['available_at'])
                elif 'confirmations_same_time' in c:
                    result=qualifying_event([dict(horizon=int(r['horizon'][1:]),B_sweep=int(r['B_sweep'])) for r in c['confirmations_same_time']]);self.assertEqual('H'+str(result['horizon']),e['selected_qualifying_horizon'])
                else:
                    values=[1 for r in c['confirmed_C_events'] if r['C']]+[-1];value=window_status(values,c['window_has_unknown_slots']);self.assertEqual(value,1 if e['window_C'] is True else -1)

    def test_expiration_and_missing_bar_censor(self):
        b=EventBook(-1000);b.prev=101.;b.previous_t=-300
        for t in [0,300,600]:b.step(t,np.array([100.,101.,99.5,100.]),{1:reference(),4:None})
        self.assertEqual(b.events[0]['status'],'expired');self.assertIsNone(b.events[0]['available_at'])
        b=EventBook(-1000);b.prev=101.;b.previous_t=-300;b.step(0,np.array([100.,101.,99.5,99.75]),{1:reference(),4:None});b.step(300,None,{1:reference(),4:None});self.assertEqual(b.events[0]['status'],'censored')

    def test_c4_true_cannot_be_hidden_by_c1_false(self):
        b=EventBook(-1000);b.prev=115.;b.previous_t=-300;b.open00=(105.,-300)
        refs={1:reference(low=110.,high=120.),4:reference(low=100.,high=125.)}
        b.step(0,np.array([115.,116.,109.,109.5]),refs);rows=b.step(300,np.array([109.5,112.,99.,111.]),refs);r=next(r for r in rows if r['side']=='L')
        self.assertEqual((r['C1'],r['C4'],r['C']),(0,1,1));self.assertEqual(b.events[r['event_id']]['horizon'],4)

    def test_future_poison_and_open_not_available_at_midnight(self):
        def run(future):
            b=EventBook(0);b.prev=101.;b.previous_t=-300;first=b.step(0,np.array([101.,102.,99.,101.]),{1:reference(),4:None});snapshot=copy.deepcopy(b.events)
            b.step(300,np.array([101.,102.,future,101.]),{1:reference(),4:None});return first,snapshot
        self.assertEqual(run(99.),run(-999.));self.assertEqual(run(99.)[1][0]['B_sweep'],-1)

    def test_matching_does_not_read_confluence(self):
        rr=[dict(day=d,clock_exists=True,outcome_known=True,ordinary=True,basic=True,C=0) for d in ['2020-01-02','2020-01-09','2020-01-23','2020-01-30']]
        self.assertEqual(matched_days('2020-01-16',True,rr),['2020-01-09','2020-01-23'])
        for r in rr:r['C']=1
        self.assertEqual(matched_days('2020-01-16',True,rr),['2020-01-09','2020-01-23'])

class ReferenceTests(unittest.TestCase):
    def fixture(self,day='2020-03-09'):
        ts=pd.Timestamp(day,tz='America/New_York')-pd.Timedelta(hours=6);start=ts.timestamp();end=start+23*3600
        cal=pd.DataFrame([dict(session=day,s=start,e=end,verified=True)])
        times=np.arange(start,end,300);a=np.column_stack([times,np.ones(len(times)),np.full(len(times),100.),np.full(len(times),101.),np.full(len(times),99.),np.full(len(times),100.),np.ones(len(times)),times+300]);return start,a,cal

    def test_reference_closed_excludes_current_bar_and_roll(self):
        s,a,cal=self.fixture();a[12,3]=999.;r=ReferenceIndex(a,cal);self.assertEqual(r.get(1,s+3600,1)['high'],101.);self.assertIsNone(r.get(1,s+3600,2))

    def test_h4_truncated_calendar_and_dst(self):
        s,a,cal=self.fixture();r=ReferenceIndex(a,cal);last=r.get(4,s+24*3600,1);self.assertEqual(last['active_minutes'],180);self.assertEqual(last['available_at']-last['max_source_available_at'],3600)
        self.assertEqual(pd.Timestamp(s,unit='s',tz='UTC').hour,22)
        s,a,cal=self.fixture('2020-03-06');self.assertEqual(pd.Timestamp(s,unit='s',tz='UTC').hour,23)

    def test_no_older_good_reference_substitution(self):
        s,a,cal=self.fixture();a=np.delete(a,23,axis=0);r=ReferenceIndex(a,cal);self.assertIsNone(r.get(1,s+7200,1));self.assertIsNotNone(r.get(1,s+3600,1))

    def test_duplicate_sort_and_availability_guards(self):
        s,a,cal=self.fixture()
        with self.assertRaises(ValueError):ReferenceIndex(a[::-1],cal)
        duplicate=np.vstack([a,a[:1]]);duplicate=duplicate[np.argsort(duplicate[:,0],kind='stable')]
        with self.assertRaises(ValueError):ReferenceIndex(duplicate,cal)
        a[11,7]=s+3601;self.assertIsNone(ReferenceIndex(a,cal).get(1,s+3600,1))

if __name__=='__main__':unittest.main()
