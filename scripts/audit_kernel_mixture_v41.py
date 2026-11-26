"""Independent mixed-measure density and rectangle calculations for v41.

Model fitting and source forest replay are shared and must be disclosed; these
functions do not call the model's density, bandwidth, grid or scoring helpers.
"""
import numpy as np
from scipy.special import ndtr,logsumexp,log_ndtr
import hashlib,json,sys
from pathlib import Path
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-049'


def read(filename):return json.loads((ROOT/filename).read_text(encoding='utf-8'))


def sha(filename):return hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()


def manual_alpha_objective(alpha,log_likelihoods):
    """Interior value/gradient; double structural zeros carry no alpha signal."""
    values=np.asarray(log_likelihoods,dtype=float);n=len(values)
    assert 0<alpha<1 and n and values.shape==(n,2)
    total=5*(alpha-.5)**2;gradient=10*(alpha-.5);double_zero=0
    for first,second in values:
        if np.isneginf(first) and np.isneginf(second):
            total-=np.log(1e-12);double_zero+=1;continue
        logmix=np.logaddexp(np.log(alpha)+first,np.log1p(-alpha)+second)
        total-=logmix
        # Responsibilities avoid exponentiating absolute (possibly tiny) laws.
        first_share=np.exp(np.log(alpha)+first-logmix)
        second_share=np.exp(np.log1p(-alpha)+second-logmix)
        gradient-=first_share/alpha-second_share/(1-alpha)
    return float(total/n),float(gradient/n),double_zero


def manual_bandwidth(y,w,atr):
    y=np.asarray(y);w=np.asarray(w)
    mean=np.sum(y*w[:,None],axis=0)
    variance=np.sum((y-mean)**2*w[:,None],axis=0)
    return np.maximum(np.sqrt(variance)*(1/np.sum(w*w))**(-1/6),.25/atr)


def manual_log_density(y,w,bandwidth,target):
    y=np.asarray(y);w=np.asarray(w);target=np.asarray(target)
    atom_y=y<=1e-9;atom_target=target<=1e-9
    compatible=np.all(atom_y==atom_target[None,:],axis=1)&(w>0)
    if not compatible.any():return -np.inf
    yy=y[compatible];logterms=np.log(w[compatible])
    for j in range(2):
        if not atom_target[j]:
            b=max(float(bandwidth[j]),1e-8)
            logterms=logterms-.5*((target[j]-yy[:,j])/b)**2-np.log(b)-.5*np.log(2*np.pi)-log_ndtr(yy[:,j]/b)
    return float(logsumexp(logterms))


def manual_candidates(y,w,current,wm):
    from src.prediction.zones import width
    cap=width(wm,current['anchor']);span=np.floor(cap*4)/4;delta=span/current['atr']
    grids=[]
    for j in range(2):
        order=np.argsort(y[:,j],kind='stable');values=y[order,j]
        cumulative=np.cumsum(w[order]);cumulative[-1]=1
        q=np.interp(np.linspace(0,.95,24),cumulative,values)
        grids.append(np.unique(np.r_[0,np.maximum(q-delta*.5,0),np.maximum(q-delta,0)]))
    h,l=current['observed'];atr=current['atr']
    return (np.unique(np.maximum(np.round((h+grids[0]*atr)*4)/4,h)),
            np.unique(np.minimum(np.round((l-grids[1]*atr)*4)/4,l)))


def manual_scores(y,w,bandwidth,current,wm,h0,l1):
    from src.prediction.zones import width
    span=np.floor(width(wm,current['anchor'])*4)/4
    h,l=current['observed'];atr=current['atr'];delta=span/atr
    masses=[]
    for j,starts in enumerate([(h0-h)/atr,(l-l1)/atr]):
        b=max(float(bandwidth[j]),1e-8);centers=y[:,j][None,:]
        starts=starts[:,None]
        continuous=(ndtr((starts+delta-centers)/b)-ndtr((starts-centers)/b))/np.maximum(ndtr(centers/b),1e-15)
        atomic=(starts<=1e-9)&(starts+delta>=0)
        masses.append(np.clip(np.where(centers<=1e-9,atomic,continuous),0,1))
    return (masses[0]*w[None,:])@masses[1].T


def independently_closed(archive,cut):
    result=[]
    for r in sorted(archive,key=lambda r:(r['session'],r['cutoff'])):
        if pd.Timestamp(r['end'])>cut or pd.Timestamp(r['label_available_at'])>cut:continue
        if not r['target_certifiable']:continue
        sources=[r['sources'][k] for k in ('022_deviations','027_native_compact')]
        if not all(s['forecast_available'] for s in sources):continue
        values=[]
        for s in sources:
            values.append(-np.inf if s['log_density_is_zero'] else float(s['log_density_at_truth']))
        result.append((r,values))
    return result[-252:]


