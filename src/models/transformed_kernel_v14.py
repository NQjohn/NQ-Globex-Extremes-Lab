"""Variance-stabilized kernel densities over positive future extensions."""
import numpy as np
from scipy.special import ndtr
from src.models.smooth_rectangle_v12 import SmoothRectangle


def transform(x,kind):
    x=np.maximum(np.asarray(x,dtype=float),0)
    if kind=='log':return np.log1p(x)
    if kind=='sqrt':return np.sqrt(x)
    raise ValueError('Frozen coordinate transform')


def transformed_mass(starts,span,centers,bandwidth,kind):
    starts=np.asarray(starts)[:,None]; centers=np.asarray(centers)[None,:]
    z=transform(centers,kind); b=max(float(bandwidth),1e-8)
    normalizer=np.maximum(ndtr(z/b),1e-15)
    mass=(ndtr((transform(starts+span,kind)-z)/b)
          -ndtr((transform(starts,kind)-z)/b))/normalizer
    return np.clip(np.where(centers<=1e-9,(starts<=1e-9)&(starts+span>=0),mass),0,1)


class TransformedKernel(SmoothRectangle):
    def __init__(self,columns,kind):
        transform([0],kind)
        super().__init__(columns,'scott'); self.kind=kind

    def forecast(self,history,current,width_model):
        # Parent supplies the unchanged frozen forest and all temporal guards.
        original=super().forecast(history,current,width_model)
        y,w=self.y,self.w; atr=current['atr']; cap=original['width_cap']
        span=np.floor(cap*4)/4; delta=span/atr
        z=transform(y,self.kind); mean=np.sum(z*w[:,None],axis=0)
        std=np.sqrt(np.sum(w[:,None]*(z-mean)**2,axis=0)); neff=1/np.sum(w*w)
        bandwidth=np.maximum(std*neff**(-1/6),float(transform(.25/atr,self.kind)))
        starts=[]
        for j in range(2):
            order=np.argsort(y[:,j],kind='stable'); cdf=np.cumsum(w[order]); cdf[-1]=1
            qs=np.interp(np.linspace(0,.95,24),cdf,y[order,j])
            starts.append(np.unique(np.r_[0,np.maximum(qs-delta*.5,0),np.maximum(qs-delta,0)]))
        h,l=current['observed']
        h0=np.unique(np.maximum(np.round((h+starts[0]*atr)*4)/4,h))
        l1=np.unique(np.minimum(np.round((l-starts[1]*atr)*4)/4,l))
        hm=transformed_mass((h0-h)/atr,delta,y[:,0],bandwidth[0],self.kind)
        lm=transformed_mass((l-l1)/atr,delta,y[:,1],bandwidth[1],self.kind)
        score=(hm*w[None,:])@lm.T; i,j=np.unravel_index(np.argmax(score),score.shape)
        return {**original,'hod_zone':(float(h0[i]),float(h0[i]+span)),
            'lod_zone':(float(l1[j]-span),float(l1[j])),
            'predictive_rectangle_mass':float(score[i,j]),
            'metadata':{**self.meta,'kernel_transform':self.kind,
                'kernel_bandwidth_transformed':bandwidth.tolist(),'effective_support':float(neff),
                'mass_is_calibrated':False}}
