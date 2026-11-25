"""Rebuild036 from one base forest; independently check weighted zone masses."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from src.models.extension_distributions import MonthlyDistribution,states,target_pairs
from src.models.regime_reweight_v28 import importance_factors
from experiments.run_extensions_v7 import publication_query
from scripts.verify_refined_density_v26 import independent_mass

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-036'


def read(p):return json.loads((ROOT/p).read_text())


def main():
    cfg=read('configs/midnight_regime_reweight_v28.json');run=read(f'results/{EXP}.json')
    manifest=read(f'data/manifests/{EXP}.json');assert run['config']==cfg
    with (ROOT/cfg['feature_input']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==manifest['feature_input_sha256']
    examples=[p for p in read(cfg['feature_input']) if p['mode']=='midnight']
    for p in examples:
        assert p['session']<'2025-01-01'
        for k in ['cutoff','end','feature_source_latest']:
            if p.get(k) is not None:p[k]=pd.Timestamp(p[k])
    groups=read(cfg['feature_groups_file']);columns=[k for g in cfg['feature_sets']['deviations'] for k in groups[g]]
    base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False);cached_cut=None;factors={}
    records={}
    for j in manifest['journals']:
        with (ROOT/j['file']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==j['sha256']
        rows=read(j['file']);kind=rows[0]['model_family'].removeprefix('regime_');wm=Path(j['file']).stem.rsplit('_',2)[-2]
        records[(kind,wm)]={p['session']:p for p in rows}
    assert len(records)==6
    count=fit_count=0;error=prob_error=0.
    for i,p in enumerate(examples):
        if p['session']<cfg['evaluation_start']:continue
        history=[r for r in examples[:i] if r['training_valid'] and r['end']<=p['cutoff']][-504:]
        if not p['valid'] or len(history)<60:
            assert all(v[p['session']]['hod_zone'] is None for v in records.values());continue
        y,w,prob,meta=base.samples(history,publication_query(p),60)
        if not meta['fallback'] and cached_cut!=meta['model_fit_cutoff']:
            assert np.array_equal(y,target_pairs(history))
            factors={k:importance_factors(history,columns,k) for k in ['recency','ratio']}
            cached_cut=meta['model_fit_cutoff'];fit_count+=1
        for (kind,wm),rows in records.items():
            r=rows[p['session']]
            weight=w if kind=='control' or meta['fallback'] else w*factors[kind]
            weight=weight/weight.sum()
            mass=independent_mass(r,y,weight)
            e=abs(mass-r['predictive_rectangle_mass']);error=max(error,e);assert e<1e-10
            expected=np.bincount(states(y),weights=weight,minlength=4)
            pe=float(np.max(np.abs(expected-r['state_probabilities'])));prob_error=max(prob_error,pe);assert pe<1e-10
            assert abs(1/np.sum(weight*weight)-r['effective_support'])<1e-8
            if kind!='control' and not meta['fallback']:
                assert r['regime_factor_min']==float(factors[kind].min()) and r['regime_factor_max']==float(factors[kind].max())
            count+=1
    assert count==9270 and fit_count==72
    out=dict(experiment_id=EXP,zone_masses_recomputed=count,weight_fit_months_rebuilt=fit_count,
        state_mass_vectors_recomputed=count,max_absolute_zone_mass_error=error,
        max_absolute_state_mass_error=prob_error,holdout_price_rows_read=0,
        method='One unchanged base forest, separately reconstructed factor multiplication, independent CDF mass formula')
    (ROOT/'results/REGIME_REWEIGHT_V28_MASS_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