def main():
    from experiments.run_extensions_v7 import make_model,publication_query
    from src.models.extension_distributions import target_pairs
    from src.cli import json_safe
    cfg=read('configs/midnight_kernel_mixture_v41.json')
    archive=read('data/processed/kernel_likelihood_archive_v41.json')
    archive_sha=sha('data/processed/kernel_likelihood_archive_v41.json')
    manifest=read('data/manifests/kernel_likelihood_archive_v41.json')
    assert archive_sha==manifest['archive_sha256']==cfg['kernel_archive_sha256']
    assert sha('data/manifests/kernel_likelihood_archive_v41.json')==cfg['kernel_archive_manifest_sha256']
    assert sha('src/models/kernel_mixture_v41.py')==cfg['kernel_mixture_model_sha256']
    for filename,digest in manifest['source_files_sha256'].items():assert sha(filename)==digest
    assert manifest['holdout_price_rows_read']==0 and manifest['final_test_opened'] is False
    assert manifest['mixture_coverage_calculated'] is False and manifest['mixture_weights_fitted'] is False
    assert manifest['receipt_times_certified'] is False
    assert len(archive)==2065 and all(r['session']<'2025-01-01' for r in archive)
    by_session={r['session']:r for r in archive};assert len(by_session)==2065
    data=[r for r in read(cfg['feature_input']) if r['mode']=='midnight']
    for r in data:
        assert r['session']<'2025-01-01'
        for k in ['cutoff','end','feature_source_latest']:
            if r.get(k) is not None:r[k]=pd.Timestamp(r[k])
    groups=read(cfg['feature_groups_file']);selected=cfg['feature_sets']['mixture_context']
    columns=[k for g in selected for k in groups[g]]
    model=make_model('mixture_learned',columns,cfg)
    outputs={kind:{wm:{r['session']:r for r in read(f'data/processed/{EXP}_midnight_mixture_{kind}__mixture_context_{wm}_journal.json')}
                   for wm in ['W1','W2']} for kind in ['fixed','learned']}
    fits={};monthly_first={};count=0;density_checks=0;max_mass_error=0.;max_density_error=0.;max_objective_error=0.
    for i,p in enumerate(data):
        if p['session']<cfg['evaluation_start']:continue
        history=[r for r in data[:i] if r['training_valid'] and r['end']<=p['cutoff']][-504:]
        if not p['valid'] or len(history)<60:continue
        query=publication_query(p)
        monthly_first.setdefault(p['session'][:7],p['cutoff'])
        # Fit replay is shared with the frozen model; arithmetic below is independent.
        for wm in ['W1','W2']:
            prediction=model.forecast(history,query,wm)
            observed=outputs['learned'][wm][p['session']]
            assert prediction['metadata']['kernel_mixture_alpha']==observed['kernel_mixture_alpha']
            assert observed['kernel_mixture_alpha']==outputs['learned']['W1'][p['session']]['kernel_mixture_alpha']
            assert pd.Timestamp(observed['kernel_alpha_fit_cutoff'])==monthly_first[p['session'][:7]]
            replay_meta=json_safe(prediction['metadata'])
            for field in replay_meta:
                if field.startswith('kernel_alpha_'):assert replay_meta[field]==observed[field],(p['session'],field)
            for k in ['hod_zone','lod_zone']:
                assert np.array_equal(prediction[k],observed[k]),(p['session'],wm,k)
            components=list(model.components.values())
            grids=[manual_candidates(c['y'],c['w'],query,wm) for c in components]
            high=np.union1d(grids[0][0],grids[1][0]);low=np.union1d(grids[0][1],grids[1][1])
            masses=[]
            for c in components:
                bands=manual_bandwidth(c['y'],c['w'],query['atr'])
                assert np.allclose(bands,c['bandwidth'],rtol=0,atol=1e-12)
                masses.append(manual_scores(c['y'],c['w'],bands,query,wm,high,low))
            for kind in ['fixed','learned']:
                r=outputs[kind][wm][p['session']];a=r['kernel_mixture_alpha']
                for field in ['kernel_mixture_component_bandwidths','kernel_mixture_component_neff',
                              'kernel_mixture_component_state_probabilities','kernel_mixture_component_payload_sha256',
                              'kernel_mixture_union_candidate_counts']:
                    assert r[field]==replay_meta[field],(p['session'],kind,wm,field)
                assert r['kernel_mixture_union_candidate_counts']==dict(high=len(high),low=len(low))
                assert 0<=a<=1 and (kind!='fixed' or a==.5)
                score=a*masses[0]+(1-a)*masses[1]
                u,v=np.unravel_index(np.argmax(score),score.shape)
                from src.prediction.zones import width
                span=np.floor(width(wm,p['anchor'])*4)/4
                assert r['hod_zone']==[float(high[u]),float(high[u]+span)]
                assert r['lod_zone']==[float(low[v]-span),float(low[v])]
                err=abs(float(score[u,v])-r['predictive_rectangle_mass']);max_mass_error=max(max_mass_error,err)
                assert err<1e-12
                probability=a*components[0]['p']+(1-a)*components[1]['p']
                assert np.allclose(probability,r['state_probabilities'],rtol=0,atol=1e-12)
                count+=1
            if wm=='W1':
                r=observed;fit_key=r['kernel_alpha_fit_cutoff']
                if fit_key not in fits:
                    closed=independently_closed(archive,pd.Timestamp(fit_key))
                    assert len(closed)==r['kernel_alpha_fit_samples']
                    fingerprint=hashlib.sha256(json.dumps([x['session'] for x,_ in closed],separators=(',',':')).encode()).hexdigest()
                    assert fingerprint==r['kernel_alpha_sessions_sha256']
                    assert archive_sha==r['kernel_archive_sha256']
                    a=r['kernel_mixture_alpha'];values=np.array([v for _,v in closed])
                    double_zero=np.isneginf(values).all(axis=1)
                    assert int(double_zero.sum())==r['kernel_alpha_both_zero_rows']
                    assert int((~double_zero).sum())==r['kernel_alpha_informative_rows']
                    if not r['kernel_alpha_fallback_reason']:
                        assert r['kernel_alpha_true_training_log_score_finite']==(not bool(double_zero.any()))
                    if 0<a<1 and len(closed)>=60 and not r['kernel_alpha_fallback_reason']:
                        value,gradient,zero=manual_alpha_objective(a,values)
                        err=abs(value-r['kernel_alpha_objective']);max_objective_error=max(max_objective_error,err)
                        assert err<1e-9 and zero==r['kernel_alpha_both_zero_rows']
                        assert abs(gradient-r['kernel_alpha_derivative'])<1e-8
                        assert abs(gradient)<1e-4,('interior KKT',fit_key,a,gradient)
                    elif a in (0.,1.) and len(closed)>=60 and not r['kernel_alpha_fallback_reason']:
                        informative=~np.isneginf(values).all(axis=1)
                        kept=values[informative]
                        winner=kept[:,1] if a==0 else kept[:,0]
                        assert np.isfinite(winner).all(),('forbidden endpoint',fit_key,a)
                        value=float((-winner.sum()-int(double_zero.sum())*np.log(1e-12)+5*(a-.5)**2)/len(values))
                        err=abs(value-r['kernel_alpha_objective']);max_objective_error=max(max_objective_error,err)
                        assert err<1e-9
                        with np.errstate(over='ignore'):
                            difference=np.exp(kept[:,0]-winner)-np.exp(kept[:,1]-winner)
                        gradient=float((-difference.sum()+10*(a-.5))/len(values))
                        assert (gradient>=-1e-6 if a==0 else gradient<=1e-6),('boundary KKT',fit_key,a,gradient)
                    fits[fit_key]=dict(alpha=a,samples=len(closed),fallback=r['kernel_alpha_fallback_reason'],
                        double_zero_rows=int(double_zero.sum()),optimizer_success=r['kernel_alpha_optimizer_success'],
                        optimizer_iterations=r['kernel_alpha_optimizer_iterations'])
                archived=by_session[p['session']]
                if archived['target_certifiable']:
                    target=target_pairs([p])[0]
                    for source,c in model.components.items():
                        value=manual_log_density(c['y'],c['w'],c['bandwidth'],target)
                        s=archived['sources'][source]
                        assert s['forecast_available']
                        assert np.isneginf(value)==s['log_density_is_zero']
                        if np.isfinite(value):
                            err=abs(value-s['log_density_at_truth']);max_density_error=max(max_density_error,err)
                            assert err<1e-9
                        density_checks+=1
        if count%1000==0:print('independent mixture outputs',count,flush=True)
    assert count==6180
    result=dict(experiment_id=EXP,mixture_outputs_recomputed=count,closed_monthly_fits_verified=len(fits),
        validation_source_log_densities_verified=density_checks,max_rectangle_mass_error=max_mass_error,
        max_log_density_error=max_density_error,max_objective_error=max_objective_error,
        archive_sha256=archive_sha,monthly_fits=fits,holdout_price_rows_read=0,
        disclosure='Forest and optimizer replay shared; closed selection, density, objective, bandwidth, grids and CDF arithmetic independently checked')
    (ROOT/f'results/{EXP}_KERNEL_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='monthly_fits'},indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
