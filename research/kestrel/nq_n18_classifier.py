"""Candidate-conditioned classifiers, identical full versus first-future matrices."""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[key]='1'
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

PARAMS=dict(loss='log_loss',max_iter=80,max_leaf_nodes=7,min_samples_leaf=25,learning_rate=.05,l2_regularization=10,max_bins=64,early_stopping=False,random_state=26026)
TARGETS=['full_H','full_L','future_H','future_L']

def inputs(c):
    """Whitelist current predictive inputs; no current outcome admitted."""
    scale=c.get('scale');anchor=c.get('anchor');past=c.get('past');x=c.get('features')
    if scale is None or not np.isfinite(scale) or scale<=0 or anchor is None or not np.isfinite(anchor) or anchor<=0:return None
    if past is None or np.shape(past)!=(2,) or not np.isfinite(past).all() or past[0]<past[1]:return None
    if x is None or np.shape(x)!=(11,) or not np.isfinite(x).all():return None
    distances=np.unique(np.r_[np.arange(int(np.floor(4*scale/20))+1)*20.,np.floor(4*scale/.25+1e-9)*.25])
    grids=[np.unique(np.ceil(past[0]/.25-1e-9)*.25+distances),np.unique(np.floor(past[1]/.25+1e-9)*.25-distances)]
    matrices=[np.column_stack([np.tile(x,(len(g),1)),(g-anchor)/scale,np.full(len(g),20/scale)]) for g in grids]
    return grids,matrices

def expand(history,cutoff):
    if any(c['end']>=cutoff for c in history):raise ValueError('Unclosed training label')
    h=history[-252:];xx=[[],[]];ww=[[],[]];yy={k:[] for k in TARGETS};counts={k:dict(positive_days=0,negative_days=0) for k in TARGETS};grids_log=[]
    for c in h:
        assert c['target_known'];prepared=inputs(c);assert prepared is not None;grids,matrices=prepared
        for j,side in enumerate(['H','L']):
            g=grids[j];full=(abs(g-c['target'][j])<=20+1e-8).astype(int);future=full*int(c['first'][j]>c['pub']);xx[j].append(matrices[j]);ww[j].append(np.full(len(g),1/len(g)))
            for name,labels in [('full_'+side,full),('future_'+side,future)]:
                yy[name].append(labels);counts[name]['positive_days']+=int(np.any(labels==1));counts[name]['negative_days']+=int(np.any(labels==0))
        grids_log.append(dict(day=c['day'],sizes=[len(z) for z in grids]))
    if not h:return None,None,None,counts,grids_log
    return [np.concatenate(z) for z in xx],[np.concatenate(z) for z in ww],{k:np.concatenate(z) for k,z in yy.items()},counts,grids_log

def fit(history,cutoff):
    if any(c['end']>=cutoff for c in history):raise ValueError('Unclosed training label')
    h=history[-252:];meta=dict(cutoff=cutoff,fit_days=[c['day'] for c in h],latest_end=max((c['end'] for c in h),default=None),reason=None,models_ready=False)
    if len(h)<120:meta['reason']='min120days';return None,meta
    xx,ww,yy,counts,gridlog=expand(h,cutoff);meta.update(class_days=counts,grid_sizes=gridlog,side_total_weights=[float(w.sum()) for w in ww],expanded_side_rows=[len(x) for x in xx])
    if any(v['positive_days']<10 or v['negative_days']<10 for v in counts.values()):meta['reason']='class_day_minimum';return None,meta
    models={}
    try:
        with threadpool_limits(limits=1):
            for name in TARGETS:
                j=0 if name.endswith('_H') else 1;model=HistGradientBoostingClassifier(**PARAMS);model.fit(xx[j],yy[name],sample_weight=ww[j]);assert model.classes_.tolist()==[0,1];models[name]=model
    except Exception as error:meta['reason']='fit_error:'+type(error).__name__;return None,meta
    meta['models_ready']=True;return models,meta

def predict(models,c):
    prepared=inputs(c)
    if models is None or prepared is None:return None
    grids,matrices=prepared;scores={};levels={}
    with threadpool_limits(limits=1):
        for name in TARGETS:
            j=0 if name.endswith('_H') else 1;scores[name]=models[name].predict_proba(matrices[j])[:,1]
    if any(not np.isfinite(v).all() for v in scores.values()):return None
    for method,prefix in [('full_label','full'),('future_label','future')]:levels[method]=np.array([grids[j][int(np.argmax(scores[prefix+'_'+side]))] for j,side in enumerate(['H','L'])])
    return levels,grids,scores
