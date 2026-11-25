"""Transport paired closed-session future excursions across current barriers."""
import hashlib,json
import numpy as np
from src.models.extension_distributions import MonthlyDistribution,states,nearest_indices
from src.models.indicator_research import matrix,median_values,impute
from src.models.joint_density_v9 import JointDensityDistribution
from src.models.smooth_rectangle_v12 import SmoothRectangle


def future_pairs(rows):
    """Closed future extrema relative to their available midnight anchor.

    Adding the anchor as the initial path point cannot change full-session
    extrema because it already belongs to the observed prefix.
    """
    values=[]
    for r in rows:
        h,l=r['observed'];a=r['anchor'];atr=r['atr']
        fh,fl=r.get('future_hod'),r.get('future_lod')
        if fh is None or fl is None or not np.isfinite([h,l,a,atr,fh,fl]).all() or atr<=0:
            raise ValueError('Finite closed future excursion labels required')
        if not l<=a<=h or fh<fl:
            raise ValueError('Incompatible future path and observed prefix')
        if abs(r['hod']-max(h,fh))>1e-9 or abs(r['lod']-min(l,fl))>1e-9:
            raise ValueError('Full-session/future label identity violated')
        values.append([max(fh-a,0)/atr,max(a-fl,0)/atr])
    return np.asarray(values,dtype=float)


def apply_barriers(excursions,current):
    h,l=current['observed'];a=current['anchor'];atr=current['atr']
    if not np.isfinite([h,l,a,atr]).all() or atr<=0 or not l<=a<=h:
        raise ValueError('Invalid current publication barriers')
    barriers=np.asarray([(h-a)/atr,(a-l)/atr])
    return np.maximum(np.asarray(excursions)-barriers,0)


class FutureTransportDistribution:
    def __init__(self,columns,kind):
        if kind not in ('transport','learned'):raise ValueError('Unknown frozen future transport')
        self.columns=columns;self.kind=kind
        self.base=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)

    def samples(self,history,current,min_train=60):
        JointDensityDistribution.check_history(history,current,min_train)
        if self.base.month is not None and self.base.meta['model_fit_cutoff']>current['cutoff']:
            raise ValueError('Backward query')
        if len(history)<180:
            # Exactly the original extension_neighbors IDs, but future pairs
            # are projected through current rather than historical barriers.
            raw=matrix(history,self.columns);median=median_values(raw)
            x=impute(raw,median);q=impute(matrix([current],self.columns),median)[0]
            ids=nearest_indices(x,q,max(min_train,int(np.ceil(len(history)/4))))
            support=[history[i] for i in ids];u=future_pairs(support)
            self.support_sessions=[r['session'] for r in support]
            w=np.ones(len(support))/len(support)
            meta=dict(training_samples=len(support),calibration_samples=0,
                training_latest_end=max(r['end'] for r in support),model_fit_cutoff=None,fallback=True)
        else:
            refit=self.base.month!=current['session'][:7]
            if refit:
                self.future=future_pairs(history)
                self.support_sessions=[r['session'] for r in history]
            if self.kind=='learned':
                # Temporary synthetic target representation only. The raw
                # historical labels and future fields remain unchanged.
                training=[{**r,'hod':r['observed'][0]+u[0]*r['atr'],
                    'lod':r['observed'][1]-u[1]*r['atr']}
                    for r,u in zip(history,future_pairs(history))] if refit else history
            else:training=history
            _,w,_,meta=self.base.samples(training,current,min_train)
            u=self.future
        y=apply_barriers(u,current)
        digest=hashlib.sha256(json.dumps(self.support_sessions,separators=(',',':')).encode()).hexdigest()
        metadata={**meta,'future_transport':self.kind,
            'future_partition_target':'log1p_future_excursions' if self.kind=='learned' else 'log1p_original_extensions',
            'future_support_count':len(self.support_sessions),'future_support_sessions_sha256':digest,
            'future_labels_from_closed_sessions_only':True}
        return y,w,np.bincount(states(y),weights=w,minlength=4),metadata


class FutureTransportRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','transport','learned'):raise ValueError('Unknown frozen future method')
        super().__init__(columns,'scott');self.kind=kind
        if kind!='baseline':self.model=FutureTransportDistribution(columns,kind)

    def forecast(self,history,current,width_model):
        JointDensityDistribution.check_history(history,current,60)
        result=super().forecast(history,current,width_model)
        return {**result,'metadata':{**result['metadata'],'future_transport_method':self.kind}}
