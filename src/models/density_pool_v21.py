"""Combine conditional mass before one fixed-width pair of zones is selected."""
import numpy as np
from src.models.extension_distributions import MonthlyDistribution,states
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

PRIOR_SHARE=.05


def pool_weights(weights,rule):
    a=np.asarray(weights,dtype=float)
    if a.ndim!=2 or not a.shape[0] or not a.shape[1] or not np.isfinite(a).all() or (a<0).any() or (a.sum(axis=1)<=0).any():
        raise ValueError('Finite nonnegative member mass required')
    a=a/a.sum(axis=1,keepdims=True)
    a=(1-PRIOR_SHARE)*a+PRIOR_SHARE/a.shape[1]
    if rule=='linear':w=a.mean(axis=0)
    elif rule=='logarithmic':
        z=np.log(a).mean(axis=0);w=np.exp(z-z.max())
    elif rule=='reference':w=a[0]
    else:raise ValueError('Unknown frozen pool')
    return w/w.sum()


class DensityPool:
    def __init__(self,member_columns,rule):
        if rule not in ('linear','logarithmic','reference'):raise ValueError('Unknown frozen pool')
        if len(member_columns)!=3:raise ValueError('Three prespecified contexts required')
        self.rule=rule
        self.fit_cutoff=None
        self.models=[MonthlyDistribution(c,'leaf_forest',manage_threads=False)
            for c in (member_columns[:1] if rule=='reference' else member_columns)]

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.fit_cutoff is not None and self.fit_cutoff>current['cutoff']:raise ValueError('Backward query')
        if len(history)<180:
            y,w,prob,meta=self.models[0].samples(history,current,min_train)
            return y,w,prob,{**meta,'fallback':True,'density_pool':self.rule,'pool_members':1}
        outputs=[m.samples(history,current,min_train) for m in self.models]
        y=outputs[0][0];meta=outputs[0][3]
        if meta['model_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        for points,weights,prob,m in outputs:
            if not np.array_equal(y,points):raise ValueError('Predictive supports do not align')
            for k in ['model_fit_cutoff','training_latest_end','training_samples']:
                if m[k]!=meta[k]:raise ValueError('Member training windows do not align')
        w=pool_weights([v[1] for v in outputs],self.rule)
        self.fit_cutoff=meta['model_fit_cutoff']
        probs=np.bincount(states(y),weights=w,minlength=4)
        return y,w,probs,{**meta,'density_pool':self.rule,'pool_members':len(outputs),
            'pool_uniform_prior_share':PRIOR_SHARE,'pool_effective_support':float(1/np.sum(w*w))}


class DensityPoolRectangle(SmoothRectangle):
    def __init__(self,columns,member_columns,rule):
        super().__init__(columns,'scott')
        self.model=DensityPool(member_columns,rule)
