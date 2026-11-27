"""Retrospective motivation only: context versus true prequential N04 errors."""
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from .nq_geometry_cases import cases
from . import nq_n04

OUT=core.ROOT/'research/kestrel/nq_n05_20261126';PRIVATE=core.ROOT/'data/databento/nq_n05_20261126'
VARIABLES={'D_over_price':4,'known_window_range_over_D':1,'RV_last_hour_over_D':7,'RV_known_window_over_D':8,'directional_efficiency':9}

def source_rows():
    nq_n04.verify_sources();hashes=json.loads((core.ROOT/'research/kestrel/nq_c01_20261126/evaluation.json').read_text())['source_archive_sha256'];rr=[]
    for name in ['development.json','evaluation_private.json']:
        p=nq_n04.PRIVATE/name;assert core.digest(p)==hashes['nq_n04/'+name];rr+=json.loads(p.read_text())
    return {(r['day'],r['clock']):r for r in rr if r['method']=='hgb_point'}

def main():
    original=source_rows();errors=[]
    for c in cases():
        r=original[(c['day'],c['clock'])]
        if c['y'] is None or r['raw_prediction'] is None:continue
        assert r['max_fit_label_end']<c['pub']<c['end']
        err=c['y']-np.array(r['raw_prediction'])
        errors.append(dict(day=c['day'],cohort=c['cohort'],clock=c['clock'],features=c['features'].tolist(),error=err.tolist(),
            D=c['scale'],publication=c['pub'],label_end=c['end'],stage1_fit_end=r['max_fit_label_end']))
    results={}
    for clock in ['18:00','00:00']:
        for cohort in ['initial','validation','evaluation']:
            rr=[r for r in errors if r['clock']==clock and r['cohort']==cohort];err=np.abs([r['error'] for r in rr])
            for variable,j in VARIABLES.items():
                values=np.array([r['features'][j] for r in rr]);values=np.exp(values) if variable=='D_over_price' else values
                edges=np.quantile(values,[0,.25,.5,.75,1]);bins=[]
                for i in range(4):
                    mask=(values>=edges[i])&((values<edges[i+1]) if i<3 else values<=edges[i+1])
                    bins.append(dict(n=int(mask.sum()),low=float(edges[i]),high=float(edges[i+1]),
                        C_norm_MAE=float(err[mask,0].mean()),logR_MAE=float(err[mask,1].mean()),
                        C_points_MAE=float(np.mean(err[mask,0]*np.array([r['D'] for r in rr])[mask]))))
                results[clock+'/'+cohort+'/'+variable]=dict(n=len(rr),bins=bins,
                    top_over_bottom_C_norm=bins[-1]['C_norm_MAE']/bins[0]['C_norm_MAE'],top_over_bottom_logR=bins[-1]['logR_MAE']/bins[0]['logR_MAE'],
                    corr_C_norm_abs=float(np.corrcoef(values,err[:,0])[0,1]),corr_logR_abs=float(np.corrcoef(values,err[:,1])[0,1]))
    core.save(PRIVATE/'prequential_stage1_errors.json',errors)
    core.save(OUT/'diagnostic.json',dict(status='adaptive_reused_development_retrospective_bins_not_predictive_subgroups',
        source_sha256=core.digest(Path(__file__)),first_stage_source_sha256=core.digest(Path(nq_n04.__file__)),
        full_raw_target='C normalized by priorD and log(fullGlobexR/D), before projection or rounding',
        results=results,designated_holdout_rows_read=0))
    print(json.dumps({k:dict(n=v['n'],C_ratio=v['top_over_bottom_C_norm'],logR_ratio=v['top_over_bottom_logR']) for k,v in results.items() if '/validation/' in k},indent=2))

if __name__=='__main__':main()
