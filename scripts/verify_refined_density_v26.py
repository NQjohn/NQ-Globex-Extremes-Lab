"""Recompute034 zone masses from frozen conditional samples, without optimizer."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy.special import ndtr
from threadpoolctl import threadpool_limits
from src.models.extension_distributions import MonthlyDistribution
from experiments.run_extensions_v7 import publication_query

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-034'


def read(p):return json.loads((ROOT/p).read_text())


def independent_mass(row,y,w):
    atr=row['atr'];neff=1/np.sum(w*w);mean=np.sum(y*w[:,None],axis=0)
    b=np.maximum(np.sqrt(np.sum(w[:,None]*(y-mean)**2,axis=0))*neff**(-1/6),.25/atr)
    h,l=row['observed'];hz=row['hod_zone'];lz=row['lod_zone']
    start=np.array([(hz[0]-h)/atr,(l-lz[1])/atr]);span=(hz[1]-hz[0])/atr
    m=(ndtr((start+span-y)/b)-ndtr((start-y)/b))/np.maximum(ndtr(y/b),1e-15)
    m=np.where(y<=1e-9,start<=1e-9,np.clip(m,0,1))
    return float(np.sum(w*m[:,0]*m[:,1]))


def main():
    cfg=read('configs/midnight_refined_rectangle_v26.json');run=read(f'results/{EXP}.json')
    assert run['config']==cfg
    manifest=read(f'data/manifests/{EXP}.json')
    with (ROOT/cfg['feature_input']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==manifest['feature_input_sha256']
    examples=[p for p in read(cfg['feature_input']) if p['mode']=='midnight']
    for p in examples:
        assert p['session']<'2025-01-01'
        for k in ['cutoff','end','feature_source_latest']:
            if p.get(k) is not None:p[k]=pd.Timestamp(p[k])
    groups=read(cfg['feature_groups_file']);columns=[k for g in cfg['feature_sets']['deviations'] for k in groups[g]]
    model=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
    records={}
    for j in manifest['journals']:
        with (ROOT/j['file']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==j['sha256']
        rows=read(j['file']);kind=rows[0]['model_family'];wm=Path(j['file']).stem.rsplit('_',2)[-2]
        records[(kind,wm)]={p['session']:p for p in rows}
    assert len(records)==4
    n=0;error=0.;deltas=[]
    for i,p in enumerate(examples):
        if p['session']<cfg['evaluation_start']:continue
        history=[r for r in examples[:i] if r['training_valid'] and r['end']<=p['cutoff']][-504:]
        if not p['valid'] or len(history)<60:
            assert all(v[p['session']]['hod_zone'] is None for v in records.values());continue
        y,w,prob,meta=model.samples(history,publication_query(p),60)
        masses={}
        for (kind,wm),rows in records.items():
            r=rows[p['session']];assert r['hod_zone'] is not None
            mass=independent_mass(r,y,w);e=abs(mass-r['predictive_rectangle_mass']);error=max(error,e)
            assert e<1e-10,(p['session'],kind,wm,e)
            assert np.allclose(r['state_probabilities'],prob,atol=1e-12,rtol=0)
            masses[(kind,wm)]=mass;n+=1
        for wm in ['W1','W2']:
            gain=masses[('selector_refined',wm)]-masses[('selector_control',wm)]
            assert gain>=-1e-10;deltas.append(gain)
    assert n==6180 and len(deltas)==3090
    out=dict(experiment_id=EXP,zone_masses_recomputed=n,refined_control_pairs=3090,
        max_absolute_mass_error=error,min_independent_mass_gain=min(deltas),
        mean_independent_mass_gain=float(np.mean(deltas)),holdout_price_rows_read=0,
        objective_recomputation='independent_CDF_formula_without_refinement_optimizer')
    (ROOT/'results/REFINED_RECTANGLE_V26_DENSITY_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
