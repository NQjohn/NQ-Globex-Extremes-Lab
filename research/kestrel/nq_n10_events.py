"""Causal close-observed event strings; no intrabar path reconstruction."""
import hashlib
import numpy as np

def events(bars,pub,start,contract,scale):
    a=np.asarray(bars,float);empty=dict(available=False,reason='incomplete',sequence=[],event_count=0,events=[])
    if contract is None or not np.isfinite(scale) or scale<=0:return empty
    b=a[(a[:,0]>=max(start,pub-21600))&(a[:,0]<pub)&(a[:,2]<=pub)&(a[:,3]==contract)]
    b=b[np.argsort(b[:,0],kind='stable')]
    if len(b)!=72 or not np.array_equal(b[:,0],np.arange(pub-21600,pub,300)) or not np.all(b[:,2]==b[:,0]+300):return empty
    if not np.isfinite(b).all():return empty
    ref=b[0,1];ev=[]
    for t,close,available,cid in b[1:]:
        if abs(close-ref)>=scale/20-1e-10:
            ev.append(dict(sign=1 if close>ref else -1,available_at=float(available),close=float(close)))
            ref=close
    return dict(available=len(ev)>=4,reason='available' if len(ev)>=4 else 'fewer4events',
        sequence=[e['sign'] for e in ev[-12:]],event_count=len(ev),events=ev,max_source_available_at=float(b[:,2].max()))

def placebo(sequence,day):
    seed=int.from_bytes(hashlib.sha256(('271828|'+day).encode()).digest()[:8],'big')
    return np.random.default_rng(seed).permutation(sequence).tolist()

def distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):row.append(min(row[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=row
    return prev[-1]

def weights(current,bank,kind):
    n=len(bank);w=np.full(n,1/n);eligible=[i for i,b in enumerate(bank) if b['context']['available']]
    if not current['available'] or len(eligible)<60:return w,False
    query=current['sequence'] if kind=='event' else current['placebo']
    kernel=np.array([np.exp(-distance(query,bank[i]['context']['sequence'] if kind=='event' else bank[i]['context']['placebo'])/2) for i in eligible])
    w*=.5;w[eligible]+=.5*kernel/kernel.sum()
    assert np.isfinite(w).all() and np.all(w>0) and abs(w.sum()-1)<1e-12
    return w,True
