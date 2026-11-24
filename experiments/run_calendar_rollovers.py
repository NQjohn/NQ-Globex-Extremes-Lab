"""Rerun fixed baselines after calendar/rollover repairs; no final-test release."""
import hashlib
import json
import subprocess
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.data.cme_calendar import build_calendar
from src.data.audited_dataset import prepare_snapshots
from src.backtesting.walk_forward import walk_forward
from src.evaluation.metrics import evaluate
from src.prediction.store import save_once
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    config_path=sys.argv[1] if len(sys.argv)>1 else 'configs/calendar_rollovers_v2.json'
    config=json.loads((ROOT/config_path).read_text())
    if config['evaluation_end']>='2025-01-01' or config['holdout_start']!='2025-01-01':
        raise ValueError('Final-test fence cannot be changed by this experiment')
    exp=config['experiment_id']; output=ROOT/f'results/{exp}.json'
    if output.exists():
        raise FileExistsError('Use new experiment id; results are immutable')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    data=pd.read_parquet(ROOT/config['input'])
    examples,ledger,rolls=prepare_snapshots(data,build_calendar(config['development_start'],config['evaluation_end']),
        quality_policy=config.get('quality_policy','strict'),max_missing_tr=config.get('max_missing_tr',0))
    audit_folder=ROOT/config.get('audit_folder','results/audit_calendar_rollovers_v2')
    if 'quality_policy' in config:
        audit_folder.mkdir(exist_ok=True)
        ledger.to_csv(audit_folder/'session_audit.csv',index=False)
        rolls.to_csv(audit_folder/'rollover_audit.csv',index=False)
    verified_sessions=set(ledger.loc[ledger.calendar_verified,'session'])
    results=[]; scores=[]; journals=[]
    for mode,ex in examples.items():
        for model in config['models']:
            for wm in config['width_models']:
                rows=walk_forward(ex,model,wm,min_train=config['min_train'],train_window=config['train_window'],evaluation_start=config['evaluation_start'])
                assert rows and all(r['session']<config['holdout_start'] for r in rows)
                metrics=evaluate(rows)
                future=[{**r,'hod':r['future_hod'],'lod':r['future_lod']} for r in rows] if mode=='midnight' else []
                path=ROOT/f'data/processed/{exp}_{mode}_{model}_{wm}_journal.json'
                save_once(path,json_safe(rows))
                journals.append(dict(file=str(path.relative_to(ROOT)),sha256=sha(path),rows=len(rows),redistributed=False))
                strata={}
                for key,fn in [('year',lambda s:s[:4]),('month',lambda s:s[:7]),('weekday',lambda s:str(pd.Timestamp(s).dayofweek))]:
                    strata[key]={}
                    for value in sorted({fn(r['session']) for r in rows}):
                        subset=[r for r in rows if fn(r['session'])==value]
                        good=[(r['hod_zone'] is not None and r['hod'] is not None and r['hod_zone'][0]<=r['hod']<=r['hod_zone'][1],
                               r['lod_zone'] is not None and r['lod'] is not None and r['lod_zone'][0]<=r['lod']<=r['lod_zone'][1]) for r in subset]
                        strata[key][value]=dict(sessions=len(good),joint_accuracy=sum(h and l for h,l in good)/len(good),
                            hod_accuracy=sum(h for h,l in good)/len(good),lod_accuracy=sum(l for h,l in good)/len(good),
                            missing_predictions=sum(r['hod_zone'] is None for r in subset),unscorable_targets=sum(r['hod'] is None for r in subset))
                formed={k:sum(bool(r.get(k)) for r in rows) for k in ['hod_already_formed','lod_already_formed']} if mode=='midnight' else None
                paired_regular=[r for r in rows if r['session'] in verified_sessions]
                record=dict(mode=mode,model=model,width_model=wm,metrics=metrics,strata=strata,
                    future_only_metrics=evaluate(future) if future else None,already_formed_counts=formed,
                    regular_calendar_cohort_metrics=evaluate(paired_regular),
                    missing_reasons=pd.Series([r['reason'] for r in rows if r['reason']]).value_counts().to_dict())
                results.append(record)
                scores.append(dict(experiment_id=exp,status=config['status'],mode=mode,model=model,width_model=wm,
                    **{k:metrics[k] for k in ['sessions','valid_predictions','missing_predictions','unscorable_targets','hod_accuracy','lod_accuracy','joint_accuracy','mean_width']},
                    commit=commit,data_manifest=config['input_manifest']))
                print(mode,model,wm,metrics['valid_predictions'],'/',metrics['sessions'],'joint',round(metrics['joint_accuracy'],6),flush=True)
    save_once(ROOT/f'data/manifests/{exp}.json',dict(input_sha256=sha(ROOT/config['input']),input_manifest=config['input_manifest'],
        calendar_sha256=sha(ROOT/'configs/cme_nq_calendar_2017_2024_v2.csv'),journals=journals,holdout_price_rows_read=0))
    save_once(output,dict(experiment_id=exp,code_commit=commit,config=config,results=results,
        availability_audit=str(audit_folder.relative_to(ROOT)),
        limitations=['holiday exceptions reviewed but annual CME archives not fully certified','strict empty-bar gaps remain unproven feed incidents',
                     '2017-2018 development warmup only; no hyperparameter tuning','post-2024 prices never decoded or scored',
                     'baseline anchors use completed close, not opening tick; no production promotion']))
    pd.DataFrame(scores).sort_values('joint_accuracy',ascending=False).to_csv(ROOT/f'results/{exp}_LEADERBOARD.csv',index=False)
    with (ROOT/'results/EXPERIMENT_REGISTRY.csv').open('a',encoding='utf-8') as f:
        f.write(f'{exp},completed_calendar_rollover_research,{config_path},{commit},data/manifests/{exp}.json,results/{exp}.json,partial_holiday_certification_no_production\n')


if __name__=='__main__':
    main()
