"""Small paired trees: same continuous modal leaves, distinct split criteria."""
import numpy as np
from .joint_rectangle import RangeMaximum

PARAMS=dict(max_depth=3,min_leaf=40)

def modal(y,epsilon):
    y=np.asarray(y,float);e=np.asarray(epsilon,float);low=np.maximum(0,y-e[:,None]);high=y+e[:,None]
    assert len(y) and np.isfinite(low).all() and np.all(high>=low)
    ys=np.unique(low[:,1]);left=np.searchsorted(ys,low[:,1]);right=np.searchsorted(ys,high[:,1]+1e-12,side='right')
    starts=np.argsort(low[:,0],kind='stable');ends=np.argsort(high[:,0],kind='stable');tree=RangeMaximum(len(ys));i=j=0;best=-1;point=None
    for a in np.unique(low[:,0]):
        while i<len(y) and low[starts[i],0]<=a+1e-12:
            k=starts[i];tree.add(int(left[k]),int(right[k]),1);i+=1
        while j<len(y) and high[ends[j],0]<a-1e-12:
            k=ends[j];tree.add(int(left[k]),int(right[k]),-1);j+=1
        count,k=tree.best();count=int(round(count))
        if count>best:best=count;point=np.array([a,ys[k]])
    assert int(np.all((point>=low-1e-10)&(point<=high+1e-10),axis=1).sum())==best
    return point,best

def sse(y):
    return float(np.sum((y-y.mean(axis=0))**2))

def fit(x,y,epsilon,criterion,max_depth=3,min_leaf=40):
    x=np.asarray(x,float);y=np.asarray(y,float);e=np.asarray(epsilon,float);cache={}
    assert criterion in ['l2_modal','coverage_modal'] and np.isfinite(x).all() and np.all(y>=-1e-9)
    def representative(ids):
        key=tuple(ids)
        if key not in cache:cache[key]=modal(y[ids],e[ids])
        return cache[key]
    def grow(ids,depth):
        point,count=representative(ids);leaf=dict(point=point.tolist(),count=count,n=len(ids),indices=ids.tolist())
        if depth>=max_depth or len(ids)<2*min_leaf:return leaf
        parent=sse(y[ids]) if criterion=='l2_modal' else count;winner=None;best=0.
        for feature in range(x.shape[1]):
            threshold=float(np.median(x[ids,feature]));mask=x[ids,feature]<=threshold;left=ids[mask];right=ids[~mask]
            if min(len(left),len(right))<min_leaf:continue
            gain=parent-sse(y[left])-sse(y[right]) if criterion=='l2_modal' else representative(left)[1]+representative(right)[1]-parent
            if gain>best:best=float(gain);winner=(feature,threshold,left,right)
        if winner is None:return leaf
        feature,threshold,left,right=winner
        return dict(**leaf,feature=feature,threshold=threshold,gain=best,left=grow(left,depth+1),right=grow(right,depth+1))
    return grow(np.arange(len(x)),0)

def predict(tree,x):
    while 'feature' in tree:tree=tree['left'] if x[tree['feature']]<=tree['threshold'] else tree['right']
    return np.array(tree['point']),tree
