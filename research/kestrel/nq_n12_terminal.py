"""Terminal labels only from a unique complete active-calendar source grid."""
import numpy as np

def terminal_label(bars,expected,contract,D,P0):
    a=np.asarray(bars,float);expected=np.asarray(expected,float)
    if contract is None or not len(expected) or not np.isfinite(D) or D<=0:return None
    b=a[(a[:,5]==contract)&np.isin(a[:,0],expected)];b=b[np.argsort(b[:,0],kind='stable')]
    if len(b)!=len(expected) or not np.array_equal(b[:,0],expected):return None
    if not np.all(b[:,4]==b[:,0]+300) or not np.isfinite(b).all():return None
    assert b[-1,0]==expected[-1] and b[-1,4]==expected[-1]+300
    adj=np.diff(b[:,0])==300
    return dict(Y=float((b[-1,1]-P0)/D),Q=float(np.sum(np.diff(b[:,1])[adj]**2)/D**2),
        close=float(b[-1,1]),end=float(b[-1,4]),expected_slots=len(expected),adjacent_pairs=int(adj.sum()))
