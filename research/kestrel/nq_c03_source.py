"""Globex-anchored closed H1/H4 levels; choose calendar bucket before quality."""
from bisect import bisect_right
import numpy as np
from . import nq_n01 as core

class ReferenceIndex:
    def __init__(self,array,calendar):
        if len(array)>1 and np.any(np.diff(array[:,0])<0):raise ValueError('Source must be chronologically sorted')
        ordered=array[np.lexsort((array[:,1],array[:,0]))][:,:2]
        if len(ordered)>1 and np.any(np.all(ordered[1:]==ordered[:-1],axis=1)):raise ValueError('Duplicate source timestamp/contract')
        if np.any(array[:,7]<array[:,0]+300):raise ValueError('Source field available before bar end')
        self.bycontract={int(cid):array[array[:,1]==cid] for cid in np.unique(array[:,1])};self.definitions={1:[],4:[]};self.cache={}
        for day,z in calendar.groupby('session',sort=True):
            spans=[(float(r.s),float(r.e)) for r in z.itertuples()];start=min(s for s,e in spans)
            for h in [1,4]:
                for k in range(24//h):
                    left=start+k*h*3600;right=left+h*3600;active=[(max(left,s),min(right,e)) for s,e in spans if max(left,s)<min(right,e)]
                    if active:self.definitions[h].append(dict(day=day,left=left,right=right,active=active,verified=bool(z.verified.all()),bucket=f'{day}/{h}/{k}'))
        self.ends={h:[r['right'] for r in self.definitions[h]] for h in [1,4]}

    def selected(self,h,t):
        i=bisect_right(self.ends[h],t)-1
        return self.definitions[h][i] if i>=0 else None

    def get(self,h,t,contract):
        i=bisect_right(self.ends[h],t)-1
        if i<0 or contract is None:return None
        key=(h,i,int(contract))
        if key in self.cache:return self.cache[key]
        d=self.definitions[h][i];result=None;a=self.bycontract.get(int(contract))
        if d['verified'] and a is not None:
            parts=[a[np.searchsorted(a[:,0],s):np.searchsorted(a[:,0],e)] for s,e in d['active']];b=np.concatenate(parts);expected=np.concatenate([np.arange(s,e,300) for s,e in d['active']])
            if len(b)==len(expected) and np.array_equal(b[:,0],expected) and np.isfinite(b).all() and np.all(b[:,7]<=d['right']) and np.all(b[:,3]>=np.maximum(b[:,2],b[:,5])) and np.all(b[:,4]<=np.minimum(b[:,2],b[:,5])):
                result=dict(bucket=d['bucket'],high=float(b[:,3].max()),low=float(b[:,4].min()),available_at=d['right'],max_source_available_at=float(b[:,7].max()),active_minutes=len(b)*5,clock_hours=h)
        self.cache[key]=result;return result
