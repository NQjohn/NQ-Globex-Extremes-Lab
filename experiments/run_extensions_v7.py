"""Frozen same-session evaluation of signed forecasts versus future extensions."""
from pathlib import Path
import sys,json,hashlib,subprocess,importlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from src.models.extension_distributions import extension_neighbors,MonthlyDistribution,project_pairs,target_pairs,states
from src.models.indicator_research import neighbor_samples
from src.prediction.weighted_rectangle import weighted_rectangle
from src.prediction.zones import width
from src.prediction.store import save_once
from src.evaluation.metrics import evaluate
from src.cli import json_safe
from src.models.market_math import MathDistribution,ScaledLeafDistribution

ROOT=Path(__file__).resolve().parents[1]

def make_model(method,columns,cfg):
    spec=cfg.get('model_factories',{}).get(method)
    if spec is not None:
        if not spec['module'].startswith('src.models.'):raise ValueError('Only local research model modules')
        klass=getattr(importlib.import_module(spec['module']),spec['class'])
        kwargs=dict(spec.get('kwargs',{}))
        if spec.get('pass_columns',True):kwargs['columns']=columns
        return klass(**kwargs)
    if method.startswith('scaled_leaf_'):return ScaledLeafDistribution(columns,method.removeprefix('scaled_leaf_'),manage_threads=False)
    if method in ['scale_neighbors','brownian_grid','brownian_t4']:return MathDistribution(method)
    return MonthlyDistribution(columns,method,manage_threads=False) if method not in ['anchor_neighbors','extension_neighbors'] else None

def publication_query(row):
    # Current target certification itself is known only AFTER close. Strip it,
    # too, so a new model cannot accidentally use this outcome-derived flag.
    hidden={'hod','lod','future_hod','future_lod','true_extension_state','training_valid'}
    return {k:v for k,v in row.items() if k not in hidden}
def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def state_report(rows):
    known=[r for r in rows if r.get('true_extension_state') is not None and r.get('state_probabilities') is not None]
    if not known:return None
    probs=np.asarray([r['state_probabilities'] for r in known]);truth=np.asarray([r['true_extension_state'] for r in known])
    one=np.eye(4)[truth];clim=np.asarray([r['state_climatology'] for r in known])
    return dict(sessions=len(known),brier_multiclass=float(np.mean(np.sum((probs-one)**2,axis=1))),
        climatology_brier=float(np.mean(np.sum((clim-one)**2,axis=1))),
        log_loss=float(-np.log(np.maximum(probs[np.arange(len(truth)),truth],1e-12)).mean()),
        state_accuracy=float((probs.argmax(axis=1)==truth).mean()),
        observed_counts=np.bincount(truth,minlength=4).tolist(),mean_predicted_probabilities=probs.mean(axis=0).tolist())

