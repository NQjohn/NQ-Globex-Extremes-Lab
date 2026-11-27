"""Pure endpoint posterior and finite-grid conditional bridge simulator."""
import hashlib
import numpy as np

def prefix(bars,pub,start,contract,scale):
    if contract is None or not np.isfinite(scale) or scale<=0:return None
    a=np.asarray(bars,float)
    b=a[(a[:,0]>=max(start,pub-21600))&(a[:,0]<pub)&(a[:,4]<=pub)&(a[:,5]==contract)]
    b=b[np.argsort(b[:,0],kind='stable')]
    if len(b)!=72 or not np.array_equal(b[:,0],np.arange(pub-21600,pub,300)) or not np.all(b[:,4]==b[:,0]+300):return None
    if not np.isfinite(b).all():return None
    return dict(P0=float(b[0,1]),P=float(b[-1,1]),past=[float(b[:,2].max()),float(b[:,3].min())],
        prefix_steps=71,max_source_available_at=float(b[:,4].max()))

def posterior(y,d,f,sigma2):
    assert 0<f<1 and sigma2>0
    log=-((d-f*np.asarray(y))**2)/(2*sigma2*f*(1-f));w=np.exp(np.maximum(log-log.max(),-700));return w/w.sum()

def bridges(day,y,P0,P,D,sigma2,f,steps):
    assert steps>0 and 0<f<1 and sigma2>0
    seed=int.from_bytes(hashlib.sha256(('58012|'+day).encode()).digest()[:8],'big')
    rng=np.random.default_rng(seed);W=np.cumsum(rng.standard_normal((len(y),steps))/np.sqrt(steps),axis=1)
    u=np.arange(1,steps+1)/steps;B=W-u*W[:,-1,None]
    terminal=P0+D*np.asarray(y)
    paths=P+u*(terminal[:,None]-P)+D*np.sqrt(sigma2*(1-f))*B
    np.testing.assert_allclose(paths[:,-1],terminal,rtol=0,atol=1e-9)
    return paths
