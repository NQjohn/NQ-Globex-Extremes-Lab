import json
from pathlib import Path
import numpy as np
import pandas as pd
from src.features.advance_calendar_v16 import advance_features,COLUMNS


def schedules():return json.loads(Path('configs/macro_schedules_v16.json').read_text())


def test_recovered_years_and_today():
    cfg=schedules()
    for y,d in [(2019,'2019-01-04'),(2021,'2021-01-08'),(2022,'2022-01-07')]:
        f,t=advance_features(d,pd.Timestamp(d,tz='America/New_York'),cfg)
        assert f['advance_bls_known']==1 and f['advance_NFP_today']==1
        assert f['advance_NFP_days_until']==f['advance_NFP_days_since']==0
        assert t<=pd.Timestamp(d,tz='America/New_York')


def test_unknown_and_unavailable_editions_are_missing():
    f,t=advance_features('2017-01-04',pd.Timestamp('2017-01-04',tz='UTC'),schedules())
    assert t is None and f['advance_bls_known']==0
    assert all(np.isnan(f[k]) for k in COLUMNS if k!='advance_bls_known')
    f,t=advance_features('2021-01-08',pd.Timestamp('2020-12-31T23:00Z'),schedules())
    assert t is None and np.isnan(f['advance_NFP_today'])


def test_next_and_previous_dates_use_announced_calendar_only():
    cfg=schedules();d='2022-01-06'
    f,_=advance_features(d,pd.Timestamp(d,tz='America/New_York'),cfg)
    assert f['advance_NFP_today']==0 and f['advance_NFP_days_until']==1
    assert np.isnan(f['advance_NFP_days_since'])
    f,_=advance_features('2022-12-30',pd.Timestamp('2022-12-30',tz='America/New_York'),cfg)
    assert np.isnan(f['advance_NFP_days_until'])
    assert f['advance_NFP_days_since']==28


def test_new_years_have_dated_primary_evidence_and_prior_pdf_edition():
    evidence=json.loads(Path('data/manifests/omb_publication_evidence_v16.json').read_text())
    for e in evidence['sources']:
        assert e['url'].startswith('https://www.census.gov/')
        assert pd.Timestamp(e['release_date']).year<e['year']
        assert schedules()['bls'][str(e['year'])]['conservative_known_at']==e['conservative_known_at']
