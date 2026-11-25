"""Boundary-aware kernel rectangle mass; smoothing never changes zone caps."""
import numpy as np
from scipy.special import ndtr
from src.models.extension_distributions import MonthlyDistribution
from src.prediction.zones import width


def interval_mass(starts, span, centers, bandwidth):
    """Truncated Gaussian above zero; exact zero extensions remain point atoms."""
    starts=np.asarray(starts)[:,None]; centers=np.asarray(centers)[None,:]
    b=max(float(bandwidth),1e-8)
    normalizer=np.maximum(ndtr(centers/b),1e-15)
    mass=(ndtr((starts+span-centers)/b)-ndtr((starts-centers)/b))/normalizer
    atoms=centers<=1e-9
    return np.clip(np.where(atoms,(starts<=1e-9)&(starts+span>=0),mass),0,1)


class SmoothRectangle:
    def __init__(self,columns,bandwidth_rule):
        if bandwidth_rule not in ('scott','half_scott'): raise ValueError('Frozen bandwidth rule')
        self.model=MonthlyDistribution(columns,'leaf_forest',manage_threads=False)
        self.rule=bandwidth_rule; self.key=None

    def forecast(self,history,current,width_model):
        if current['mode']!='midnight': raise ValueError('Midnight only')
        if any(p['end']>current['cutoff'] for p in history): raise ValueError('Future labels')
        if self.key is not None and self.meta['model_fit_cutoff'] is not None and self.meta['model_fit_cutoff']>current['cutoff']:
            raise ValueError('Backward query')
        key=(current['session'],current['cutoff'])
        if key!=self.key:
            self.y,self.w,self.prob,self.meta=self.model.samples(history,current)
            self.key=key
        y,w=self.y,self.w; cap=width(width_model,current['anchor'])
        span=np.floor(cap*4)/4; delta=span/current['atr']
        neff=1/np.sum(w*w); center=np.sum(y*w[:,None],axis=0)
        std=np.sqrt(np.sum(w[:,None]*(y-center)**2,axis=0))
        bandwidth=np.maximum(std*neff**(-1/6),.25/current['atr'])
        if self.rule=='half_scott': bandwidth=bandwidth*.5
        starts=[]
        for j in range(2):
            order=np.argsort(y[:,j],kind='stable'); values=y[order,j]
            cdf=np.cumsum(w[order]); cdf[-1]=1
            qs=np.interp(np.linspace(0,.95,24),cdf,values)
            candidates=np.unique(np.r_[0,np.maximum(qs-delta*.5,0),np.maximum(qs-delta,0)])
            starts.append(candidates)
        h,l=current['observed']; atr=current['atr']
        h0=np.unique(np.maximum(np.round((h+starts[0]*atr)*4)/4,h))
        l1=np.unique(np.minimum(np.round((l-starts[1]*atr)*4)/4,l))
        hm=interval_mass((h0-h)/atr,delta,y[:,0],bandwidth[0])
        lm=interval_mass((l-l1)/atr,delta,y[:,1],bandwidth[1])
        scores=(hm*w[None,:])@lm.T
        i,j=np.unravel_index(np.argmax(scores),scores.shape)
        return dict(hod_zone=(float(h0[i]),float(h0[i]+span)),
            lod_zone=(float(l1[j]-span),float(l1[j])),width_cap=cap,
            state_probabilities=self.prob,predictive_rectangle_mass=float(scores[i,j]),
            metadata={**self.meta,'kernel_bandwidth_rule':self.rule,
                'kernel_bandwidth_atr':bandwidth.tolist(),'effective_support':float(neff),
                'mass_is_calibrated':False})
