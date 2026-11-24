"""Run preregistered feature ablations; price holdout and width caps stay fenced."""
from pathlib import Path
import sys,json,hashlib,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.models.indicator_research import MonthlyBooster,neighbor_samples
from src.models.baselines import joint_maximum_mass
from src.prediction.zones import width
from src.prediction.feasible_support import align_to_observed
from src.prediction.store import save_once
from src.evaluation.metrics import evaluate
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    cfg_path=sys.argv[1];cfg=json.loads((ROOT/cfg_path).read_text())
    exp=cfg['experiment_id'];output=ROOT/f'results/{exp}.json'
    if output.exists():raise FileExistsError('Immutable results')
    assert cfg['holdout_start']=='2025-01-01' and cfg['evaluation_end']=='2024-12-31'
    assert cfg['width_models']==['W1','W2']
    feature_path=ROOT/cfg.get('feature_input','data/processed/indicator_examples_v4.json')
    rows=json.loads(feature_path.read_text());groups=json.loads((ROOT/cfg.get('feature_groups','configs/indicator_feature_groups_v4.json')).read_text())
    for e in rows:
        assert e['session']<'2025-01-01'
        for k in ['cutoff','end','feature_source_latest']:
            if e.get(k) is not None:e[k]=pd.Timestamp(e[k])
        assert e['feature_source_latest'] is None or e['feature_source_latest']<=e['cutoff']
        assert e['cutoff']<pd.Timestamp('2025-01-01T00:00Z')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    records=[];journals=[];leader=[]
    for mode in ['globex_open','midnight']:
        examples=[e for e in rows if e['mode']==mode]
        for name,chosen_groups in cfg['feature_sets'].items():
            columns=[k for g in chosen_groups for k in groups[g]]
            booster=MonthlyBooster(columns) if cfg['method']=='boost' else None
            outputs={wm:[] for wm in cfg['width_models']}
            for i,e in enumerate(examples):
                if e['session']<cfg['evaluation_start']:continue
                history=[p for p in examples[:i] if p['training_valid'] and p['end']<=e['cutoff']][-cfg['train_window']:]
                sample=None;meta={};reason=e.get('input_reason')
                if e['valid'] and len(history)>=cfg['min_train']:
                    if booster:sample,meta=booster.samples(history,e,cfg['min_train'])
                    else:sample,meta=neighbor_samples(history,e,columns,cfg['min_train'])
                    assert meta['training_latest_end']<=e['cutoff']
                elif e['valid']:reason='insufficient_training_history'
                for wm in outputs:
                    row={k:v for k,v in e.items() if k!='features'}
                    row.update(hod_zone=None,lod_zone=None,reason=reason,feature_set=name,method=cfg['method'],**meta)
                    if sample is not None:
                        cap=width(wm,e['anchor'])
                        projected=e['anchor']+sample*e['atr']
                        h,l=joint_maximum_mass(projected,cap,e['observed'])
                        if cfg.get('feasible_support',False):h,l=align_to_observed(h,l,e['observed'])
                        row.update(hod_zone=h,lod_zone=l,width_cap=cap,reason=None)
                    if e['observed'] is not None and e['hod'] is not None:
                        row['hod_already_formed']=e['hod']==e['observed'][0]
                        row['lod_already_formed']=e['lod']==e['observed'][1]
                    outputs[wm].append(row)
            for wm,journal in outputs.items():
                metrics=evaluate(journal)
                future=[{**p,'hod':p['future_hod'],'lod':p['future_lod']} for p in journal] if mode=='midnight' else []
                path=ROOT/f'data/processed/{exp}_{mode}_{name}_{wm}_journal.json'
                save_once(path,json_safe(journal));journals.append(dict(file=str(path.relative_to(ROOT)),sha256=digest(path),rows=len(journal)))
                by_year={}
                for year in range(2019,2025):
                    subset=[p for p in journal if p['session'].startswith(str(year))]
                    by_year[str(year)]=evaluate(subset)
                record=dict(mode=mode,model=name,method=cfg['method'],feature_groups=chosen_groups,columns=columns,
                    width_model=wm,metrics=metrics,future_only_metrics=evaluate(future) if future else None,by_year=by_year)
                records.append(record)
                leader.append(dict(experiment_id=exp,mode=mode,model=name,method=cfg['method'],width_model=wm,
                    **{k:metrics[k] for k in ['sessions','valid_predictions','missing_predictions','unscorable_targets','joint_accuracy','hod_accuracy','lod_accuracy','mean_width']}))
                print(exp,mode,name,wm,metrics['valid_predictions'],'/',metrics['sessions'],'joint',round(metrics['joint_accuracy'],6),flush=True)
    save_once(ROOT/f'data/manifests/{exp}.json',dict(feature_input=str(feature_path.relative_to(ROOT)),
        feature_input_sha256=digest(feature_path),feature_manifest=cfg.get('feature_manifest','data/manifests/indicator_features_v4.json'),
        config_sha256=digest(ROOT/cfg_path),journals=journals,holdout_price_rows_read=0))
    save_once(output,dict(experiment_id=exp,code_commit=commit,config=cfg,results=records,
        limitations=['retrospective research versions, no numerical TradingView parity certification',
        'manual LIT contribution unavailable; lit_auto is a separate challenger',
        '23 target labels quarantined, failures retained in global denominator',
        'multiple exploratory comparisons unadjusted; no production or 80-percent claim']))
    pd.DataFrame(leader).sort_values('joint_accuracy',ascending=False).to_csv(ROOT/f'results/{exp}_LEADERBOARD.csv',index=False)
    with (ROOT/'results/EXPERIMENT_REGISTRY.csv').open('a') as f:
        f.write(f'{exp},completed_indicator_ablation_research,{cfg_path},{commit},data/manifests/{exp}.json,results/{exp}.json,manual_LIT_unavailable_no_final_no_width_change\n')

if __name__=='__main__':main()
