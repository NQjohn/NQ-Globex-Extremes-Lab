"""Timestamp-only inventory and November joint grid audit. No forecast scores."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
LEGACY=Path('D:/Projets/Kestrel/source/data/databento')
NQ=LEGACY/'nq_source_access_20261127/CME_MINI_NQZ2026, 1 (1).csv'
ES=ROOT/'data/databento/parallel_20261127/es_contract_source/ESZ2026_1m_20261127.csv'

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    old=json.loads((ROOT/'data/manifests/cross_asset_inventory_v25.json').read_text());records=[]
    nqcache=LEGACY/'nq_i04_2026/selected_contract_1min_2026.parquet';nt=pd.DatetimeIndex(pd.read_parquet(nqcache,columns=['timestamp']).timestamp)
    for symbol in ['ES','YM','RTY']:
        p=Path(f'D:/Projets/PKiller/data/bars/{symbol}_1m.csv');t=pd.DatetimeIndex(pd.to_datetime(pd.read_csv(p,usecols=['time']).time,unit='s',utc=True));ref=next(r for r in old['records'] if r['path']==p.as_posix())
        lo=max(t.min(),nt.min());hi=min(t.max(),nt.max());n=nt[(nt>=lo)&(nt<=hi)];common=n.intersection(t)
        records.append(dict(symbol=symbol,path=str(p),rows=len(t),first=t.min().isoformat(),last=t.max().isoformat(),sha256=digest(p),unchanged_since_v25=digest(p)==ref['sha256'],common_NQ_timestamps=len(common),duplicates=int(t.duplicated().sum()),contract_adjustment_verified=False,no_November=True,prices_not_decoded=True))
    naive=[]
    for filename in ['es_1m.parquet','es_5m.parquet']:
        p=Path('D:/Projets/lod_hod_final/data')/filename
        if not p.exists():continue
        t=pd.DatetimeIndex(pd.read_parquet(p,columns=['ts']).ts);assert t.tz is None;u=t.tz_localize('America/New_York',ambiguous='raise',nonexistent='raise').tz_convert('UTC')
        naive.append(dict(path=str(p),rows=len(t),stored_first=str(t.min()),corrected_UTC_first=u.min().isoformat(),corrected_UTC_last=u.max().isoformat(),timezone='NY_naive_proven_by_build_dataset.py_lines20_60',sha256=digest(p),prices_not_decoded=True))
    assert digest(ES)=='ebbced4fc8d659dfa22dbc20c18d5322be0337662c573fd383f9204fd60ca0d1'
    sources={};frames={}
    for symbol,p in [('NQ',NQ),('ES',ES)]:
        d=pd.read_csv(p,usecols=['time','open','high','low','close','Volume']);d['time']=pd.to_datetime(d.time,utc=True);a=d[['open','high','low','close','Volume']].to_numpy(float)
        valid=np.isfinite(a).all(axis=1)&(a[:,4]>=0)&(a[:,1]>=np.maximum(a[:,0],a[:,3]))&(a[:,2]<=np.minimum(a[:,0],a[:,3]))&(a[:,1]>=a[:,2]);assert valid.all();assert d.time.is_unique and d.time.is_monotonic_increasing;assert np.all(a[:,:4]*4==np.rint(a[:,:4]*4));frames[symbol]=d.set_index('time')
        sources[symbol]=dict(path=str(p),sha256=digest(p),rows=len(d),first=d.time.min().isoformat(),last=d.time.max().isoformat(),valid_OHLCV=True,ticks_valid=True,duplicates=0,contract=symbol+'Z2026',delivery='not_historical_received_at_certified')
    grid=[]
    for date in pd.bdate_range('2026-11-02','2026-11-25'):
        stamp=pd.Timestamp(date.date(),tz='America/New_York');start=stamp-pd.Timedelta(days=1)+pd.Timedelta(hours=18);end=stamp+pd.Timedelta(hours=17);expected=pd.date_range(start,end,freq='min',inclusive='left').tz_convert('UTC')
        grid.append(dict(day=str(date.date()),expected=len(expected),NQ_missing=len(expected.difference(frames['NQ'].index)),ES_missing=len(expected.difference(frames['ES'].index))))
    passed=all(r['NQ_missing']==0 and r['ES_missing']==0 for r in grid)
    result=dict(status='source_gate_passed_for_nominal_bar_end_replay' if passed else 'incomplete_source_grid',local_continuous_sources=records,NY_naive_sources=naive,November_outrights=sources,regular_grids=grid,regular_days=18,common_complete_days=sum(r['NQ_missing']==r['ES_missing']==0 for r in grid),gate_passed=passed,Nov26_and27_not_scored=True,no_predictive_score=True,no_raw_data_copied=True,calendars='ordinary_18NY_to17NY_on_Nov2_to25; not holiday/table supplier certification',receipt_caveat=True)
    (OUT/'source_audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(gate_passed=passed,common_complete_days=result['common_complete_days'],minute_intersections={r['symbol']:r['common_NQ_timestamps'] for r in records},NY_naive_sources=len(naive))),flush=True)

if __name__=='__main__':main()
