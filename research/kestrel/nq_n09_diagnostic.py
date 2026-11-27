"""Bounded initial/validation comparison; no2024 error associations or N09 fits."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from . import nq_n01 as core
from .nq_n09_prefix import build_cases

OUT=core.ROOT/'research/kestrel/nq_n09_20261126';PRIVATE=core.ROOT/'data/databento/nq_n09_20261126'
FAMILIES=['ages','semivariance']

def main():
    cc,trace=build_cases();rows=[];source=core.ROOT/'data/databento/nq_n08_20261126';control={};hashes={}
    for name in ['development.json','evaluation_private.json']:
        p=source/name;hashes[name]=core.digest(p)
        for r in json.loads(p.read_text()):
            if r['clock']=='00:00' and r['method']=='blank13':control[r['day']]=r
    for c in cc:
        if c['day']>='2024-01-01':continue
        r=control[c['day']]
        if c['y'] is None or r['raw_prediction'] is None:continue
        error=c['y']-np.array(r['raw_prediction'])
        rows.append(dict(day=c['day'],cohort=c['cohort'],error=error.tolist(),**{f:None if c['prefix_info'][f] is None else c['prefix_info'][f].tolist() for f in FAMILIES}))
    correlations={};scores={};quartiles={}
    for family in FAMILIES:
        block={}
        for cohort in ['initial','validation']:
            rr=[r for r in rows if r['cohort']==cohort and r[family] is not None];x=np.array([r[family] for r in rr]);e=np.array([r['error'] for r in rr]);matrix=[]
            for j in range(2):matrix.append([float(spearmanr(x[:,j],e[:,k]).statistic) for k in range(2)])
            assert np.isfinite(matrix).all();block[cohort]=dict(n=len(rr),spearman=matrix)
        stable=[]
        for j in range(2):
            for k in range(2):
                a=block['initial']['spearman'][j][k];b=block['validation']['spearman'][j][k];score=min(abs(a),abs(b)) if a*b>0 else 0.
                stable.append(dict(feature_coordinate=j,error_coordinate=k,rho_initial=a,rho_validation=b,stable_score=score))
        best=max(stable,key=lambda r:(r['stable_score'],-r['feature_coordinate'],-r['error_coordinate']))
        scores[family]=dict(score=best['stable_score'],best_pair=best,all_pairs=stable);correlations[family]=block
        initial=[r for r in rows if r['cohort']=='initial' and r[family] is not None]
        for j in range(2):
            edges=np.quantile([r[family][j] for r in initial],[.25,.5,.75]);entries={}
            for cohort in ['initial','validation']:
                rr=[r for r in rows if r['cohort']==cohort and r[family] is not None];bins=[]
                for ib in range(4):
                    chosen=[r for r in rr if int(np.searchsorted(edges,r[family][j],side='right'))==ib]
                    ee=np.array([r['error'] for r in chosen])
                    bins.append(dict(n=len(chosen),mean_signed_C=None if not chosen else float(ee[:,0].mean()),mean_signed_logR=None if not chosen else float(ee[:,1].mean()),
                        mean_abs_C=None if not chosen else float(np.abs(ee[:,0]).mean()),mean_abs_logR=None if not chosen else float(np.abs(ee[:,1]).mean())))
                entries[cohort]=bins
            quartiles[family+'/'+str(j)]=dict(initial_cutpoints=edges.tolist(),cohorts=entries)
    best=max(FAMILIES,key=lambda f:(scores[f]['score'],-FAMILIES.index(f)));chosen=best if scores[best]['score']>=.10 else None
    availability={}
    for cohort in ['initial','validation','evaluation']:
        zz=[(c,t) for c,t in zip(cc,trace) if c['cohort']==cohort]
        availability[cohort]=dict(sessions=len(zz),ages_available=sum(t['ages'] is not None for c,t in zz),semivariance_available=sum(t['semivariance'] is not None for c,t in zz),
            final_unknown_with_ages_available=sum(not c['target_known'] and t['ages'] is not None for c,t in zz),
            base_context_available=sum(c['features'] is not None for c,t in zz))
    core.save(PRIVATE/'prefix_trace.json',trace);core.save(PRIVATE/'diagnostic_errors_initial_validation.json',rows)
    core.save(OUT/'diagnostic.json',dict(status='adaptive_reused_development_no_N09_model_scores',chosen_family=chosen,rule='max minabs stable-sign Spearman across2features x2signed errors; threshold.10; age tie priority',
        correlations=correlations,scores=scores,quartiles=quartiles,availability=availability,
        no2024_error_associations_used=True,all2017_2024_already_development=True,features_reconstructed2024_for_availability_only=True,
        source_sha256=core.digest(Path(__file__)),prefix_module_sha256=core.digest(Path(__file__).with_name('nq_n09_prefix.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N09_DIAGNOSTIC_PROTOCOL.md'),blank_source_sha256=hashes,designated_holdout_rows_read=0))
    print(json.dumps(dict(chosen_family=chosen,scores=scores,counts={f:{k:v['n'] for k,v in x.items()} for f,x in correlations.items()},availability=availability),indent=2))

if __name__=='__main__':main()