def main():
    cfg_path=sys.argv[1];cfg=json.loads((ROOT/cfg_path).read_text());exp=cfg['experiment_id']
    output=ROOT/f'results/{exp}.json'
    if output.exists():raise FileExistsError('Immutable experiment')
    assert cfg['holdout_start']=='2025-01-01' and cfg['width_models']==['W1','W2']
    feature_path=ROOT/cfg.get('feature_input','data/processed/extension_examples_v7.json')
    data=json.loads(feature_path.read_text());groups=json.loads((ROOT/cfg.get('feature_groups_file','configs/extension_feature_groups_v7.json')).read_text())
    for p in data:
        assert p['session']<'2025-01-01'
        for key in ['cutoff','end','feature_source_latest']:
            if p.get(key) is not None:p[key]=pd.Timestamp(p[key])
        assert p['feature_source_latest'] is None or p['feature_source_latest']<=p['cutoff']
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    results=[];journals=[];leader=[];model_sources=[]
    for mode,methods in cfg['methods_by_mode'].items():
        examples=[p for p in data if p['mode']==mode]
        for method in methods:
            for feature_name,selected_groups in cfg.get('feature_sets_by_mode',{}).get(mode,cfg['feature_sets']).items():
                if feature_name not in cfg.get('features_for_method',{}).get(method,[feature_name]):continue
                columns=[k for g in selected_groups for k in groups[g]]
                model=make_model(method,columns,cfg)
                direct=model is not None and hasattr(model,'forecast')
                name=method+'__'+feature_name
                if model is not None and hasattr(model,'source_manifest'):
                    model_sources.append(dict(model=name,sources=model.source_manifest,
                        library_sha256=getattr(model,'library_sha256',None)))
                existing={wm:ROOT/f'data/processed/{exp}_{mode}_{name}_{wm}_journal.json' for wm in cfg['width_models']}
                resumed=all(p.exists() for p in existing.values())
                outputs={wm:json.loads(existing[wm].read_text()) if resumed else [] for wm in cfg['width_models']}
                for i,p in enumerate([] if resumed else examples):
                    if p['session']<cfg['evaluation_start']:continue
                    history=[r for r in examples[:i] if r['training_valid'] and r['end']<=p['cutoff']][-cfg['train_window']:]
                    points=None;metadata={};reason=p.get('input_reason');prob=None;clim=None
                    query=publication_query(p)
                    ready=p['valid'] and len(history)>=cfg['min_train']
                    if ready:
                        if direct:
                            metadata=dict(training_samples=len(history),training_latest_end=max(r['end'] for r in history),
                                model_fit_cutoff=None,calibration_samples=0,fallback=False)
                        elif method=='anchor_neighbors':
                            y,metadata=neighbor_samples(history,query,columns,cfg['min_train']);weights=np.ones(len(y))/len(y)
                            points=project_pairs(y,query,extension=False)
                            if mode=='midnight':
                                h,l=p['observed'];extensions=np.column_stack([np.maximum(points[:,0]-h,0),np.maximum(l-points[:,1],0)])
                                prob=np.bincount(states(extensions),weights=weights,minlength=4)
                        else:
                            y,weights,prob,metadata=model.samples(history,query,cfg['min_train']) if model else extension_neighbors(history,query,columns,cfg['min_train'])
                            points=project_pairs(y,query)
                        assert metadata['training_latest_end']<=p['cutoff']
                        if mode=='midnight':clim=(np.bincount(states(target_pairs(history)),minlength=4)+1)/(len(history)+4)
                    elif p['valid']:reason='insufficient_training_history'
                    for wm in outputs:
                        row={k:v for k,v in p.items() if k!='features'}
                        name=method+'__'+feature_name
                        row.update(feature_set=name,model_family=method,feature_groups=selected_groups,hod_zone=None,lod_zone=None,
                            reason=reason,state_probabilities=prob.tolist() if prob is not None else None,
                            state_climatology=clim.tolist() if clim is not None else None,true_extension_state=None,**metadata)
                        if direct and ready:
                            prediction=model.forecast(history,query,wm)
                            meta=prediction.get('metadata',{})
                            for key in ['training_latest_end','model_fit_cutoff','selector_latest_end','source_forecast_cutoff','gate_fit_cutoff','copula_calibration_latest_end']:
                                if meta.get(key) is not None:assert pd.Timestamp(meta[key])<=p['cutoff']
                            selected_prob=prediction.get('state_probabilities')
                            row.update(meta)
                            row.update(hod_zone=prediction.get('hod_zone'),lod_zone=prediction.get('lod_zone'),
                                width_cap=prediction.get('width_cap'),predictive_rectangle_mass=prediction.get('predictive_rectangle_mass',meta.get('predictive_rectangle_mass')),
                                state_probabilities=np.asarray(selected_prob).tolist() if selected_prob is not None else None,
                                reason=prediction.get('reason','no_direct_forecast') if prediction.get('hod_zone') is None else None)
                        elif points is not None:
                            cap=width(wm,p['anchor']);(hz,lz),mass=weighted_rectangle(points,weights,cap,p['observed'])
                            row.update(hod_zone=hz,lod_zone=lz,width_cap=cap,predictive_rectangle_mass=mass,reason=None)
                        # Attach realized state only after ALL prediction calls.
                        row['true_extension_state']=int(states(target_pairs([p]))[0]) if mode=='midnight' and p['hod'] is not None and p['observed'] is not None else None
                        outputs[wm].append(row)
                for wm,rows in outputs.items():
                    metrics=evaluate(rows);name=method+'__'+feature_name
                    path=ROOT/f'data/processed/{exp}_{mode}_{name}_{wm}_journal.json'
                    if path.exists():
                        assert json.loads(path.read_text())==json_safe(rows),'Existing journal is immutable and must reproduce'
                    else:save_once(path,json_safe(rows))
                    journals.append(dict(file=str(path.relative_to(ROOT)),sha256=digest(path),rows=len(rows),resumed_unchanged=resumed))
                    by_year={str(y):evaluate([p for p in rows if p['session'].startswith(str(y))]) for y in range(2019,2025)}
                    by_state={str(s):evaluate([p for p in rows if p.get('true_extension_state')==s]) for s in range(4)} if mode=='midnight' else None
                    future=[{**p,'hod':p['future_hod'],'lod':p['future_lod']} for p in rows] if mode=='midnight' else []
                    results.append(dict(mode=mode,model=name,method=method,features=feature_name,width_model=wm,metrics=metrics,
                        by_year=by_year,by_realized_extension_state=by_state,formation_probability_metrics=state_report(rows),
                        future_only_metrics=evaluate(future) if future else None))
                    leader.append(dict(experiment_id=exp,mode=mode,model=name,width_model=wm,**{k:metrics[k] for k in
                        ['sessions','valid_predictions','missing_predictions','unscorable_targets','joint_accuracy','hod_accuracy','lod_accuracy','mean_width']}))
                    print(exp,mode,name,wm,metrics['valid_predictions'],'/',metrics['sessions'],'joint',round(metrics['joint_accuracy'],6),flush=True)
    save_once(ROOT/f'data/manifests/{exp}.json',dict(feature_input=str(feature_path.relative_to(ROOT)),feature_input_sha256=digest(feature_path),
        feature_manifest=cfg.get('feature_manifest','data/manifests/extension_features_v7.json'),config_sha256=digest(ROOT/cfg_path),journals=journals,
        model_source_manifests=model_sources,holdout_price_rows_read=0))
    save_once(output,dict(experiment_id=exp,code_commit=commit,original_model_code_commit='7772e13',
        threading_resume_incident='results/EXTENSION_V7_THREADING_RESUME.json' if exp.endswith('012') else None,
        resume_incident=cfg.get('resume_incident','results/EXTENSION_V7_SERIALIZATION_INCIDENT.json'),config=cfg,results=results,
        state_definition={'0':'both already formed','1':'H extends, L formed','2':'H formed, L extends','3':'both extend'},
        limitations=cfg.get('limitations',['unknown targets and missing forecasts penalized globally','same partly certified calendar and stale-volatility proxy as previous studies',
        'public IV vintages and exact release times uncertified','image Lambda_sigma(MD) supplied no computable formula or verified success evidence',
        'validation already consulted; multiple exploratory comparisons not corrected; final NQ holdout closed'])))
    pd.DataFrame(leader).to_csv(ROOT/f'results/{exp}_LEADERBOARD.csv',index=False)
    with (ROOT/'results/EXPERIMENT_REGISTRY.csv').open('a') as f:
        f.write(f'{exp},completed_extension_hurdle_research,{cfg_path},{commit},data/manifests/{exp}.json,results/{exp}.json,future_extensions_separated_no_final_no_width_change\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
