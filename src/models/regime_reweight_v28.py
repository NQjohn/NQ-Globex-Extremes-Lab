"""Closed-history age or covariate-shift mass on the unchanged forest support."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from src.models.extension_distributions import MonthlyDistribution,target_pairs,states
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

RECENT=63


def importance_factors(history,columns,kind):
    n=len(history)
    if n<180:raise ValueError('Full-support reweighting requires180 closed samples')
    if kind=='recency':return np.exp2(-np.arange(n-1,-1,-1)/RECENT)
    if kind!='ratio':raise ValueError('Unknown fixed reweighting')
    raw=matrix(history,columns);x=impute(raw,median_values(raw))
    center=np.median(x,axis=0);spread=np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0)
    scale=np.where(spread>1e-6,spread,1.);scale[len(columns):]=1.
    x=(x-center)/scale
    label=np.zeros(n,dtype=int);label[-RECENT:]=1
    classifier=LogisticRegression(C=.1,class_weight='balanced',max_iter=500,
        solver='lbfgs',random_state=271828).fit(x,label)
    p=np.clip(classifier.predict_proba(x)[:,1],1e-6,1-1e-6)
    odds=p/(1-p);prior=RECENT/n
    # Balanced-class odds estimate recent/old density. Convert to recent/full.
    return np.clip(odds/(1-prior+prior*odds),.25,4.)


class RegimeReweightDistribution:
    def __init__(self,columns,kind):
        if kind not in ('control','recency','ratio'):raise ValueError('Unknown frozen reweighting')
        self.columns=columns;self.kind=kind;self.fit_cutoff=None
        self.base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.fit_cutoff is not None and self.fit_cutoff>current['cutoff']:raise ValueError('Backward query')
        y,w,prob,meta=self.base.samples(history,current,min_train)
        if self.kind=='control' or meta['fallback']:
            return y,w,prob,{**meta,'regime_reweighting':self.kind,'regime_weights_applied':False}
        if self.fit_cutoff!=meta['model_fit_cutoff']:
            if not np.array_equal(target_pairs(history),y):raise ValueError('Training support misalignment')
            self.factors=importance_factors(history,self.columns,self.kind)
            self.fit_cutoff=meta['model_fit_cutoff']
        if len(y)!=len(self.factors):raise ValueError('Frozen support changed within fit')
        mass=w*self.factors;mass/=mass.sum()
        return y,mass,np.bincount(states(y),weights=mass,minlength=4),{**meta,
            'regime_reweighting':self.kind,'regime_weights_applied':True,
            'reweight_fit_cutoff':self.fit_cutoff,'reweight_training_latest_end':meta['training_latest_end'],
            'regime_recent_sessions':RECENT,'regime_factor_min':float(self.factors.min()),
            'regime_factor_max':float(self.factors.max()),'regime_effective_support':float(1/np.sum(mass*mass))}


class RegimeReweightRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        super().__init__(columns,'scott');self.model=RegimeReweightDistribution(columns,kind)
