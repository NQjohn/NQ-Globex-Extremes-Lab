"""Chronological calibration diagnostic; archived levels never changed."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit,logit
from . import nq_n01 as core

OUT=core.ROOT/'research/kestrel/nq_c01_20261126';PRIVATE=core.ROOT/'data/databento/nq_c01_20261126'
SOURCES=[('nq_n03','ridge_path_residual'),('nq_n04','hgb_residual')]
EDGES=np.array([0,.02,.05,.10,.20,.50,1.]);THRESHOLDS=[0,.02,.05,.10,.20,.50]

def fit_probability(history,mass):
    hh=history[-756:];y=np.array([r['outcome'] for r in hh],float)
    if len(hh)<252 or y.sum()<10 or (1-y).sum()<10:return None
    x=logit(np.clip([r['mass'] for r in hh],1e-6,1-1e-6));xnow=float(logit(np.clip(mass,1e-6,1-1e-6)))
    def objective(theta):
        z=theta[0]+theta[1]*x;p=expit(z);err=p-y
        return float(np.sum(np.logaddexp(0,z)-y*z)+5*theta[1]**2),np.array([err.sum(),err@x+10*theta[1]])
    rate=(y.sum()+1)/(len(y)+2)
    fit=minimize(objective,[float(logit(rate)),0.],method='L-BFGS-B',jac=True,bounds=[(-20,20),(0,20)],options=dict(maxiter=200,ftol=1e-12))
    if not fit.success or not np.isfinite(fit.x).all():return dict(failure=str(fit.message))
    return dict(probability=float(expit(fit.x[0]+fit.x[1]*xnow)),constant_probability=float(rate),
        fit_n=len(hh),fit_successes=int(y.sum()),max_label_end=max(r['end'] for r in hh),coefficients=fit.x.tolist())

def interval_setup(rows):
    weeks={};ids=[]
    for r in rows:
        iso=pd.Timestamp(r['day']).isocalendar();key=(iso.year,iso.week)
        if key not in weeks:weeks[key]=len(weeks)
        ids.append(weeks[key])
    ids=np.array(ids);nw=len(weeks);rng=np.random.default_rng(26011)
    boot=((rng.integers(nw,size=(2000,(nw+3)//4))[:,:,None]+np.arange(4))%nw).reshape(2000,-1)[:,:nw]
    def ratio_ci(numerator,denominator):
        numer=np.bincount(ids,weights=np.array(numerator,float),minlength=nw)[boot].sum(axis=1)
        denom=np.bincount(ids,weights=np.array(denominator,float),minlength=nw)[boot].sum(axis=1)
        values=numer[denom>0]/denom[denom>0]
        return np.quantile(values,[.025,.975]).tolist() if len(values) else None
    return ratio_ci

def summarize(rows):
    ci=interval_setup(rows);n=len(rows);valid=np.array([r['probability'] is not None for r in rows]);p=np.array([r['probability'] if r['probability'] is not None else -1 for r in rows]);y=np.array([r['outcome'] for r in rows],float)
    curve=[];thresholds=[]
    for i in range(len(EDGES)-1):
        mask=valid&(p>=EDGES[i])&(p<(EDGES[i+1]) if i<len(EDGES)-2 else p<=EDGES[i+1]);count=int(mask.sum())
        curve.append(dict(low=float(EDGES[i]),high=float(EDGES[i+1]),n=count,successes=int(y[mask].sum()),
            mean_predicted=float(p[mask].mean()) if count else None,observed=float(y[mask].mean()) if count else None,ci95=ci(y*mask,mask)))
    for threshold in THRESHOLDS:
        mask=valid&(p>=threshold);count=int(mask.sum());successes=int(y[mask].sum())
        thresholds.append(dict(threshold=threshold,selected=count,abstentions=n-count,frequency=count/n,
            successes=successes,conditional=successes/count if count else None,conditional_ci95=ci(y*mask,mask),global_rate=successes/n,global_ci95=ci(y*mask,np.ones(n))))
    proper=None
    if valid.any():
        pp=np.clip(p[valid],1e-12,1-1e-12);yy=y[valid];null=np.array([r['constant_probability'] for r in rows if r['probability'] is not None])
        proper=dict(n=int(valid.sum()),successes=int(yy.sum()),brier=float(np.mean((pp-yy)**2)),constant_brier=float(np.mean((null-yy)**2)),
            log_loss=float(-np.mean(yy*np.log(pp)+(1-yy)*np.log1p(-pp))),constant_log_loss=float(-np.mean(yy*np.log(null)+(1-yy)*np.log1p(-null))))
    return dict(sessions=n,scored=int(valid.sum()),unscored=int((~valid).sum()),verified_successes_all=int(y.sum()),proper_scores=proper,reliability=curve,thresholds=thresholds)

def run():
    cal=pd.read_csv(core.CAL);cal['end_epoch']=core.epoch_seconds(cal.end);ends=cal.groupby('session').end_epoch.max().to_dict();ledger=[];source_hashes={}
    for family,method in SOURCES:
        source=core.ROOT/f'data/databento/{family}_20261126';rr=[]
        for name in ['development.json','evaluation_private.json']:
            p=source/name;source_hashes[family+'/'+name]=core.digest(p);rr+=json.loads(p.read_text())
        for clock in ['18:00','00:00']:
            history=[]
            for r in sorted([r for r in rr if r['method']==method and r['clock']==clock],key=lambda r:r['day']):
                pub=core.epoch_seconds([r['publication_utc']])[0];assert all(h['end']<pub for h in history)
                mass=r['training_concentration'];available=bool(r['forecast'] and mass is not None);fit=fit_probability(history,mass) if available else None
                if fit is not None and 'failure' not in fit:assert fit['max_label_end']<pub
                result=dict(day=r['day'],cohort=r['cohort'],clock=clock,family=family,method=method,outcome=bool(r['strict_joint']),
                    target_known=r['target_known'],diagnostic_levels_available=r['levels'] is not None,status='unverified_research',
                    probability=None,constant_probability=None,fit=None,publication_utc=r['publication_utc'])
                if fit is not None:
                    result['fit']=fit
                    if 'failure' not in fit:result.update(probability=fit['probability'],constant_probability=fit['constant_probability'])
                ledger.append(result)
                if available:history.append(dict(end=ends[r['day']],mass=mass,outcome=bool(r['strict_joint'])))
    core.save(PRIVATE/'chronological_scores.json',ledger)
    results={family+'/'+clock:summarize([r for r in ledger if r['family']==family and r['clock']==clock and r['cohort']=='evaluation']) for family,_ in SOURCES for clock in ['18:00','00:00']}
    core.save(OUT/'evaluation.json',dict(status='reused_development_not_live_validated',results=results,source_sha256=core.digest(Path(__file__)),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_C01_CALIBRATION_PROTOCOL.md'),source_archive_sha256=source_hashes,designated_holdout_rows_read=0,
        fits_failed=sum(r['fit'] is not None and 'failure' in r['fit'] for r in ledger),local_level_model_comparisons=22,
        confidence_series=4,fixed_thresholds=THRESHOLDS))
    print(json.dumps({k:dict(scored=v['scored'],proper=v['proper_scores']) for k,v in results.items()},indent=2))

if __name__=='__main__':run()
