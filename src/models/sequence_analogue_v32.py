"""Closed six-hour prefix analogues, aligned or band-one DTW, same Scott zones."""
import numpy as np
from src.models.extension_distributions import MonthlyDistribution,target_pairs,states
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle

CHANNELS=('close_z','range','rv','volume_share')


def sequence(row):
    return np.asarray([[row['features'].get(f'prefix_h{i}_{c}') for c in CHANNELS] for i in range(6)],dtype=float)


def distances(library,query,scale,band):
    x=np.asarray(library,dtype=float);q=np.asarray(query,dtype=float);s=np.asarray(scale,dtype=float)
    if x.ndim!=3 or x.shape[1:]!=(6,4) or q.shape!=(6,4) or s.shape!=(4,) or not np.isfinite(x).all() or not np.isfinite(q).all() or not np.isfinite(s).all() or (s<=0).any():
        raise ValueError('Invalid complete sequence design')
    if band not in (0,1):raise ValueError('Frozen time-warp band')
    cost=np.mean(((x[:,:,None,:]-q[None,None,:,:])/s)**2,axis=3)
    d=np.full((len(x),7,7),np.inf);d[:,0,0]=0
    for i in range(1,7):
        for j in range(max(1,i-band),min(6,i+band)+1):
            d[:,i,j]=cost[:,i-1,j-1]+np.minimum(np.minimum(d[:,i-1,j],d[:,i,j-1]),d[:,i-1,j-1])
    return d[:,6,6]/6


class SequenceAnalogueDistribution:
    def __init__(self,columns,kind):
        if kind not in ('baseline','aligned','warped'):raise ValueError('Unknown frozen sequence method')
        self.kind=kind;self.base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False);self.last_cut=None

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        cut=current['cutoff']
        if self.last_cut is not None and cut<self.last_cut:raise ValueError('Backward query')
        self.last_cut=cut
        reference=self.base.samples(history,current,min_train)
        if self.kind=='baseline':
            y,w,p,m=reference
            return y,w,p,{**m,'sequence_method':self.kind,'sequence_fallback':False}
        q=sequence(current);x=np.asarray([sequence(p) for p in history])
        complete=np.isfinite(x).all(axis=(1,2));rows=[p for p,ok in zip(history,complete) if ok];x=x[complete]
        known=bool(np.isfinite(q).all())
        info=dict(sequence_method=self.kind,sequence_query_complete=known,sequence_complete_candidates=len(rows))
        if not known or len(rows)<60:
            y,w,p,m=reference
            return y,w,p,{**m,**info,'fallback':True,'sequence_fallback':True}
        raw=x.reshape(-1,4);spread=np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0)
        scale=np.where(spread>1e-6,spread,1.)
        d=distances(x,q,scale,0 if self.kind=='aligned' else 1)
        n=max(60,int(np.ceil(len(rows)/4)));ids=np.argsort(d,kind='stable')[:n]
        chosen=[rows[i] for i in ids];y=target_pairs(chosen);w=np.ones(n)/n
        meta={**info,'fallback':False,'sequence_fallback':False,'training_samples':n,
            'training_latest_end':max(r['end'] for r in rows),'model_fit_cutoff':cut,'calibration_samples':0,
            'sequence_feature_scaling_samples':len(rows),'sequence_selected_sessions':[r['session'] for r in chosen],
            'sequence_selected_count':n,'sequence_band':0 if self.kind=='aligned' else 1,
            'sequence_channel_scale':scale.tolist(),'sequence_nearest_distance':float(d[ids[0]]),
            'sequence_selected_max_distance':float(d[ids[-1]])}
        return y,w,np.bincount(states(y),weights=w,minlength=4),meta


class SequenceAnalogueRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        super().__init__(columns,'scott');self.model=SequenceAnalogueDistribution(columns,kind)
