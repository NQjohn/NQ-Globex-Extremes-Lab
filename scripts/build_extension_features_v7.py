"""Augment frozen snapshots using only pre-2025 cached bars and ended sessions."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from src.data.cme_calendar import build_calendar
from src.features.extension_context import path_features,liquidity_features,PATH_COLUMNS,LIQUIDITY_COLUMNS
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    dest=ROOT/'data/processed/extension_examples_v7.json'
    if dest.exists():raise FileExistsError('Immutable feature snapshots')
    source=ROOT/'data/processed/indicator_examples_iv_v6.json';rows=json.loads(source.read_text())
    for e in rows:
        for k in ['cutoff','end','feature_source_latest']:
            if e.get(k) is not None:e[k]=pd.Timestamp(e[k])
        assert e['session']<'2025-01-01'
    cal=build_calendar();cal=cal[cal.is_open].set_index('session')
    bars=pd.read_parquet(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet')
    assert bars.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    wall=bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    sid=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    minutes=wall.dt.hour*60+wall.dt.minute
    mask=(bars.timestamp>=sid.map(cal.start))&(bars.available_at<=sid.map(cal.end))&~((sid<'2021-06-28')&(minutes>=975)&(minutes<990))
    by_contract={c:g.sort_values('timestamp') for c,g in bars[mask].groupby('contract',sort=False)}
    empty=bars.iloc[:0]
    records=[]
    for e in rows:
        if e['mode']=='globex_open':
            d=pd.Timestamp(e['session'])
            records.append(dict(session=e['session'],end=e['end'],hod=e['hod'],lod=e['lod'],contract=e['contract'],
                week=str(d.to_period('W-SUN')),month=e['session'][:7]))
    order=cal.index.tolist();prior={s:order[i-1] if i else None for i,s in enumerate(order)}
    audit=[]
    for e in rows:
        sid=e['session'];cut=e['cutoff'];contract=e['contract'];d=by_contract.get(contract,empty)
        if e['mode']=='midnight':start=cal.loc[sid,'start'];stop=cut
        else:
            prev=prior.get(sid)
            start=cal.loc[prev,'start'] if prev else cut;stop=cal.loc[prev,'end'] if prev else cut
        p,stamp=path_features(d,cut,start,stop,e['atr'])
        l,dstamp=liquidity_features(records,cut,sid,e['anchor'],e['atr'],e['observed'],e['features'],contract)
        e['features'].update(p);e['features'].update(l)
        known=[s for s in [e.get('feature_source_latest'),stamp,dstamp] if s is not None]
        e['feature_source_latest']=max(known) if known else None
        assert e['feature_source_latest'] is None or e['feature_source_latest']<=cut
        audit.append(dict(mode=e['mode'],session=sid,path_finite=sum(np.isfinite(v) for v in p.values()),
            liquidity_finite=sum(np.isfinite(v) for v in l.values())))
    dest.write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/indicator_feature_groups_iv_v6.json').read_text())
    groups.update(path=PATH_COLUMNS,liquidity=LIQUIDITY_COLUMNS)
    (ROOT/'configs/extension_feature_groups_v7.json').write_text(json.dumps(groups,indent=2)+'\n')
    folder=ROOT/'results/extension_feature_audit_v7';folder.mkdir(exist_ok=True)
    pd.DataFrame(audit).to_csv(folder/'availability.csv',index=False)
    manifest=dict(input=str(source.relative_to(ROOT)),input_sha256=sha(source),output=str(dest.relative_to(ROOT)),
        output_sha256=sha(dest),bar_cache='data/processed/databento_5m_all_contracts_2017_2024.parquet',
        bar_cache_sha256=sha(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet'),rows=len(rows),holdout_price_rows_read=0,
        policy='5m closed paths only; 18h uses last completed session, midnight uses current prefix; prior period levels from ended records only',
        screenshot_claim='Lambda_sigma(MD) conceptual framework; no computable equation or verified 95-percent HOD/LOD coverage supplied')
    (ROOT/'data/manifests/extension_features_v7.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Extension snapshots built',len(rows),flush=True)

if __name__=='__main__':main()
