"""Paired extension distributions and explicit four-state hurdle mixtures."""
import numpy as np
from contextlib import nullcontext
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from src.models.indicator_research import matrix,median_values,impute,neighbor_samples


def target_pairs(rows):
    y=[]
    for p in rows:
        if p['mode']=='midnight':
            h,l=p['observed']
            if p['hod']<h-1e-9 or p['lod']>l+1e-9:raise ValueError('Label incompatible with known prefix')
            y.append([(p['hod']-h)/p['atr'],(l-p['lod'])/p['atr']])
        else:y.append([(p['hod']-p['anchor'])/p['atr'],(p['lod']-p['anchor'])/p['atr']])
    return np.asarray(y,dtype=float)


def states(y):return (y[:,0]>1e-9).astype(int)+2*(y[:,1]>1e-9).astype(int)


def project_pairs(y,current,extension=True):
    if current['mode']=='midnight' and extension:
        h,l=current['observed']
        return np.column_stack([h+np.maximum(y[:,0],0)*current['atr'],l-np.maximum(y[:,1],0)*current['atr']])
    points=current['anchor']+y*current['atr']
    # Residual predictive samples may cross; preserve the physical H >= L order.
    return np.column_stack([np.maximum(points[:,0],points[:,1]),np.minimum(points[:,0],points[:,1])])


def nearest_indices(x,q,n):
    spread=np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0)
    spread=np.maximum(spread,1e-6)
    spread[x.shape[1]//2:]=1.
    return np.argsort(np.sum(((x-q)/spread)**2,axis=1),kind='stable')[:n]


def extension_neighbors(history,current,columns,min_train=60):
    raw=matrix(history,columns);median=median_values(raw)
    x=impute(raw,median);q=impute(matrix([current],columns),median)[0]
    selected=nearest_indices(x,q,max(min_train,int(np.ceil(len(history)/4))))
    rows=[history[i] for i in selected];y=target_pairs(rows);w=np.ones(len(y))/len(y)
    probs=np.bincount(states(y),weights=w,minlength=4) if current['mode']=='midnight' else None
    return y,w,probs,dict(training_samples=len(rows),training_latest_end=max(p['end'] for p in rows),
        model_fit_cutoff=None,calibration_samples=0,fallback=False)


def tree_model():
    return ExtraTreesRegressor(n_estimators=128,max_depth=6,min_samples_leaf=20,max_features=.8,
        bootstrap=False,n_jobs=1,random_state=271828)


class MonthlyDistribution:
    def __init__(self,columns,kind,manage_threads=True):
        self.columns=columns;self.kind=kind;self.month=None;self.manage_threads=manage_threads

    def thread_context(self):
        return threadpool_limits(limits=1) if self.manage_threads else nullcontext()

    def _classifier_probs(self,x):
        if self.classifier is None:return np.tile(self.class_constant,(len(x),1))
        p=np.zeros((len(x),4));p[:,self.classifier.classes_.astype(int)]=self.classifier.predict_proba(x)
        return p

    def samples(self,history,current,min_train=60):
        if len(history)<180:
            y,w,p,m=extension_neighbors(history,current,self.columns,min_train);m['fallback']=True
            return y,w,p,m
        month=current['session'][:7];mode=current['mode']
        if self.month!=month:
            calibrated=self.kind in ['residual_forest','hurdle_forest','hurdle_logit_neighbors']
            nc=max(30,int(np.ceil(len(history)/4))) if calibrated else 0
            fit=history[:-nc] if nc else history;cal=history[-nc:] if nc else []
            raw=matrix(fit,self.columns);self.median=median_values(raw)
            self.x=impute(raw,self.median);self.y=target_pairs(fit)
            self.center=np.median(self.x,axis=0)
            spread=np.quantile(self.x,.75,axis=0)-np.quantile(self.x,.25,axis=0)
            self.scaler=np.where(spread>=1e-6,spread,1.)
            self.scaler[len(self.columns):]=1.
            self.meta=dict(training_samples=len(fit),calibration_samples=len(cal),
                training_latest_end=max(p['end'] for p in history),model_fit_cutoff=current['cutoff'],fallback=False)
            with self.thread_context():
                if self.kind!='hurdle_logit_neighbors':
                    self.forest=tree_model()
                    transformed=np.log1p(self.y) if mode=='midnight' else self.y
                    self.forest.fit(self.x,transformed)
                    self.leaves=self.forest.apply(self.x)
                if self.kind=='residual_forest':
                    cx=impute(matrix(cal,self.columns),self.median)
                    self.residuals=target_pairs(cal)-self.forest.predict(cx)
                if self.kind.startswith('hurdle') and mode=='midnight':
                    self.state=states(self.y);self.classifier=None
                    self.class_constant=np.bincount(self.state,minlength=4)/len(self.state)
                    if len(np.unique(self.state))>1:
                        if self.kind=='hurdle_forest':
                            self.classifier=HistGradientBoostingClassifier(max_iter=100,learning_rate=.05,max_leaf_nodes=7,
                                min_samples_leaf=30,l2_regularization=10.,early_stopping=False,random_state=271828)
                        else:self.classifier=LogisticRegression(C=.1,max_iter=500,random_state=271828)
                        fitx=(self.x-self.center)/self.scaler if self.kind=='hurdle_logit_neighbors' else self.x
                        self.classifier.fit(fitx,self.state)
                    cx=impute(matrix(cal,self.columns),self.median)
                    if self.kind=='hurdle_logit_neighbors':cx=(cx-self.center)/self.scaler
                    predicted=self._classifier_probs(cx).mean(axis=0)
                    actual=(np.bincount(states(target_pairs(cal)),minlength=4)+1)/(len(cal)+4)
                    self.calibration_ratio=actual/np.maximum(predicted,1e-6)
            self.month=month
        q=impute(matrix([current],self.columns),self.median)
        assert self.meta['training_latest_end']<=self.meta['model_fit_cutoff']<=current['cutoff']
        with self.thread_context():
            if self.kind=='residual_forest':
                y=self.residuals+self.forest.predict(q)[0]
                return y,np.ones(len(y))/len(y),None,self.meta
            if self.kind!='hurdle_logit_neighbors':
                leaves=self.forest.apply(q)[0]
                matches=self.leaves==leaves
                size=np.maximum(matches.sum(axis=0),1)
                weight=(matches/size).mean(axis=1)
            else:weight=np.zeros(len(self.y))
            if self.kind.startswith('hurdle') and mode=='midnight':
                xq=(q-self.center)/self.scaler if self.kind=='hurdle_logit_neighbors' else q
                probs=self._classifier_probs(xq)[0]*self.calibration_ratio
                for state in range(4):
                    mask=self.state==state
                    if not mask.any():probs[state]=0;continue
                    if self.kind=='hurdle_logit_neighbors':
                        ids=np.flatnonzero(mask);count=max(20,int(np.ceil(len(ids)/4)))
                        selected=nearest_indices(self.x[ids],q[0],min(count,len(ids)))
                        weight[ids[selected]]=1/len(selected)
                    total=weight[mask].sum()
                    if total<=0:weight[mask]=1/int(mask.sum());total=1.
                    weight[mask]=weight[mask]/total*probs[state]
                weight/=weight.sum();probs=np.bincount(self.state,weights=weight,minlength=4)
            else:
                weight/=weight.sum()
                probs=np.bincount(states(self.y),weights=weight,minlength=4) if mode=='midnight' else None
        return self.y,weight,probs,self.meta
