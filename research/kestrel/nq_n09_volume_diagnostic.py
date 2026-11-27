"""Single alternative, no model fit and no2024 residual association."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from . import nq_n01 as core
from .nq_n09_volume import build_cases
from .nq_n09_diagnostic import OUT,PRIVATE

def main():
    rejected=json.loads((OUT/'diagnostic.json').read_text());assert rejected['chosen_family'] is None
    cc,trace=build_cases();controls={}
    for name in ['development.json','evaluation_private.json']:
        p=core.ROOT/f'data/databento/nq_n08_20261126/{name}';assert core.digest(p)==rejected['blank_source_sha256'][name]
        for r in json.loads(p.read_text()):
            if r['clock']=='00:00' and r['method']=='blank13':controls[r['day']]=r
    rows=[]
    for c in cc:
        if c['day']>='2024-01-01':continue
        r=controls[c['day']];value=c['volume_info']['log_relative_volume20']
        if c['y'] is None or r['raw_prediction'] is None or value is None:continue
        assert r['max_fit_label_end']<c['pub'];e=c['y']-np.array(r['raw_prediction'])
        rows.append(dict(day=c['day'],cohort=c['cohort'],feature=value,error=e.tolist()))
    blocks={}
    for cohort in ['initial','validation']:
        rr=[r for r in rows if r['cohort']==cohort];x=np.array([r['feature'] for r in rr]);e=np.array([r['error'] for r in rr]);rho=[float(spearmanr(x,e[:,k]).statistic) for k in range(2)]
        assert np.isfinite(rho).all();blocks[cohort]=dict(n=len(rr),spearman_C_logR=rho)
    pairs=[]
    for k in range(2):
        a=blocks['initial']['spearman_C_logR'][k];b=blocks['validation']['spearman_C_logR'][k]
        pairs.append(dict(error_coordinate=k,rho_initial=a,rho_validation=b,stable_score=min(abs(a),abs(b)) if a*b>0 else 0.))
    best=max(pairs,key=lambda r:r['stable_score']);score=best['stable_score'];chosen='relative_prefix_volume20' if score>=.10 else None
    edges=np.quantile([r['feature'] for r in rows if r['cohort']=='initial'],[.25,.5,.75]);bins={}
    for cohort in ['initial','validation']:
        rr=[r for r in rows if r['cohort']==cohort];entries=[]
        for ib in range(4):
            bb=[r for r in rr if int(np.searchsorted(edges,r['feature'],side='right'))==ib];e=np.array([r['error'] for r in bb])
            entries.append(dict(n=len(bb),mean_signed_C=None if not bb else float(e[:,0].mean()),mean_signed_logR=None if not bb else float(e[:,1].mean())))
        bins[cohort]=entries
    core.save(PRIVATE/'volume_trace.json',trace);core.save(PRIVATE/'volume_diagnostic_errors_initial_validation.json',rows)
    availability={cohort:dict(sessions=sum(c['cohort']==cohort for c in cc),feature_available=sum(c['cohort']==cohort and c['volume_info']['log_relative_volume20'] is not None for c in cc),
        base_available_but_volume_missing=sum(c['cohort']==cohort and c['features'] is not None and c['volume_info']['log_relative_volume20'] is None for c in cc)) for cohort in ['initial','validation','evaluation']}
    core.save(OUT/'volume_diagnostic.json',dict(status='single_alternative_after_preregistered_price_prefix_rejections',chosen_family=chosen,stable_score=score,best_pair=best,all_pairs=pairs,cohorts=blocks,
        initial_quartile_cutpoints=edges.tolist(),quartiles=bins,availability=availability,no2024_error_associations_used=True,all2017_2024_reused_development=True,
        source_sha256=core.digest(Path(__file__)),feature_module_sha256=core.digest(Path(__file__).with_name('nq_n09_volume.py')),protocol_sha256=core.digest(core.ROOT/'docs/NQ_N09_VOLUME_DIAGNOSTIC_PROTOCOL.md'),
        previous_diagnostic_sha256=core.digest(OUT/'diagnostic.json'),designated_holdout_rows_read=0))
    print(json.dumps(dict(chosen_family=chosen,stable_score=score,cohorts=blocks,availability=availability),indent=2))

if __name__=='__main__':main()
