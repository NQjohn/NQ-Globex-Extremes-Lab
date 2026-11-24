"""Pre-registered diagnostic using real local history; never a validated score.

No raw prices are written to versioned output. The final holdout is excluded.
"""
import hashlib
import json
import platform
import subprocess
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.data.pipeline import session_bounds
from src.features.volatility import atr
from src.backtesting.walk_forward import walk_forward
from src.evaluation.metrics import evaluate
from src.prediction.store import save_once

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def prepare(config):
    data=pd.read_parquet(config['input'])
    # Reserve >=2025 before constructing features or accessing target distributions.
    data=data[data.td < pd.Timestamp(config['holdout_start'])].copy()
    data=data.rename(columns={'t':'timestamp','o':'open','h':'high','l':'low','c':'close','v':'volume','symbol':'contract'})
    data['timestamp']=pd.to_datetime(data.timestamp,utc=True).astype('datetime64[ns, UTC]')
    data['available_at']=data.timestamp+pd.Timedelta(minutes=5)
    data['session']=data.td.dt.strftime('%Y-%m-%d')
    if data.duplicated(['timestamp','contract']).any():
        raise ValueError('Duplicate inputs')
    if ((data.high < data[['open','close']].max(axis=1)) | (data.low > data[['open','close']].min(axis=1))).any():
        raise ValueError('Invalid OHLC')
    daily=data.groupby('session').agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),
                    n=('timestamp','size'),contract=('contract','first'),contracts=('contract','nunique'),
                    first=('timestamp','min'),last=('timestamp','max')).reset_index()
    calendar=pd.DataFrame({'session':pd.bdate_range(daily.session.min(),config['holdout_start'],inclusive='left').strftime('%Y-%m-%d')})
    daily=calendar.merge(daily,on='session',how='left')
    bounds=[session_bounds(s) for s in daily.session]
    daily['start']=[b[0] for b in bounds]; daily['end']=[b[1] for b in bounds]
    daily['complete']=(daily.n==276)&(daily.contracts==1)&(daily['first']==daily.start)&(daily['last']==daily.end-pd.Timedelta(minutes=5))
    run=(daily.contract.ne(daily.contract.shift())|~daily.complete|~daily.complete.shift(1,fill_value=False)).cumsum()
    daily['atr_at_close']=np.nan
    for _,g in daily.groupby(run):
        if g.complete.all():
            daily.loc[g.index,'atr_at_close']=atr(g).to_numpy()
    daily['atr_known']=daily.atr_at_close.shift(1)
    # Per-session completed-bar observations for midnight; no live OHLC data used.
    groups={sid:g for sid,g in data.groupby('session',sort=False)}
    ordered=data.sort_values('available_at')
    examples={}
    for mode in ['globex_open','midnight']:
        cutoffs=pd.DataFrame({'session':daily.session,'cutoff':daily.start if mode=='globex_open' else pd.to_datetime(daily.session+' 00:00').dt.tz_localize('America/New_York').dt.tz_convert('UTC')})
        cutoffs['cutoff']=cutoffs.cutoff.astype('datetime64[ns, UTC]')
        matches=pd.merge_asof(cutoffs.sort_values('cutoff'),ordered[['available_at','close','contract']].rename(columns={'contract':'anchor_contract'}),left_on='cutoff',right_on='available_at',direction='backward').set_index('session')
        rows=[]
        for r in daily.itertuples():
            m=matches.loc[r.session]; cutoff=m.cutoff
            obs=groups.get(r.session,pd.DataFrame())
            if len(obs):
                before=obs[obs.available_at<=cutoff]; future=obs[obs.timestamp>=cutoff]
            else:
                before=future=pd.DataFrame()
            fresh=pd.notna(m.available_at) and cutoff-m.available_at<=pd.Timedelta(hours=74 if mode=='globex_open' else 1)
            same=m.anchor_contract==r.contract
            rows.append(dict(session=r.session,cutoff=cutoff,end=r.end,contract=r.contract,
                anchor=float(m.close) if pd.notna(m.close) else np.nan,atr=r.atr_known,
                valid=bool(r.complete and fresh and same and pd.notna(r.atr_known)),
                hod=float(r.high) if pd.notna(r.high) else None,lod=float(r.low) if pd.notna(r.low) else None,
                observed=(float(before.high.max()),float(before.low.min())) if len(before) else None,
                future_hod=float(future.high.max()) if len(future) else None,future_lod=float(future.low.min()) if len(future) else None))
        examples[mode]=rows
    return daily,examples


