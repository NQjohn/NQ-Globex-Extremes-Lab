"""Bounded source-only within-parent extrema interval-order representation."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n01 as core

SOURCE=core.LAB/'data/processed/databento_primary_5s_2017_2024.parquet'
MANIFEST=core.LAB/'data/manifests/native_preholdout_v4.json'
OUT=core.ROOT/'research/kestrel/nq_n16_source_20261126'
PROTOCOL=core.ROOT/'docs/NQ_N16_INTRABAR_ORDER_SOURCE_PROTOCOL.md'

def profile(native,parents,session,contract,publication):
    """Return unavailable on source mismatch, without any final target argument."""
    pub=pd.Timestamp(publication);assert pub.tzinfo is not None
    start=pub-pd.Timedelta(hours=6);expected=pd.date_range(start,periods=71,freq='5min')
    # Source/session/contract/availability fences before numerical inspection.
    z=native[(native.session==session)&(native.contract==contract)].copy()
    z=z[(z.timestamp>=start)&(z.timestamp+pd.Timedelta(seconds=65)<=pub)]
    z=z[z.timestamp.dt.floor('5min').isin(expected)].sort_values('timestamp')
    p=parents[(parents.contract==contract)&parents.timestamp.isin(expected)].sort_values('timestamp')
    missing=lambda why:dict(available=False,value=None,reason=why)
    if len(p)!=71 or p.timestamp.duplicated().any() or list(p.timestamp)!=list(expected):return missing('parent_grid')
    if z.empty or z.timestamp.duplicated().any():return missing('native_empty_or_duplicate')
    ns=pd.DatetimeIndex(z.timestamp).as_unit('ns').asi8
    if np.any(ns%(5*10**9)):return missing('native_off_grid')
    values=z[['open','high','low','close','volume']].to_numpy(float)
    if not np.isfinite(values).all() or np.any(values[:,4]<0) or np.any(values[:,1]<np.maximum(values[:,0],values[:,3])) or np.any(values[:,2]>np.minimum(values[:,0],values[:,3])):return missing('native_ohlcv')
    weighted=total=0.;ties=0;counts=[];records=[]
    grouped={key:g for key,g in z.groupby(z.timestamp.dt.floor('5min'),sort=True)}
    for row in p.itertuples():
        g=grouped.get(row.timestamp)
        if g is None:return missing('native_parent_absent')
        aggregate=[g.open.iloc[0],g.high.max(),g.low.min(),g.close.iloc[-1],g.volume.sum()]
        if not np.array_equal(aggregate,[row.open,row.high,row.low,row.close,row.volume]):return missing('native_parent_mismatch')
        th=g.loc[g.high==row.high,'timestamp'].iloc[0];tl=g.loc[g.low==row.low,'timestamp'].iloc[0]
        separation=(th-tl).total_seconds();width=float(row.high-row.low);weighted+=width*separation;total+=width;ties+=int(th==tl);counts.append(len(g))
        records.append(dict(parent=row.timestamp.isoformat(),first_high_interval=th.isoformat(),first_low_interval=tl.isoformat(),unresolved_same_interval=bool(th==tl)))
    return dict(available=True,value=weighted/(300*total) if total>0 else 0.,reason=None,parents=71,native_rows=len(z),same_interval_ties=ties,min_records_per_parent=min(counts),max_source_available_at=(z.timestamp.max()+pd.Timedelta(seconds=65)).isoformat(),parent_first=expected[0].isoformat(),parent_last=expected[-1].isoformat(),intervals=records)

def metadata_preflight():
    m=json.loads(MANIFEST.read_text());assert m['holdout_price_rows_read']==0
    assert m['cache_sha256']==core.digest(SOURCE)
    f=pq.ParquetFile(SOURCE);index=f.schema.names.index('timestamp');groups=[]
    for i in range(f.num_row_groups):
        stat=f.metadata.row_group(i).column(index).statistics
        assert stat is not None and stat.has_min_max and stat.max<pd.Timestamp('2025-01-01',tz='UTC')
        groups.append(dict(group=i,first=str(stat.min),last=str(stat.max)))
    identities=pd.read_parquet(core.DATA,columns=['instrument_id','contract']).drop_duplicates()
    assert not identities.instrument_id.duplicated().any()
    symbols=dict(zip(identities.instrument_id,identities.contract));native_days={};ambiguous=[]
    for i in range(f.num_row_groups):
        rg=f.metadata.row_group(i);ss=rg.column(f.schema.names.index('session')).statistics;cs=rg.column(f.schema.names.index('contract')).statistics
        if ss is None or cs is None or not ss.has_min_max or not cs.has_min_max or ss.min!=ss.max or cs.min!=cs.max:ambiguous.append(i);continue
        native_days.setdefault(ss.min,set()).add(cs.min)
    old=json.loads((core.OUT/'data_audit.json').read_text())['sessions'];matching=[]
    for r in old:
        native=native_days.get(r['day'],set());selected=symbols.get(r['contract']);status='no_unambiguous_native_metadata' if not native else 'same_contract' if native=={selected} else 'different_or_ambiguous_contract'
        matching.append(dict(day=r['day'],Q01_instrument_id=r['contract'],Q01_symbol=selected,native_symbols=sorted(native),status=status))
    summary={s:sum(r['status']==s for r in matching) for s in ['same_contract','different_or_ambiguous_contract','no_unambiguous_native_metadata']}
    core.save(OUT/'contract_metadata_audit.json',dict(status='metadata_identity_only_not_source_price_coverage',summary=summary,ambiguous_rowgroups=ambiguous,sessions=matching,selection_policy='Q01 previous observed-day volume; never substitute native primary'))
    core.save(OUT/'preflight.json',dict(status='source_feasible_metadata_only_no_real_feature_or_predictive_scores',source_sha256=core.digest(SOURCE),manifest_sha256=core.digest(MANIFEST),schema=str(f.schema_arrow),rows=f.metadata.num_rows,rowgroups=f.num_row_groups,first=min(z['first'] for z in groups),last=max(z['last'] for z in groups),native_payload_rows_decoded=0,old_5m_identity_columns_only=True,coverage_not_yet_established=True,contract_metadata_summary=summary,source_code_sha256=core.digest(Path(__file__)),protocol_sha256=core.digest(PROTOCOL),next='Stream only fenced native cache; source-only71parent parity/availability audit before any fit, no contract substitution',new_level_evaluations=0,cumulative_level_evaluations=41))
    print('N16 metadata/hash preflight passed; no feature payload or fit yet',flush=True)

if __name__=='__main__':metadata_preflight()
