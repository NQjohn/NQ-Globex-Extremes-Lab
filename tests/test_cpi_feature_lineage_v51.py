"""Independent lineage audit fixtures; no real source files or production resolver."""
from copy import deepcopy
from datetime import date, datetime, timedelta
import inspect

import pytest

from scripts.audit_cpi_feature_lineage_v51 import audit_rows, independent_events, independent_resolve, NY


def poison():
    raise AssertionError('Future or obsolete payload accessed')


def event(month, initial, day, rate):
    dt = date.fromisoformat(day)
    url = 'https://www.bls.gov/news.release/archives/cpi_'+date.fromisoformat(initial).strftime('%m%d%Y')+'.htm'
    return {'reference_month':month,'initial_release_date':initial,'event_date':day,
            'available_at':datetime.combine(dt+timedelta(days=1),datetime.min.time(),NY).isoformat(),
            'event_id':month+'@'+day,'source_url':url,'snapshot_string_sha256':'a'*64,
            'terminal_day_proven':True,'headline_yoy_pct':rate}


def fixture():
    events = [event('2020-01','2020-02-12','2020-02-12',poison),
              event('2020-02','2020-03-06','2020-03-06','7.1'),
              event('2020-01','2020-02-12','2020-03-09',poison),
              event('2020-02','2020-03-06','2020-03-09','-7.2'),
              event('2020-03','2020-04-10','2020-04-10',poison)]
    records = list({e['source_url']:{'url':e['source_url'],'printed_release_date':e['initial_release_date'],
                    'reference_month':e['reference_month'],'snapshot_string_sha256':'a'*64} for e in events}.values())
    parent=[]; output=[]; joins=[]
    for session,day,age,rate in [('2020-03-07','2020-03-06',1,7.1),
                                 ('2020-03-09','2020-03-06',3,7.1),
                                 ('2020-03-10','2020-03-09',4,-7.2)]:
        cut=datetime.fromisoformat(session).replace(tzinfo=NY).isoformat()
        old={'mode':'midnight','session':session,'cutoff':cut,'features':{'legacy':None},
             'hod':10.0,'lod':5.0,'training_valid':False}
        parent.extend([{'mode':'globex_open','session':session,'features':{}},old])
        available=datetime.combine(date.fromisoformat(day)+timedelta(days=1),datetime.min.time(),NY).isoformat()
        new=deepcopy(old);new['features'].update(cpi_available=1.,cpi_initial_release_age_days=float(age),cpi_headline_yoy_pct=rate)
        new.update(cpi_global_audit_passed=True,cpi_available_at=available,
                   cpi_initial_release_date='2020-03-06',cpi_version_event_date=day,cpi_reference_month='2020-02')
        output.append(new)
        joins.append({'session':session,'cutoff':cut,'event_id':'2020-02@'+day,
                      'reference_month':'2020-02','initial_release_date':'2020-03-06',
                      'available_at':available,'source_age_days':age})
    ledger={'schema':'CPI_VERSION_LEDGER_PRIVATE_V51','readiness':False,'events':events,'midnight_joins':joins}
    counts={'parent_rows':6,'midnight_rows':3,'validation_rows':3,'events':5,'references':3}
    return parent,output,ledger,records,counts


def audit(args):
    return audit_rows(*args[:4],global_audit_passed=True,counts=args[4])


def test_all_legacy_subset_late_old_month_and_future_poison():
    args=fixture();before=deepcopy(args)
    report,eligible=audit(args)
    assert report['rows_reconstructed']==3 and len(eligible)==3
    assert report['distinct_selected_events']==2
    assert args==before


def test_release_day_midnight_is_still_future():
    args=fixture();events=independent_events(args[2]['events'],args[3])
    selected=independent_resolve(events,datetime(2020,3,9,tzinfo=NY))
    assert selected['event_id']=='2020-02@2020-03-06'
    assert selected['source_age_days']==3


@pytest.mark.parametrize('mutate,match',[
    (lambda a:a[1][0].update(hod=11.),'Legacy'),
    (lambda a:a[1][0]['features'].update(legacy=0.),'Legacy'),
    (lambda a:a[1][0].update(training_valid=0),'Legacy'),
    (lambda a:a[1][2]['features'].update(cpi_initial_release_age_days=1.),'reconstruction'),
    (lambda a:a[1][0]['features'].update(extra_signal=1.),'Exactly three'),
    (lambda a:a[2]['events'][0].update(terminal_day_proven=False),'terminal-day'),
    (lambda a:a[2]['events'][0].update(event_id='2020-02@2020-02-12'),'Event ID'),
    (lambda a:a[2]['events'][0].update(source_url='https://www.bls.gov/news.release/archives/cpi_02132020.htm'),'Source URL'),
    (lambda a:a[3][0].update(reference_month='2019-12'),'metadata/reference'),
    (lambda a:a[2]['midnight_joins'][0].update(reference_month='2020-01'),'approved join'),
    (lambda a:a[1].pop(),'ALL original midnight'),
    (lambda a:a[1][0].update(cpi_global_audit_passed=1),'provenance'),
])
def test_changed_field_proof_identity_or_cohort_fails(mutate,match):
    args=fixture();mutate(args)
    with pytest.raises(ValueError,match=match):audit(args)


def test_missing_global_proof_precedes_all_payload_or_row_access():
    with pytest.raises(ValueError,match='global source proof'):
        audit_rows(None,None,None,None,global_audit_passed=1)


def test_auditor_does_not_import_or_call_production_mechanics():
    import scripts.audit_cpi_feature_lineage_v51 as module
    source=inspect.getsource(module)
    assert 'from src.' not in source
    assert 'resolve_headline(' not in source
    assert 'augment_rows(' not in source
