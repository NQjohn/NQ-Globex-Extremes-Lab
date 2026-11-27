"""Exact maximum-weight fixed rectangle on tick-aligned centers, stable tie breaks."""
import numpy as np

class RangeMaximum:
    def __init__(self,n):
        self.n=n;self.maximum=np.zeros(4*n);self.lazy=np.zeros(4*n);self.where=np.zeros(4*n,int)
        self.build(1,0,n)
    def build(self,node,lo,hi):
        self.where[node]=lo
        if hi-lo>1:
            mid=(lo+hi)//2;self.build(node*2,lo,mid);self.build(node*2+1,mid,hi)
    def add(self,left,right,value,node=1,lo=0,hi=None):
        if hi is None:hi=self.n
        if left>=hi or right<=lo:return
        if left<=lo and hi<=right:
            self.maximum[node]+=value;self.lazy[node]+=value;return
        mid=(lo+hi)//2
        self.add(left,right,value,node*2,lo,mid);self.add(left,right,value,node*2+1,mid,hi)
        self.maximum[node]=self.lazy[node]+max(self.maximum[node*2],self.maximum[node*2+1])
        child=node*2 if self.maximum[node*2]>=self.maximum[node*2+1]-1e-12 else node*2+1
        self.where[node]=self.where[child]
    def best(self,right=None):
        if right is None:return float(self.maximum[1]),int(self.where[1])
        def query(node,lo,hi,carry):
            if lo>=right:return -np.inf,self.n
            if hi<=right:return float(self.maximum[node]+carry),int(self.where[node])
            mid=(lo+hi)//2;carry+=self.lazy[node]
            a=query(node*2,lo,mid,carry);b=query(node*2+1,mid,hi,carry)
            return a if a[0]>=b[0]-1e-12 else b
        return query(1,0,self.n,0.)

def centers(values,epsilon,tick):
    return np.unique(np.r_[np.ceil((values-epsilon-1e-9)/tick)*tick,np.floor((values+epsilon+1e-9)/tick)*tick])

def maximum_rectangle(points,epsilon=20.,tick=.25,weights=None,enforce_order=False):
    p=np.asarray(points,float)
    if not len(p):raise ValueError('Empty scenario set')
    w=np.ones(len(p)) if weights is None else np.asarray(weights,float)
    if np.any(w<0) or not np.isfinite(p).all() or not np.isfinite(w).all():raise ValueError('Invalid scenarios')
    xs=centers(p[:,0],epsilon,tick);ys=centers(p[:,1],epsilon,tick)
    order=np.argsort(p[:,0],kind='stable');p=p[order];w=w[order]
    left=np.searchsorted(ys,p[:,1]-epsilon-1e-8,side='left');right=np.searchsorted(ys,p[:,1]+epsilon+1e-8,side='right')
    tree=RangeMaximum(len(ys));i=j=0;best=-1.;chosen=None
    for x in xs:
        while j<len(p) and p[j,0]<=x+epsilon+1e-8:
            tree.add(int(left[j]),int(right[j]),w[j]);j+=1
        while i<j and p[i,0]<x-epsilon-1e-8:
            tree.add(int(left[i]),int(right[i]),-w[i]);i+=1
        mass,k=tree.best(int(np.searchsorted(ys,x+1e-8,side='right')) if enforce_order else None)
        if mass>best+1e-10:best=mass;chosen=np.array([x,ys[k]])
    return chosen,float(best/w.sum()) if w.sum()>0 else 0.
