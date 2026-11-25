"""Reconstruct compact/mixture037 scenarios and independently check zone CDF mass."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from src.models.extension_distributions import MonthlyDistribution
from src.models.conditional_mixture_v29 import ConditionalHurdleMixture,CONTEXT
from experiments.run_extensions_v7 import publication_query
from scripts.verify_refined_density_v26 import independent_mass

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-037'


def read(p):return json.loads((ROOT/p).read_text())


def main():
    cfg=read('configs/midnight_conditional_mixture_v29.json');run=read(f'results/{EXP}.json')
    manifest=read(f'data/manifests/{EXP}.json');assert cfg==run['config']
    with (ROOT/cfg['feature_input']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==manifest['feature_input_sha256']
    examples=[p for p in read(cfg['feature_input']) if p['mode']=='midnight']
    for p in examples:
        assert p['session']<'2025-01-01'
        for k in ['cutoff','end','feature_source_latest']:
            if p.get(k) is not None:p[k]=pd.Timestamp(p[k])
    models={'compact':MonthlyDistribution(CONTEXT,'leaf_forest',manage_threads=False),'mixture':ConditionalHurdleMixture()}
    journals={}
    for j in manifest['journals']:
        with (ROOT/j['file']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==j['sha256']
        rows=read(j['file']);kind=rows[0]['model_family'].removeprefix('conditional_')
        if kind=='baseline':continue
        journals[(kind,Path(j['file']).stem.rsplit('_',2)[-2])]={p['session']:p for p in rows}
    count=0;error=prob_error=0.
    for i,p in enumerate(examples):
        if p['session']<cfg['evaluation_start']:continue
        history=[r for r in examples[:i] if r['training_valid'] and r['end']<=p['cutoff']][-504:]
        if not p['valid'] or len(history)<60:
            assert all(rows[p['session']]['hod_zone'] is None for rows in journals.values());continue
        for kind,model in models.items():
            y,w,prob,meta=model.samples(history,publication_query(p),60)
            assert np.isfinite(y).all() and (y>=0).all() and np.isclose(w.sum(),1)
            for wm in ['W1','W2']:
                row=journals[(kind,wm)][p['session']]
                e=abs(independent_mass(row,y,w)-row['predictive_rectangle_mass']);error=max(error,e);assert e<1e-10
                pe=float(np.max(np.abs(prob-row['state_probabilities'])));prob_error=max(prob_error,pe);assert pe<1e-10
                if kind=='mixture' and not meta['fallback']:
                    assert len(y)==row['mixture_scenario_nodes']
                    for key in ['mixture_fitted_states','mixture_empirical_states','mixture_unconverged_states','mixture_log_clip_count']:
                        assert row[key]==meta[key]
                count+=1
    assert count==6180
    out=dict(experiment_id=EXP,new_density_and_compact_zone_masses_recomputed=count,
        state_mass_vectors_recomputed=count,max_absolute_zone_mass_error=error,
        max_absolute_state_mass_error=prob_error,holdout_price_rows_read=0,
        method='Production samplers reconstructed without selector, independent CDF mass formula; baseline audited by exact022parity')
    (ROOT/'results/CONDITIONAL_MIXTURE_V29_MASS_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
