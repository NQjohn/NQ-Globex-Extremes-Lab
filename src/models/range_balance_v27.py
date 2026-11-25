"""Paired historical support, partitions learned from total range and balance."""
import numpy as np
from src.models.extension_distributions import target_pairs,states,extension_neighbors,tree_model
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def coordinates(y,kind):
    y=np.asarray(y,dtype=float)
    if y.ndim!=2 or y.shape[1]!=2 or not np.isfinite(y).all() or (y<0).any():raise ValueError('Invalid paired extensions')
    if kind=='sides':return np.log1p(y)
    if kind!='range_balance':raise ValueError('Unknown frozen coordinates')
    total=y.sum(axis=1)
    balance=np.divide(y[:,0]-y[:,1],total,out=np.zeros(len(y)),where=total>0)
    return np.column_stack([np.log1p(total),balance])


class RangeBalanceDistribution:
    def __init__(self,columns,kind):
        coordinates(np.zeros((1,2)),kind)
        self.columns=columns;self.kind=kind;self.month=None

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.month is not None and self.meta['model_fit_cutoff']>current['cutoff']:raise ValueError('Backward query')
        if len(history)<180:
            y,w,p,m=extension_neighbors(history,current,self.columns,min_train)
            return y,w,p,{**m,'fallback':True,'partition_coordinates':self.kind}
        if self.month!=current['session'][:7]:
            raw=matrix(history,self.columns);self.median=median_values(raw)
            x=impute(raw,self.median);self.y=target_pairs(history)
            self.forest=tree_model().fit(x,coordinates(self.y,self.kind));self.leaves=self.forest.apply(x)
            self.meta=dict(training_samples=len(history),calibration_samples=0,
                training_latest_end=max(r['end'] for r in history),model_fit_cutoff=current['cutoff'],
                fallback=False,partition_coordinates=self.kind,partition_dimensions=2)
            self.month=current['session'][:7]
        q=impute(matrix([current],self.columns),self.median)
        match=self.leaves==self.forest.apply(q)[0];count=match.sum(axis=0)
        if (count<=0).any():raise ValueError('Empty predictive leaf')
        w=(match/count).mean(axis=1);w/=w.sum()
        # Original H/L pairs are returned; no inversion or simulated targets.
        return self.y,w,np.bincount(states(self.y),weights=w,minlength=4),self.meta


class RangeBalanceRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        super().__init__(columns,'scott');self.model=RangeBalanceDistribution(columns,kind)
