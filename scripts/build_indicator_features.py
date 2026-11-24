"""Build immutable causal publication snapshots from preholdout native bars."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from src.data.cme_calendar import build_calendar
from src.data.audited_dataset import prepare_snapshots
from src.features.reference_indicators import native_rejections,josh_events,quant_frame,auto_lit_profile,volatility
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'data/processed/indicator_examples_v4.json'
GROUPS={
 'base':['log_atr_price','observed_high','observed_low'],
 'quant':['quant_vwap','quant_sd','quant_z','quant_upper_sweeps','quant_lower_sweeps'],
 'kestrel':['kestrel_gk','kestrel_yz','kestrel_har']+[f'kestrel_{s}s_{side}_{key}' for s in [15,5] for side in ['long','short'] for key in ['count','distance','age']],
 'josh':[f'josh_{side}_{key}' for side in ['long','short'] for key in ['count','distance','age','eq_count']],
 'lit_auto':['lit_poc','lit_top','lit_bottom'],
 'market':['return_60','return_240','return_360','range_360','position_360','log_volume_360','prior_range','prior_body','weekday_sin','weekday_cos']}

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def frame(d,rule):
    return d.set_index('timestamp').resample(rule).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).dropna(subset=['open']).reset_index()

def feature_snapshot(e,m,events,daily):
    cutoff=e['cutoff']; anchor=e['anchor'];scale=e['atr']
    if anchor is None or scale is None or not np.isfinite(scale) or scale<=0:return {k:np.nan for ks in GROUPS.values() for k in ks},None
    stamps=m.available_at.astype('datetime64[ns, UTC]').astype('int64').to_numpy()
    limit=int(np.searchsorted(stamps,cutoff.value,side='right'))
    past=m.iloc[:limit]; window=past[past.available_at>cutoff-pd.Timedelta(hours=6)]
    f={k:np.nan for ks in GROUPS.values() for k in ks}
    f['log_atr_price']=np.log(scale/anchor)
    if e['observed']:
        f['observed_high']=(e['observed'][0]-anchor)/scale;f['observed_low']=(e['observed'][1]-anchor)/scale
    else:f['observed_high']=f['observed_low']=0.
    wd=pd.Timestamp(e['session']).dayofweek
    f.update(weekday_sin=np.sin(2*np.pi*wd/5),weekday_cos=np.cos(2*np.pi*wd/5))
    info=daily.loc[e['session']]
    for k in ['gk','yz','har']:f['kestrel_'+k]=info[k]*anchor/scale
    f['prior_range']=info['prior_range']/scale;f['prior_body']=info['prior_body']/scale
    if len(past):
        last=past.iloc[-1]
        # Old contract-history state is never substituted at roll. NaN is explicit.
        if cutoff-last.available_at<=pd.Timedelta(hours=80):
            f.update(quant_vwap=(last.vwap-anchor)/scale,quant_sd=last.sd/scale,
                quant_z=(last.close-last.vwap)/max(last.sd,.25),
                quant_upper_sweeps=float(window.upper_sweep.sum()),quant_lower_sweeps=float(window.lower_sweep.sum()),
                lit_poc=(last.lit_poc-anchor)/scale,lit_top=(last.lit_top-anchor)/scale,lit_bottom=(last.lit_bottom-anchor)/scale)
        for minutes in [60,240,360]:
            earlier=past[past.available_at<=cutoff-pd.Timedelta(minutes=minutes)]
            if len(earlier) and cutoff-pd.Timedelta(minutes=minutes)-earlier.iloc[-1].available_at<=pd.Timedelta(minutes=5):
                f[f'return_{minutes}']=(last.close-earlier.iloc[-1].close)/scale
    if len(window):
        h=window.high.max();l=window.low.min()
        f.update(range_360=(h-l)/scale,position_360=(window.close.iloc[-1]-l)/max(h-l,.25),log_volume_360=np.log1p(window.volume.sum()))
    recent=events[(events.available_at<=cutoff)&(events.available_at>cutoff-pd.Timedelta(hours=24))]
    for family,prefix in [('kestrel_15s','kestrel_15s'),('kestrel_5s','kestrel_5s'),('josh_closed_v36','josh')]:
        for side in ['long','short']:
            z=recent[(recent.family==family)&(recent.side==side)]
            f[f'{prefix}_{side}_count']=float(len(z))
            if len(z):
                last=z.iloc[-1]
                f[f'{prefix}_{side}_distance']=(last.price-anchor)/scale
                f[f'{prefix}_{side}_age']=(cutoff-last.available_at).total_seconds()/86400
            if prefix=='josh':f[f'josh_{side}_eq_count']=float((z.reason==2).sum()) if len(z) else 0.
    latest=past.iloc[-1].available_at if len(past) else None
    assert latest is None or latest<=cutoff
    return f,latest

def main():
    if OUTPUT.exists():raise FileExistsError('Snapshots are immutable')
    cal=build_calendar(); calendar=cal.set_index('session')
    bars=pd.read_parquet(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet')
    examples,ledger,_=prepare_snapshots(bars,cal,quality_policy='extrema_invariant_v3',max_missing_tr=14)
    base=examples['globex_open'];chosen=ledger.set_index('session').contract
    wall=bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['session']=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    minutes=wall.dt.hour*60+wall.dt.minute
    pause=(bars.session<'2021-06-28')&(minutes>=975)&(minutes<990)
    bars=bars[(bars.timestamp>=bars.session.map(calendar.start))&
        (bars.timestamp+pd.Timedelta(minutes=5)<=bars.session.map(calendar.end))&~pause]
    selected=bars[bars.contract==bars.session.map(chosen)].groupby('session',sort=False)
    daily=pd.DataFrame([dict(session=e['session'],high=e['hod'],low=e['lod'],previous_close=e['anchor']) for e in base]).set_index('session')
    daily['open']=selected.open.first();daily['close']=selected.close.last()
    gk=.5*np.log(daily.high/daily.low)**2-(2*np.log(2)-1)*np.log(daily.close/daily.open)**2
    ov=np.log(daily.open/daily.previous_close);oc=np.log(daily.close/daily.open)
    rs=np.log(daily.high/daily.close)*np.log(daily.high/daily.open)+np.log(daily.low/daily.close)*np.log(daily.low/daily.open)
    k=.34/(1.34+6/4)
    daily['gk']=np.sqrt(np.maximum(gk.rolling(5).mean(),0)).shift(2)
    daily['yz']=np.sqrt(np.maximum(ov.rolling(5).var(ddof=1)+k*oc.rolling(5).var(ddof=1)+(1-k)*rs.rolling(5).mean(),0)).shift(2)
    daily['har']=np.sqrt(np.maximum((gk+gk.rolling(5).mean()+gk.rolling(22).mean())/3,0)).shift(2)
    daily['adr']=(daily.high-daily.low).rolling(14).mean().shift(1)
    daily['prior_range']=(daily.high-daily.low).shift(1);daily['prior_body']=(daily.close-daily.open).where(daily.high.notna()).shift(1)
    by_contract={}
    for mode,rows in examples.items():
        for e in rows:
            e['mode']=mode
            if e['contract']:by_contract.setdefault(e['contract'],[]).append(e)
    audit=[];event_parts=[];all_rows=[]
    def process(parts,contract):
        d=pd.concat(parts,ignore_index=True).sort_values('timestamp',kind='stable')
        if d.timestamp.duplicated().any():raise ValueError('Duplicate native bars')
        assert d.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
        sid=d.session
        opening=sid.map(calendar.start);closing=sid.map(calendar.end)
        local=d.timestamp.dt.tz_convert('America/New_York')
        minutes=local.dt.hour*60+local.dt.minute
        pause=(sid<'2021-06-28')&(minutes>=975)&(minutes<990)
        valid=(d.timestamp>=opening)&(d.timestamp+pd.Timedelta(seconds=5)<=closing)&~pause
        d=d[valid].copy()
        events=pd.concat([native_rejections(d,15),native_rejections(d,5),josh_events(d,daily.adr.to_dict())],ignore_index=True).sort_values('available_at')
        m=quant_frame(frame(d,'1min'));m['available_at']=m.timestamp+pd.Timedelta(minutes=1)
        m['lit_poc'],m['lit_top'],m['lit_bottom']=auto_lit_profile(m.open.to_numpy(),m.high.to_numpy(),m.low.to_numpy(),m.close.to_numpy(),m.volume.to_numpy(dtype=float),volatility(m,14))
        for e in by_contract.get(contract,[]):
            f,latest=feature_snapshot(e,m,events,daily)
            e['features']=f;e['feature_source_latest']=latest
            all_rows.append(e)
        events['contract']=contract
        event_parts.append(events)
        audit.append(dict(contract=contract,native_5s_bars=len(d),one_minute_bars=len(m),events=events.groupby('family').size().to_dict(),
            reset_at_roll=True,first=str(d.timestamp.min()),last=str(d.timestamp.max())))
        print('Features',contract,'5s',len(d),'events',len(events),'snapshots',len(by_contract.get(contract,[])),flush=True)
    source=ROOT/'data/processed/databento_primary_5s_2017_2024.parquet'
    raw=pq.ParquetFile(source);parts=[];current=None;seen=set()
    for batch in raw.iter_batches(batch_size=100000, use_threads=False):
        for contract,g in batch.to_pandas().groupby('contract',sort=False):
            if current is not None and contract!=current:
                process(parts,current);seen.add(current);parts=[]
            if contract in seen:raise ValueError('Noncontiguous contract stream')
            current=contract;parts.append(g)
    if parts:process(parts,current)
    # First warmup day has no causal contract choice; preserve it with missing inputs.
    present={(e['mode'],e['session']) for e in all_rows}
    for mode,rows in examples.items():
        for e in rows:
            if (mode,e['session']) not in present:
                e['features']={k:np.nan for keys in GROUPS.values() for k in keys};e['feature_source_latest']=None;all_rows.append(e)
    all_rows.sort(key=lambda e:(e['mode'],e['session']))
    OUTPUT.write_text(json.dumps(json_safe(all_rows),separators=(',',':'))+'\n')
    pd.concat(event_parts,ignore_index=True).to_parquet(ROOT/'data/processed/indicator_events_v4.parquet',index=False)
    folder=ROOT/'results/indicator_feature_audit_v4';folder.mkdir(exist_ok=True)
    (folder/'contract_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    (ROOT/'configs/indicator_feature_groups_v4.json').write_text(json.dumps(GROUPS,indent=2)+'\n')
    manifest=dict(input=str(source.relative_to(ROOT)),input_sha256=digest(source),native_manifest='data/manifests/native_preholdout_v4.json',
        output=str(OUTPUT.relative_to(ROOT)),output_sha256=digest(OUTPUT),rows=len(all_rows),groups=GROUPS,
        holdout_price_rows_read=0,features_available_before_publication=True,
        source_reference_manifest='research/indicators/reference_sources_v4.json',
        limitations=['unadjusted contracts, reset at roll; no TradingView numerical parity certification',
        'manual LIT anchors unavailable: auto LIT is a separate challenger',
        'Josh V36 closed-core reconstruction only; no provisional live labels',
        'Kestrel daily volatility [2] on strict CME daily grid; VXN adjustment unavailable',
        '18h uses prior completed values; no current opening tick or unclosed bar',
        'retrospective vendor quality embargo; final boundary group still unread'])
    (ROOT/'data/manifests/indicator_features_v4.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Snapshots complete',len(all_rows),flush=True)

if __name__=='__main__':main()
