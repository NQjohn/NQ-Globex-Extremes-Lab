"""Inventory acquired exports and existing sources, without predictive scores."""
import csv
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n01 as core

OUT=core.ROOT/'research/kestrel/nq_source_access_20261127'
PRIVATE=core.ROOT/'data/databento/nq_source_access_20261127'


def main():
    OUT.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True);exports=[]
    for name in ['CME_MINI_NQZ2026, 30S.csv','CME_MINI_NQZ2026, 1.csv','CME_MINI_NQZ2026, 1 (1).csv']:
        p=Path('C:/Users/John/Downloads')/name;dest=PRIVATE/name
        with dest.open('xb') as f:f.write(p.read_bytes())
        with dest.open(encoding='utf-8-sig',newline='') as f:rr=list(csv.reader(f))
        exports.append(dict(name=name,rows=len(rr)-1,columns=rr[0],first=rr[1][0],last=rr[-1][0],sha256=core.digest(dest),raw_private=True))
    p=PRIVATE/'CME_MINI_NQZ2026, 1 (1).csv';d=pd.read_csv(p,usecols=['time','open','high','low','close','Volume']);d['time']=pd.to_datetime(d.time,utc=True);assert d.time.is_monotonic_increasing and d.time.is_unique
    a=d[['open','high','low','close','Volume']].to_numpy(float);valid=np.isfinite(a).all(axis=1)&(a[:,4]>=0)&(a[:,1]>=np.maximum(a[:,0],a[:,3]))&(a[:,2]<=np.minimum(a[:,0],a[:,3]))&(a[:,1]>=a[:,2]);assert valid.all();assert np.all(a[:,:4]*4==np.rint(a[:,:4]*4))
    regular=[]
    for date in pd.bdate_range('2026-11-02','2026-11-25'):
        start=(pd.Timestamp(date.date(),tz='America/New_York')-pd.Timedelta(days=1))+pd.Timedelta(hours=18);end=pd.Timestamp(date.date(),tz='America/New_York')+pd.Timedelta(hours=17);expected=pd.date_range(start,end,freq='min',inclusive='left').tz_convert('UTC');z=d[d.time.isin(expected)]
        regular.append(dict(day=str(date.date()),expected_minutes=len(expected),observed_minutes=len(z),missing_minutes=len(expected.difference(z.time)),outside_rows_not_substituted=True))
    full=[r['day'] for r in regular if r['missing_minutes']==0];price_summary=dict(min_observed=float(a[:,:4].min()),max_observed=float(a[:,:4].max()),median_close=float(np.median(a[:,3])),not_a_yearwide_or_cross_source_volatility_comparison=True)
    inventory=json.loads(Path('D:/Projets/nq_globex_extreme_lab/data/manifests/cross_asset_inventory_v25.json').read_text());other=[]
    for r in inventory['records']:
        if r.get('symbol') not in ['ES','YM','RTY']:continue
        p=Path(r['path'])
        if p.exists():other.append({k:r[k] for k in ['path','symbol','rows','minimum','maximum','columns','contract_adjustment_policy_verified'] if k in r}|dict(snapshot_hash_unchanged=core.digest(p)==r['sha256'],historical_receipt_certified=False))
    native=[]
    for p in [Path('C:/Users/John/Documents/NQ.parquet'),Path('D:/Projets/nq_globex_extreme_lab/data/processed/databento_primary_5s_2017_2024.parquet')]:
        q=pq.ParquetFile(p);native.append(dict(path=str(p),rows=q.metadata.num_rows,rowgroups=q.metadata.num_row_groups,columns=q.schema_arrow.names,price_rows_not_decoded=True,not_aggressor_or_orderbook=True))
    core.save(OUT/'source_audit.json',dict(status='actual_UI_access_and_export_verified_no_predictive_score',received_now=pd.Timestamp.now(tz='UTC').isoformat(),exports=exports,NQ_November_regular_grid=regular,regular_grid_complete_days=full,regular_grid_convention='18NY_to17NY_weekdays_Nov2_to25; product holiday table still required before scoring Thanksgiving',Thanksgiving_and_current_session_not_certified=True,current_last_minute_may_be_partial=True,OHLCV_physical_valid=True,ticks_valid=True,duplicate_timestamps=0,price_summary=price_summary,other_local_sources=other,native_local_sources=native,footprint_UI=dict(default_calculation='Up/down price volume',tick_checkbox=False,tick_access='upgrade_required',current_plan='Premium',requested_plan='Ultimate',no_purchase=True,actual_NQ_symbol='CME_MINI:NQZ2026',contract_adjustment_not_applicable_to_outright=True,ATR_row_size=14,display='Cluster',type='Buy and sell',imbalance_percent=300,summary='Info box',exported_footprint_cells=False,market_open_not_latency_certificate=True),restoration=dict(symbol='MNQ1!',interval='30S',Candles=True,B_ADJ=True,temporary_Volume_removed=True,undo_stack_back_to_initial_disabled=True,no_saved_layout_or_alert_or_script_edits=True),no_predictive_fit_or_score=True))
    print('Source audit:',len(exports),'exports;',len(full),'complete regular grids;',len(other),'other snapshots checked',flush=True)


if __name__=='__main__':main()
