"""Augment frozen preholdout snapshots; never decode the original final reserve."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.data.cme_calendar import build_calendar
from src.features.market_math import (VOL_COLUMNS,DEV_COLUMNS,CLOCK_COLUMNS,CAL_COLUMNS,
    fit_gjr,daily_vol_features,closed_path,log_increments,deviation_features,clock_features,calendar_features)
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    with Path(p).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def main():
    dest=ROOT/'data/processed/market_math_examples_v8.json'
    if dest.exists():raise FileExistsError('Immutable feature snapshots')
    source=ROOT/'data/processed/extension_examples_v7.json'
    rows=json.loads(source.read_text())
    for e in rows:
        if e['session']>='2025-01-01':raise ValueError('Final reserve is closed')
        for k in ['cutoff','end','feature_source_latest']:
            if e.get(k) is not None:e[k]=pd.Timestamp(e[k])
    cal=build_calendar();cal=cal[cal.is_open].set_index('session')
    cache=ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet'
    b=pd.read_parquet(cache)
    if b.timestamp.max()>=pd.Timestamp('2025-01-01T00:00Z'):raise ValueError('Final reserve is closed')
    wall=b.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    b['session']=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    m=wall.dt.hour*60+wall.dt.minute
    keep=(b.timestamp>=b.session.map(cal.start))&(b.available_at<=b.session.map(cal.end))
    keep &= ~((b.session<'2021-06-28')&(m>=975)&(m<990))
    b=b[keep].sort_values(['timestamp','contract'])
    by_contract={c:g for c,g in b.groupby('contract',sort=False)}
    by_session={(s,c):g for (s,c),g in b.groupby(['session','contract'],sort=False)}
    empty=b.iloc[:0];daily=[]
    for e in rows:
        if e['mode']!='globex_open' or not e['training_valid']:continue
        z=by_session[(e['session'],e['contract'])]
        r=log_increments(z);local=z.timestamp.dt.tz_convert('America/New_York')
        slots=(local.dt.hour*12+local.dt.minute//5).to_numpy()
        profile=np.bincount(slots,weights=r*r,minlength=288)
        daily.append(dict(session=e['session'],end=e['end'],contract=e['contract'],
            return_=float(np.log(z.close.iloc[-1]/e['anchor'])),rv=float(np.sum(r*r)),
            rv_up=float(np.sum(np.maximum(r,0)**2)),rv_down=float(np.sum(np.minimum(r,0)**2)),
            parkinson=float(np.log(e['hod']/e['lod'])**2/(4*np.log(2))),
            log_range=float(np.log(e['hod']/e['lod'])),clock=profile))
    for p in daily:p['return']=p.pop('return_')
    schedules=json.loads((ROOT/'configs/macro_schedules_v8.json').read_text())
    session_order=cal.index.tolist();prior={s:session_order[i-1] if i else None for i,s in enumerate(session_order)}
    gjr_cache={};audit=[]
    # Sort by publication so monthly fits are anchored at the first causal cutoff.
    for e in sorted(rows,key=lambda e:e['cutoff']):
        sid=e['session'];cut=e['cutoff'];contract=e['contract'];anchor=e['anchor'];atr=e['atr']
        past=[d for d in daily if d['end']<=cut][-504:]
        month=sid[:7]
        if month not in gjr_cache:
            fit=fit_gjr([d['return'] for d in past])
            gjr_cache[month]=(fit,past[-1]['end'] if past else None)
        gjr,fit_end=gjr_cache[month]
        v=daily_vol_features(past,cut,anchor,atr,gjr)
        if np.isfinite(v['rv20']) and v['rv20']>0 and e['features'].get('log_vxn') is not None:
            iv=np.exp(e['features']['log_vxn'])/100/np.sqrt(252)
            v['vxn_rv_ratio']=float(iv*anchor/atr/v['rv20'])
        d=by_contract.get(contract,empty)
        if e['mode']=='midnight':
            start=cal.loc[sid,'start'];stop=cut
        else:
            prev=prior.get(sid)
            start=cal.loc[prev,'start'] if prev else cut;stop=cal.loc[prev,'end'] if prev else cut
        path=closed_path(d,cut,start,stop)
        week_start=pd.Timestamp(sid)-pd.Timedelta(days=pd.Timestamp(sid).dayofweek)
        # Trading week starts Sunday 18 NY; only this exact contract is pooled.
        ws=(week_start-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).tz_localize('America/New_York').tz_convert('UTC')
        week=closed_path(d,cut,ws)
        clock=clock_features(past,path,cut,anchor,atr,cal.loc[sid,'start'],cal.loc[sid,'end'])
        share=clock.get('clock_remaining_share',np.nan)
        dev=deviation_features(path,week,cut,anchor,atr,v['ewma94'],share,e['observed'])
        calendar,stamp=calendar_features(sid,cut,schedules)
        e['features'].update(v);e['features'].update(dev);e['features'].update(clock);e['features'].update(calendar)
        stamps=[x for x in [e['feature_source_latest'],past[-1]['end'] if past else None,
            path.available_at.max() if len(path) else None,week.available_at.max() if len(week) else None,stamp] if x is not None]
        e['feature_source_latest']=max(stamps,default=None)
        e['math_gjr_fit_end']=fit_end
        e['math_gjr_fit_success']=gjr is not None
        assert e['feature_source_latest'] is None or e['feature_source_latest']<=cut
        assert fit_end is None or fit_end<=cut
        audit.append(dict(mode=e['mode'],session=sid,**{g:sum(np.isfinite(e['features'][k]) for k in ks)
            for g,ks in [('vol_math',VOL_COLUMNS),('deviations',DEV_COLUMNS),('clock',CLOCK_COLUMNS),('calendar',CAL_COLUMNS)]}))
        if len(audit)%500==0:print('snapshots',len(audit),flush=True)
    dest.write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/extension_feature_groups_v7.json').read_text())
    groups.update(vol_math=VOL_COLUMNS,deviations=DEV_COLUMNS,clock=CLOCK_COLUMNS,calendar=CAL_COLUMNS)
    (ROOT/'configs/market_math_feature_groups_v8.json').write_text(json.dumps(groups,indent=2)+'\n')
    pd.DataFrame(audit).to_csv(ROOT/'results/MARKET_MATH_V8_FEATURE_AVAILABILITY.csv',index=False)
    manifest=dict(input=str(source.relative_to(ROOT)),input_sha256=sha(source),output=str(dest.relative_to(ROOT)),
        output_sha256=sha(dest),bar_cache=str(cache.relative_to(ROOT)),bar_cache_sha256=sha(cache),
        macro_config_sha256=sha(ROOT/'configs/macro_schedules_v8.json'),rows=len(rows),holdout_price_rows_read=0,
        bls_years=sorted(schedules['bls']),fomc_years=sorted(schedules['fomc']),
        policy='closed same-contract 5m increments; daily only certified ended sessions; scheduled macro flags with conservative known_at; unknown years missing')
    (ROOT/'data/manifests/market_math_features_v8.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Market-math snapshots built',len(rows),flush=True)

if __name__=='__main__':main()
