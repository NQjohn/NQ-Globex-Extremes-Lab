"""L1 versus L2 forest partitions; all original paired labels retain mass."""
import numpy as np
from src.models.extension_distributions import target_pairs,states,extension_neighbors,tree_model
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


class RobustSplitDistribution:
    def __init__(self,columns,criterion):
        if criterion not in ('squared_error','absolute_error'):raise ValueError('Unknown frozen split criterion')
        self.columns=columns;self.criterion=criterion;self.month=None

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.month is not None and self.meta['model_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        if len(history)<180:
            y,w,p,m=extension_neighbors(history,current,self.columns,min_train)
            return y,w,p,{**m,'fallback':True,'split_impurity':self.criterion}
        if self.month!=current['session'][:7]:
            raw=matrix(history,self.columns);self.median=median_values(raw)
            x=impute(raw,self.median);self.y=target_pairs(history)
            self.forest=tree_model().set_params(criterion=self.criterion).fit(x,np.log1p(self.y))
            self.leaves=self.forest.apply(x)
            self.meta=dict(training_samples=len(history),calibration_samples=0,
                training_latest_end=max(r['end'] for r in history),model_fit_cutoff=current['cutoff'],
                fallback=False,split_impurity=self.criterion,split_targets='log1p_original_HL_extensions',
                original_paired_support_rows=len(self.y))
            self.month=current['session'][:7]
        q=impute(matrix([current],self.columns),self.median)
        match=self.leaves==self.forest.apply(q)[0];count=match.sum(axis=0)
        if (count<=0).any():raise ValueError('Empty predictive leaf')
        w=(match/count).mean(axis=1);w/=w.sum()
        return self.y,w,np.bincount(states(self.y),weights=w,minlength=4),self.meta


class RobustSplitRectangle(SmoothRectangle):
    def __init__(self,columns,criterion):
        super().__init__(columns,'scott');self.model=RobustSplitDistribution(columns,criterion)
