"""New publication policies using frozen causal forecasts, never rewriting them."""
from pathlib import Path
import sys,json,hashlib,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from src.prediction.feasible_support import align_to_observed,observed_only
from src.prediction.zones import width
from src.prediction.store import save_once
from src.evaluation.metrics import evaluate,block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261124-009'
def read(p):return json.loads((ROOT/p).read_text())
def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hits(rows):
    return np.asarray([r['hod'] is not None and r['lod'] is not None and r['hod_zone'] is not None
        and r['hod_zone'][0]<=r['hod']<=r['hod_zone'][1] and r['lod_zone'][0]<=r['lod']<=r['lod_zone'][1] for r in rows],dtype=float)

def main():
    output=ROOT/f'results/{EXP}.json'
    if output.exists():raise FileExistsError('Immutable results')
    config=read('configs/feasible_support_v5.json')
    assert config['holdout_start']=='2025-01-01' and config['width_models']==['W1','W2']
    code=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    sources=[]
    for exp in ['EXP-20261124-006','EXP-20261124-007','EXP-20261124-008']:
        run=read(f'results/{exp}.json')
        for r in run['results']:
            if r['mode']!='midnight' or (exp.endswith('006') and r['model']!='joint_clipped_mass'):continue
            path=ROOT/f'data/processed/{exp}_midnight_{r["model"]}_{r["width_model"]}_journal.json'
            sources.append((exp,r,read(str(path.relative_to(ROOT))),path))
    records=[];manifests=[];paired=[];leaders=[]
    def save(name,wm,rows,source_rows=None,source_exp=None,source_model=None,source_path=None):
        assert len(rows)==1551 and all(r['session']<'2025-01-01' for r in rows)
        metrics=evaluate(rows)
        future=[{**p,'hod':p['future_hod'],'lod':p['future_lod']} for p in rows]
        by_year={str(y):evaluate([p for p in rows if p['session'].startswith(str(y))]) for y in range(2019,2025)}
        path=ROOT/f'data/processed/{EXP}_midnight_{name}_{wm}_journal.json'
        save_once(path,rows)
        manifests.append(dict(file=str(path.relative_to(ROOT)),sha256=digest(path),rows=len(rows),
            source_journal=str(source_path.relative_to(ROOT)) if source_path else None,source_sha256=digest(source_path) if source_path else None))
        records.append(dict(mode='midnight',model=name,method='feasible_support',width_model=wm,metrics=metrics,
            future_only_metrics=evaluate(future),by_year=by_year,source_experiment=source_exp,source_model=source_model))
        leaders.append(dict(experiment_id=EXP,mode='midnight',model=name,width_model=wm,**metrics))
        if source_rows is not None:
            delta=hits(rows)-hits(source_rows)
            assert (delta>=0).all(),'Known-support alignment must not lose a feasible target hit'
            paired.append(dict(model=name,width_model=wm,source_experiment=source_exp,source_model=source_model,
                joint_delta=float(delta.mean()),ci95=block_ci(delta),successes_lost=0))
        print(EXP,name,wm,metrics['valid_predictions'],'/',metrics['sessions'],'joint',round(metrics['joint_accuracy'],6),flush=True)
    for exp,record,source,path in sources:
        name=exp[-3:]+'_'+record['model'];wm=record['width_model'];rows=[]
        for old in source:
            assert pd.Timestamp(old['cutoff'])<pd.Timestamp('2025-01-01T00:00Z')
            new={**old,'feature_set':name,'method':'feasible_support','source_experiment':exp,'source_model':record['model'],
                'source_hod_zone':old['hod_zone'],'source_lod_zone':old['lod_zone']}
            if old['hod_zone'] is not None:
                # Label-blind transformation: function receives only zones and known prefix.
                h,l=align_to_observed(old['hod_zone'],old['lod_zone'],old['observed'])
                new.update(hod_zone=h,lod_zone=l)
            rows.append(new)
        save(name,wm,rows,source,exp,record['model'],path)
    for wm in ['W1','W2']:
        source=next(s[2] for s in sources if s[0].endswith('007') and s[1]['model']=='base' and s[1]['width_model']==wm)
        rows=[]
        for old in source:
            new={**old,'feature_set':'observed_only','method':'observed_only','training_samples':0,'calibration_samples':0,
                'training_latest_end':None,'model_fit_cutoff':None,'hod_zone':None,'lod_zone':None}
            if old['valid'] and old['observed'] is not None:
                cap=width(wm,old['anchor']);h,l=observed_only(old['observed'],cap)
                new.update(hod_zone=h,lod_zone=l,width_cap=cap,reason=None)
            rows.append(new)
        save('observed_only',wm,rows)
    assert len(records)==34
    feature=ROOT/'data/processed/indicator_examples_v4.json'
    save_once(ROOT/f'data/manifests/{EXP}.json',dict(feature_input=str(feature.relative_to(ROOT)),feature_input_sha256=digest(feature),
        journals=manifests,holdout_price_rows_read=0,config_sha256=digest(ROOT/'configs/feasible_support_v5.json')))
    save_once(output,dict(experiment_id=EXP,code_commit=code,config=config,results=records,
        limitations=['publication policy replay, old journals preserved','manual LIT contribution still unavailable',
            'exploratory selection and multiple comparisons; not an independent final test']))
    save_once(ROOT/f'results/{EXP}_PAIRED.json',paired)
    pd.DataFrame(leaders).to_csv(ROOT/f'results/{EXP}_LEADERBOARD.csv',index=False)
    with (ROOT/'results/EXPERIMENT_REGISTRY.csv').open('a') as f:
        f.write(f'{EXP},completed_known_support_research,configs/feasible_support_v5.json,{code},data/manifests/{EXP}.json,results/{EXP}.json,no_width_change_old_journals_preserved\n')

if __name__=='__main__':main()
