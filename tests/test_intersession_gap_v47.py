import copy
import numpy as np
import pandas as pd
import pytest
import pyarrow as pa
import pyarrow.parquet as pq
from src.features.intersession_gap_v47 import COLUMNS,gap_features,augment_rows
from scripts.build_intersession_gap_v47 import preflight_source


def fixture():
    records=[]
    for sid in ['2019-01-02','2019-01-03','2019-01-04']:
        start=pd.Timestamp(sid,tz='America/New_York')-pd.Timedelta(hours=6)
        end=start+pd.Timedelta(hours=23)
        records.append(dict(session=sid,is_open=True,verified=True,start=start,end=end,segments=[(start,end)]))
    allbars=[];daily={}
    for c in records:
        grid=pd.date_range(c['start'],c['end']-pd.Timedelta(minutes=5),freq='5min')
        for t in grid:allbars.append(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQH9',open=102.,close=100.))
        daily[c['session']]=dict(session=c['session'],mode='globex_open',end=c['end'],contract='NQH9',training_valid=True)
    q=dict(session='2019-01-04',mode='midnight',cutoff=pd.Timestamp('2019-01-04',tz='America/New_York'),contract='NQH9',atr=4.,features={},end=records[-1]['end'])
    return q,records,pd.DataFrame(allbars),daily


def test_exact_signed_gap_and_source_fences():
    q,c,b,d=fixture();f,m=gap_features(q,c,b,d)
    assert list(f.values())==[1.,1.,.5]
    assert m['intersession_gap_prior_session']=='2019-01-03'
    assert m['intersession_gap_source_latest']==c[-1]['start']+pd.Timedelta(minutes=5)<=q['cutoff']
    b.loc[b.timestamp==c[-2]['end']-pd.Timedelta(minutes=5),'close']=104.
    assert gap_features(q,c,b,d)[0][COLUMNS[2]]==-.5


def test_no_skip_bad_previous_session_or_roll():
    q,c,b,d=fixture();d['2019-01-03']['training_valid']=False
    f,m=gap_features(q,c,b,d);assert f[COLUMNS[0]]==0 and m['intersession_gap_prior_session']=='2019-01-03'
    d['2019-01-03']['training_valid']=True;d['2019-01-03']['contract']='NQM9'
    assert gap_features(q,c,b,d)[1]['intersession_gap_reason']=='contract_mismatch'


@pytest.mark.parametrize('which',['first','last','middle','duplicate'])
def test_exact_boundary_full_grid_no_fill(which):
    q,c,b,d=fixture()
    t=c[-1]['start'] if which=='first' else c[-2]['end']-pd.Timedelta(minutes=5 if which=='last' else 10)
    if which=='duplicate':b=pd.concat([b,b[b.timestamp==t]],ignore_index=True)
    else:b=b[b.timestamp!=t]
    assert gap_features(q,c,b,d)[0][COLUMNS[0]]==0


def test_globex_unavailable_delayed_bar_and_future_poison():
    q,c,b,d=fixture();early={**q,'mode':'globex_open','cutoff':c[-1]['start']}
    assert gap_features(early,c,b,d)[0][COLUMNS[0]]==0
    expected=gap_features(q,c,b,d)
    poisoned=b.copy();poisoned.loc[poisoned.available_at>q['cutoff'],['open','close']]=np.nan
    assert gap_features({**q,'hod':1e40,'lod':-1e40},c,poisoned,d)==expected
    delayed=b.copy();delayed.loc[delayed.timestamp==c[-1]['start'],'available_at']=q['cutoff']+pd.Timedelta(minutes=1)
    assert gap_features(q,c,delayed,d)[0][COLUMNS[0]]==0


def test_augmentation_preserves_legacy_and_current_complete_bar_required():
    q,c,b,d=fixture();opening={**q,'mode':'globex_open','cutoff':c[-1]['start'],'training_valid':True}
    rows=[{**d['2019-01-03'],'cutoff':c[-2]['start'],'atr':4.,'features':{'original':3.}},opening,q]
    original=copy.deepcopy(rows);out,counts=augment_rows(rows,c,b)
    for a,z in zip(original,out):
        for k,v in a.items():
            if k=='features':assert all(z[k][key]==value for key,value in v.items())
            else:assert z[k]==v
    assert counts['globex_open']['available']==0 and out[-1]['features'][COLUMNS[0]]==1
    assert rows==original


def test_source_footer_before_decoding_rejects_final(tmp_path):
    filename=tmp_path/'source.parquet'
    pd.DataFrame({'timestamp':[pd.Timestamp('2025-01-01T00:00Z')],'close':[999.]}).to_parquet(filename)
    with pytest.raises(AssertionError):preflight_source(filename)


def test_arrow_roundtrip_exact_utc_nanoseconds_not_metadata_equality(tmp_path):
    q,c,b,d=fixture()
    # Exercise the actual builder's Arrow reader and microsecond calendar grid.
    for record in c:
        for key in ['start','end']:record[key]=record[key].tz_convert('UTC').as_unit('us')
        record['segments']=[(record['start'],record['end'])]
    for key in ['timestamp','available_at']:b[key]=b[key].dt.tz_convert('UTC').dt.as_unit('ns')
    filename=tmp_path/'arrow_source.parquet'
    pq.write_table(pa.Table.from_pandas(b,preserve_index=False),filename)
    arrow=pq.ParquetFile(filename).read().to_pandas()
    expected=gap_features(q,c,b,d)
    assert gap_features(q,c,arrow,d)==expected
    assert expected[0][COLUMNS[0]]==1.
    shifted=arrow.copy();t=c[-2]['end']-pd.Timedelta(minutes=10)
    shifted.loc[shifted.timestamp==t,'timestamp']=t+pd.Timedelta(nanoseconds=1)
    assert gap_features(q,c,shifted,d)[0][COLUMNS[0]]==0.
