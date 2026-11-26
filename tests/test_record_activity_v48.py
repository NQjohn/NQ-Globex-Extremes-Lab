import copy
import numpy as np
import pandas as pd
import pytest
import pyarrow as pa
import pyarrow.parquet as pq
from src.features.record_activity_v48 import COLUMNS,activity_features,augment_rows


def fixture():
    cut=pd.Timestamp('2019-01-03',tz='America/New_York')
    timestamps=pd.date_range(cut-pd.Timedelta(hours=6),cut-pd.Timedelta(minutes=5),freq='5min')
    bars=pd.DataFrame(dict(timestamp=timestamps,available_at=timestamps+pd.Timedelta(minutes=5),contract='NQH9',printed_seconds=100))
    row=dict(session='2019-01-03',mode='midnight',contract='NQH9',cutoff=cut,features={'old':3.})
    return row,bars


def test_exact_formulas_uniform_concentrated_scale_zero():
    row,b=fixture();f,m=activity_features(row,b)
    assert list(f.values())==[1.,1.,1/3,0.] and m['record_activity_observed_slots']==72
    concentrated=b.copy();concentrated['printed_seconds']=0;concentrated.loc[0,'printed_seconds']=300
    f,_=activity_features(row,concentrated);assert f[COLUMNS[3]]==71 and f[COLUMNS[2]]==300/21600
    doubled=b.copy();doubled['printed_seconds']=200
    other=activity_features(row,doubled)[0];assert other[COLUMNS[3]]==0 and other[COLUMNS[2]]==2/3
    zero=b.copy();zero['printed_seconds']=0
    assert list(activity_features(row,zero)[0].values())==[1.,1.,0.,None]


def test_same_total_different_temporal_concentration():
    row,b=fixture();a=b.copy();a['printed_seconds']=50
    z=b.copy();z['printed_seconds']=[100]*36+[0]*36
    x=activity_features(row,a)[0];y=activity_features(row,z)[0]
    assert x[COLUMNS[2]]==y[COLUMNS[2]] and x[COLUMNS[3]]==0 and y[COLUMNS[3]]==1


@pytest.mark.parametrize('value',[np.nan,-1,301,.5])
def test_invalid_counts_never_clipped_or_filled(value):
    row,b=fixture();b['printed_seconds']=b.printed_seconds.astype(float);b.loc[0,'printed_seconds']=float(value)
    f,m=activity_features(row,b);assert list(f.values())==[0.,1.,None,None]
    assert m['record_activity_reason']=='invalid_record_count'


def test_missing_duplicate_offgrid_delayed_and_foreign():
    row,b=fixture()
    missing=b.iloc[:-1];assert activity_features(row,missing)[0][COLUMNS[1]]==71/72
    assert activity_features(row,missing)[0][COLUMNS[2]] is None
    duplicate=pd.concat([b,b.iloc[:1]],ignore_index=True)
    assert activity_features(row,duplicate)[1]['record_activity_reason']=='duplicate_timestamp'
    off=b.copy();off['timestamp']=off.timestamp.dt.as_unit('ns');off.loc[0,'timestamp']+=pd.Timedelta(nanoseconds=1)
    assert activity_features(row,off)[0][COLUMNS[0]]==0
    delayed=b.copy();delayed.loc[0,'available_at']=row['cutoff']+pd.Timedelta(seconds=1)
    assert activity_features(row,delayed)[0][COLUMNS[1]]==71/72
    foreign=b.copy();foreign['contract']='NQM9';foreign['printed_seconds']=-999
    assert activity_features(row,pd.concat([b,foreign]))==activity_features(row,b)


def test_no_outcomes_prices_volume_or_future_counts_read():
    row,b=fixture();expected=activity_features(row,b)
    row.update(hod=-1e30,lod=1e30,atr=None,anchor=None)
    b['close']=np.nan;b['open']=np.nan;b['volume']=np.nan
    future=b.iloc[:1].copy();future['timestamp']=row['cutoff'];future['available_at']=row['cutoff']+pd.Timedelta(minutes=5);future['printed_seconds']=-999
    assert activity_features(row,pd.concat([b,future]))==expected
    assert activity_features({**row,'mode':'globex_open'},b)[0]==dict(zip(COLUMNS,[0.,None,None,None]))


def test_arrow_ns_exact_grid_augmentation_and_final_fence(tmp_path):
    row,b=fixture()
    for key in ['timestamp','available_at']:b[key]=b[key].dt.tz_convert('UTC').dt.as_unit('ns')
    path=tmp_path/'counts.parquet';pq.write_table(pa.Table.from_pandas(b,preserve_index=False),path)
    bars=pq.ParquetFile(path).read().to_pandas()
    assert activity_features(row,bars)==activity_features(row,b)
    original=copy.deepcopy(row);out,counts=augment_rows([row],bars)
    assert row==original and out[0]['features']['old']==3. and counts['midnight']['available']==1
    with pytest.raises(ValueError,match='reserve'):activity_features({**row,'session':'2025-01-02'},bars)