def main():
    config=json.loads((ROOT/'configs/exploratory_v1.json').read_text())
    exp=config['experiment_id']; result_path=ROOT/f'results/{exp}.json'
    if result_path.exists():
        raise FileExistsError('Use a new registered experiment id')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    daily,examples=prepare(config)
    manifest={'data_kind':'real_local_derived_not_synthetic','file':Path(config['input']).name,'sha256':sha(config['input']),
              'source_method':'prior observed session maximum volume outright; no back adjustment; inherited derivative not independently rebuilt',
              'license':'redistribution_not_established_no_raw_upload','holdout_start':config['holdout_start'],
              'development_validation_sessions':len(daily),'complete_nominal_sessions':int(daily.complete.sum()),
              'calendar':'nominal_unverified','python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__}
    save_once(ROOT/f'data/manifests/{exp}.json',manifest)
    leaderboard=[]; results=[]
    for mode,ex in examples.items():
        for model in config['models']:
            for wm in config['width_models']:
                rows=walk_forward(ex,model,wm,min_train=config['min_train'],train_window=config['train_window'],evaluation_start=config['evaluation_start'])
                metrics=evaluate(rows)
                future=[{**r,'hod':r['future_hod'],'lod':r['future_lod']} for r in rows] if mode=='midnight' else []
                strata={}
                for key,fn in [('year',lambda s:s[:4]),('month',lambda s:s[:7]),('weekday',lambda s:str(pd.Timestamp(s).dayofweek))]:
                    strata[key]={}
                    for value in sorted({fn(r['session']) for r in rows}):
                        subset=[r for r in rows if fn(r['session'])==value]
                        # Only coverage counts for small strata; no unjustified subgroup CI.
                        good=[(r.get('hod_zone') is not None and r['hod'] is not None and r['hod_zone'][0]<=r['hod']<=r['hod_zone'][1],
                               r.get('lod_zone') is not None and r['lod'] is not None and r['lod_zone'][0]<=r['lod']<=r['lod_zone'][1]) for r in subset]
                        strata[key][value]={'sessions':len(good),'hod_accuracy':float(np.mean([h for h,l in good])),
                                            'lod_accuracy':float(np.mean([l for h,l in good])),'joint_accuracy':float(np.mean([h and l for h,l in good]))}
                formed={key:int(sum(bool(r.get(key)) for r in rows)) for key in ['hod_already_formed','lod_already_formed']} if mode=='midnight' else None
                record=dict(mode=mode,model=model,width_model=wm,metrics=metrics,future_only_metrics=evaluate(future) if future else None,
                            already_formed_counts=formed,strata=strata,
                            missing_reasons=pd.Series([r['reason'] for r in rows if r['reason']]).value_counts().to_dict())
                results.append(record)
                leaderboard.append(dict(experiment_id=exp,status='exploratory_unverified_calendar',mode=mode,model=model,width_model=wm,
                    **{k:metrics[k] for k in ['sessions','hod_accuracy','lod_accuracy','joint_accuracy','mean_width']},commit=commit,data_manifest=f'data/manifests/{exp}.json'))
                print(mode,model,wm,'joint',metrics['joint_accuracy'],'valid',metrics['valid_predictions'],'/',metrics['sessions'],flush=True)
    save_once(result_path,dict(experiment_id=exp,code_commit=commit,config=config,manifest=manifest,results=results,
                              limitations=['not a validated CME calendar','missing sessions penalized conservatively','no indicator ablations','historical data already researched in other projects','2025+ not evaluated']))
    pd.DataFrame(leaderboard).sort_values('joint_accuracy',ascending=False).to_csv(ROOT/'results/LEADERBOARD_EXPLORATORY.csv',index=False)
    with (ROOT/'results/EXPERIMENT_REGISTRY.csv').open('a',encoding='utf-8') as f:
        f.write(f'{exp},completed_exploratory,configs/exploratory_v1.json,{commit},data/manifests/{exp}.json,results/{exp}.json,unverified_calendar_no_production\n')


if __name__=='__main__':
    main()
