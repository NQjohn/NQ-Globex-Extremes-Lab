"""Forest partitions learned from joint-distribution target embeddings."""
import numpy as np
from src.models.extension_distributions import target_pairs,states,extension_neighbors,tree_model
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.prediction.zones import width

GRID=np.array([0,.0625,.125,.25,.5,.75,1.25,2.])
SEED=271828


def density_embedding(y):
    """Fixed joint Fourier coordinates; no learned or validation-selected basis."""
    rng=np.random.default_rng(SEED)
    frequencies=np.concatenate([rng.normal(size=(16,2))/b for b in [.125,.25,.5]])
    phase=np.log1p(y)@frequencies.T
    return np.column_stack([np.cos(phase),np.sin(phase)])/np.sqrt(len(frequencies))


def coverage_embedding(rows):
    """Closed-label membership in a fixed Cartesian grid, under actual caps."""
    outputs=[]
    atr=np.asarray([p['atr'] for p in rows])[:,None]
    high=np.asarray([p['observed'][0] for p in rows])[:,None]
    low=np.asarray([p['observed'][1] for p in rows])[:,None]
    a,b=np.meshgrid(GRID,GRID,indexing='ij'); a=a.ravel(); b=b.ravel()
    hstart=np.maximum(np.round((high+a*atr)*4)/4,high)
    lupper=np.minimum(np.round((low-b*atr)*4)/4,low)
    hod=np.asarray([p['hod'] for p in rows])[:,None]
    lod=np.asarray([p['lod'] for p in rows])[:,None]
    for wm in ['W1','W2']:
        span=np.asarray([np.floor(width(wm,p['anchor'])*4)/4 for p in rows])[:,None]
        outputs.append(((hod>=hstart)&(hod<=hstart+span)
            &(lod>=lupper-span)&(lod<=lupper)).astype(float))
    return np.column_stack(outputs)


class DistributionForest:
    def __init__(self,columns,objective):
        if objective not in ('fourier','coverage'):raise ValueError('Frozen distribution objective')
        self.columns=columns;self.objective=objective;self.month=None

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.month is not None and self.meta['model_fit_cutoff']>current['cutoff']:
            raise ValueError('Backward query')
        if len(history)<180:
            y,w,p,m=extension_neighbors(history,current,self.columns,min_train)
            return y,w,p,{**m,'fallback':True,'distribution_objective':self.objective}
        if self.month!=current['session'][:7]:
            raw=matrix(history,self.columns);self.median=median_values(raw)
            x=impute(raw,self.median);self.y=target_pairs(history)
            embedding=density_embedding(self.y) if self.objective=='fourier' else coverage_embedding(history)
            self.forest=tree_model().fit(x,embedding);self.leaves=self.forest.apply(x)
            self.meta=dict(training_samples=len(history),calibration_samples=0,
                training_latest_end=max(p['end'] for p in history),model_fit_cutoff=current['cutoff'],
                fallback=False,distribution_objective=self.objective,embedding_dimensions=embedding.shape[1])
            self.month=current['session'][:7]
        q=impute(matrix([current],self.columns),self.median)
        matches=self.leaves==self.forest.apply(q)[0];count=matches.sum(axis=0)
        if (count<=0).any():raise ValueError('Empty predictive leaf')
        w=(matches/count).mean(axis=1);w/=w.sum()
        return self.y,w,np.bincount(states(self.y),weights=w,minlength=4),self.meta


class DistributionRectangle(SmoothRectangle):
    def __init__(self,columns,objective):
        super().__init__(columns,'scott')
        self.model=DistributionForest(columns,objective)
