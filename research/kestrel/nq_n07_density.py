"""Paired nonnegative extension mixture, exact zero atoms, common candidates."""
import hashlib
import json
import numpy as np
from scipy.special import ndtr
from sklearn.ensemble import ExtraTreesRegressor
from threadpoolctl import threadpool_limits

PARAMS=dict(n_estimators=128,max_depth=6,min_samples_leaf=20,max_features=.8,bootstrap=False,random_state=271828,n_jobs=1)
METHODS=['uniform','leaf_forest']

def interval_mass(starts,span,centers,bandwidth):
    a=np.asarray(starts,float)[:,None];b=a+span;c=np.asarray(centers,float)[None,:]
    assert np.all(c>=0) and span>=0 and bandwidth>0
    lower=np.maximum(a,0.);upper=np.maximum(b,0.)
    continuous=(ndtr((upper-c)/bandwidth)-ndtr((lower-c)/bandwidth))/ndtr(c/bandwidth)
    atoms=(a<=0)&(b>=0)
    return np.clip(np.where(c==0,atoms,np.where(b>=0,continuous,0.)),0,1)

def leaf_weights(train_leaves,query_leaves):
    match=train_leaves==query_leaves;counts=match.sum(axis=0);assert np.all(counts>0)
    w=(match/counts).mean(axis=1);w=w/w.sum()
    assert np.isfinite(w).all() and np.all(w>=0) and abs(w.sum()-1)<1e-12
    return w

def bandwidth(y,w,scale):
    neff=1/np.sum(w*w);mean=np.sum(y*w[:,None],axis=0)
    sd=np.sqrt(np.sum(w[:,None]*(y-mean)**2,axis=0))
    return np.maximum(sd*neff**(-1/6),.25/scale),float(neff)

def common_candidates(y,weights,scale,past):
    starts=[];delta=40/scale
    for j in range(2):
        pieces=[np.array([0.])]
        for w in weights:
            order=np.argsort(y[:,j],kind='stable');order=order[w[order]>0];values=y[order,j];cdf=np.cumsum(w[order]);cdf[-1]=1.
            quantiles=np.interp(np.linspace(0,.95,24),cdf,values)
            pieces.extend([np.maximum(quantiles-delta/2,0),np.maximum(quantiles-delta,0)])
        starts.append(np.unique(np.concatenate(pieces)))
    assert np.allclose(past/.25,np.round(past/.25),rtol=0,atol=1e-8),'Prefix not on NQ tick grid'
    h=np.unique(np.maximum(np.round((past[0]+starts[0]*scale)/.25)*.25,past[0]))
    l=np.unique(np.minimum(np.round((past[1]-starts[1]*scale)/.25)*.25,past[1]))
    return h,l

def masses(y,w,bands,scale,past,h,l):
    hm=interval_mass((h-past[0])/scale,40/scale,y[:,0],bands[0])
    lm=interval_mass((past[1]-l)/scale,40/scale,y[:,1],bands[1])
    return (hm*w[None,:])@lm.T

def query(c):
    # Explicit allowlist: current final H/L, labels, first occurrences and post bars never enter.
    return dict(day=c['day'],pub=float(c['pub']),features=None if c['features'] is None else np.array(c['features'],float).copy(),
        scale=float(c['scale']),past=None if c['past'] is None else np.array(c['past'],float).copy())

class JointMixture:
    def __init__(self):
        self.month=None;self.last_pub=None;self.fit_count=0

    def predict(self,history,current):
        c=query(current);pub=c['pub']
        assert all(r['end']<pub for r in history),'Future or unclosed historical label'
        assert self.last_pub is None or self.last_pub<=pub,'Backward query'
        self.last_pub=pub
        ready=bool(c['features'] is not None and c['past'] is not None and np.isfinite(c['features']).all() and np.isfinite(c['scale']) and c['scale']>0 and len(history)>=60)
        if not ready:return None
        if self.month!=c['day'][:7]:
            support=history[-252:];self.x=np.array([r['x'] for r in support]);self.y=np.array([r['extensions'] for r in support]);assert self.x.shape[1]==11 and np.isfinite(self.x).all()
            assert np.isfinite(self.y).all() and np.all(self.y>=0)
            self.days=[r['day'] for r in support];self.latest_end=max(r['end'] for r in support);self.fit_pub=pub
            self.forest=ExtraTreesRegressor(**PARAMS)
            with threadpool_limits(limits=1):self.forest.fit(self.x,np.log1p(self.y));self.leaves=self.forest.apply(self.x)
            self.x.setflags(write=False);self.y.setflags(write=False);self.leaves.setflags(write=False)
            self.month=c['day'][:7];self.fit_count+=1
        assert self.latest_end<self.fit_pub<=pub
        with threadpool_limits(limits=1):
            weights=[np.full(len(self.y),1/len(self.y)),leaf_weights(self.leaves,self.forest.apply(c['features'][None,:])[0])]
            h,l=common_candidates(self.y,weights,c['scale'],c['past']);outputs={}
            for method,w in zip(METHODS,weights):
                bands,neff=bandwidth(self.y,w,c['scale']);score=masses(self.y,w,bands,c['scale'],c['past'],h,l)
                i,j=np.unravel_index(np.argmax(score),score.shape);levels=np.array([h[i]+20,l[j]-20]);zones=np.array([[h[i],h[i]+40],[l[j]-40,l[j]]])
                assert levels[0]>=levels[1] and np.allclose(zones[:,1]-zones[:,0],40)
                assert np.allclose(zones/.25,np.round(zones/.25));mass=float(score[i,j]);assert -1e-12<=mass<=1+1e-12
                outputs[method]=dict(levels=levels,zones=zones,mass=mass,weights=w.copy(),bandwidth_D20=bands.copy(),neff=neff,
                    state_weights=np.bincount((self.y[:,0]>0).astype(int)+2*(self.y[:,1]>0).astype(int),weights=w,minlength=4),
                    candidate_shape=[len(h),len(l)],support_days=list(self.days),fit_label_end=self.latest_end,fit_publication=self.fit_pub,
                    support_sha256=hashlib.sha256(json.dumps(self.days,separators=(',',':')).encode()).hexdigest())
        return outputs
