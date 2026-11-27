"""Frozen NQ-only rejection / contemporaneous ES non-confirmation contrast."""
from copy import deepcopy
import numpy as np
import pandas as pd


def valid(row,t):
    return bool(np.isfinite(row).all() and row[0]==t and row[6]==t+60 and row[5]>=0 and row[4]>0 and row[2]>=max(row[1],row[4]) and row[3]<=min(row[1],row[4]) and row[2]>=row[3])


def replay(nq,es,expected,end):
    assert len(nq)==len(es)==len(expected) and np.all(np.diff(expected)>0)
    out={m:{} for m in ['B','D']};candidates=[];broken=False;nh=nl=eh=el=None
    for t,n,e in zip(expected,nq,es):
        pub=float(t+60);ny=pd.Timestamp(pub,unit='s',tz='UTC').tz_convert('America/New_York');minute=ny.hour*60+ny.minute
        if minute>720 and ny.date()==pd.Timestamp(end,unit='s',tz='UTC').tz_convert('America/New_York').date():break
        if pub>end-1800:break
        if not(valid(n,t) and valid(e,t)):broken=True
        if broken:continue
        if nh is not None and 600<=minute<=720:
            for side,setup,div in [
                ('H',n[2]>=nh+.25 and n[4]<n[1] and n[2]-n[4]<=10,e[2]<=eh-.25),
                ('L',n[3]<=nl-.25 and n[4]>n[1] and n[4]-n[3]<=10,e[3]>=el+.25)]:
                if not setup:continue
                close=float(n[4]);assert close*4==round(close*4)
                prefix_range=float(max(nh,n[2])-min(nl,n[3]))
                c=dict(side=side,emitted_at=pub,center=close,current_close=close,divergence=bool(div),NQ_prefix_range=prefix_range,latest_NQ_available=pub,latest_ES_available=pub)
                candidates.append(deepcopy(c))
                for method in out:
                    if side not in out[method] and (method=='B' or div):out[method][side]=deepcopy(c)
        nh=float(n[2]) if nh is None else max(nh,float(n[2]));nl=float(n[3]) if nl is None else min(nl,float(n[3]));eh=float(e[2]) if eh is None else max(eh,float(e[2]));el=float(e[3]) if el is None else min(el,float(e[3]))
        assert all(len(s)<=2 for s in out.values())
    return out,candidates,dict(common_prefix_broken=broken)
