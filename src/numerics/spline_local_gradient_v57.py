"""Supplied-parameter real log likelihood and row-local analytic gradient.

Synthetic numerical prototype only. No network, optimizer or parameter updates.
Frozen scalar R2 is an immutable real-primal reference, not differentiated code.
"""
from dataclasses import dataclass
import math
import numpy as np
from src.numerics.positive_spline_v57r2 import RationalQuadraticSpline,PositiveSeverity,_root

EPS=np.finfo(float).eps


class BatchDomainError(ArithmeticError):
    def __init__(self,reason,rows=()):
        self.reason=reason;self.rows=tuple(int(v) for v in rows)
        super().__init__(reason+'; rows='+repr(self.rows))


def reject(mask,reason,rows=None):
    bad=np.flatnonzero(mask)
    if len(bad):raise BatchDomainError(reason,bad if rows is None else np.asarray(rows)[bad])


@dataclass(frozen=True)
class BatchResult:
    log_density:np.ndarray
    gradient:np.ndarray
    parameter_order:tuple
    routes:tuple
    evidence_level:str='SYNTHETIC_ANALYTIC_GRADIENT_FP_CHECKED_NOT_CERTIFIED'


@dataclass
class _Jet:
    value:np.ndarray
    jac:np.ndarray

    def other(self,value):
        if isinstance(value,_Jet):return value
        return _Jet(np.broadcast_to(value,self.value.shape),np.zeros_like(self.jac))
    def __add__(self,other):
        other=self.other(other);return _Jet(self.value+other.value,self.jac+other.jac)
    __radd__=__add__
    def __neg__(self):return _Jet(-self.value,-self.jac)
    def __sub__(self,other):return self+-self.other(other)
    def __rsub__(self,other):return self.other(other)+-self
    def __mul__(self,other):
        other=self.other(other)
        return _Jet(self.value*other.value,self.jac*other.value[:,None]+other.jac*self.value[:,None])
    __rmul__=__mul__
    def __truediv__(self,other):
        other=self.other(other)
        return _Jet(self.value/other.value,(self.jac-other.jac*(self.value/other.value)[:,None])/other.value[:,None])
    def log(self):return _Jet(np.log(self.value),self.jac/self.value[:,None])


def _array(value,ndim,name):
    raw=np.asarray(value)
    if raw.ndim!=ndim or raw.dtype.kind not in 'fiu':raise BatchDomainError('Real numeric '+name+' schema required')
    return np.array(raw,dtype=float,copy=True)


def log_density_gradient(severity,x,y,derivatives):
    """Return independent row gradients w.r.t. x[0:M],y[0:M],d[0:M].

    All inputs have explicit observation axes. A single unresolved observation
    rejects the entire call; no partial gradients or observation reduction.
    """
    v=_array(severity,1,'severity');x=_array(x,2,'x');y=_array(y,2,'y');d=_array(derivatives,2,'derivatives')
    n=len(v)
    if not n or x.shape!=y.shape or x.shape!=d.shape or x.shape[0]!=n or x.shape[1]<2:
        raise BatchDomainError('Explicit matching N-by-M parameters required')
    m=x.shape[1];D=3*m
    reject(~np.isfinite(v)|(v<=0),'Finite positive severity required')
    reject(np.any(~np.isfinite(x)|~np.isfinite(y)|~np.isfinite(d),axis=1),'Nonfinite parameters')
    reject(np.any((np.abs(x)>=1e6)|(np.abs(y)>=1e6),axis=1),'Knot magnitude outside numerical domain')
    w=np.diff(x,axis=1);h=np.diff(y,axis=1)
    reject(np.any((w<=1e-6)|(w>=1e6)|(h<=1e-6)|(h>=1e6),axis=1),'Width/height outside numerical domain')
    reject(np.any((d<=1e-6)|(d>=1e6),axis=1),'Derivative outside numerical domain')
    slope=h/w
    reject(np.any((slope<=1e-6)|(slope>=1e6),axis=1),'Secant outside numerical domain')
    query=np.array([math.log(t) for t in v])
    margin=128*EPS*np.maximum(1.,np.maximum(np.abs(query),np.max(np.abs(y),axis=1)))
    reject(np.any(np.abs(query[:,None]-y)<=margin[:,None],axis=1),'Moving knot/tail boundary unresolved')
    z=np.empty(n);reference=np.empty(n);indices=np.empty(n,dtype=int);routes=[]
    for row in range(n):
        try:
            spline=RationalQuadraticSpline(tuple(x[row]),tuple(y[row]),tuple(d[row]))
            z[row]=spline.inverse(query[row])[0]
            reference[row]=PositiveSeverity(spline).log_density(v[row])
        except (ArithmeticError,ValueError,OverflowError) as exc:
            raise BatchDomainError('Frozen scalar primal rejected: '+str(exc),(row,)) from exc
        indices[row]=np.searchsorted(y[row],query[row],side='right')-1
        if query[row]<y[row,0]:routes.append('left_tail')
        elif query[row]>y[row,-1]:routes.append('right_tail')
        else:
            k=indices[row];width=x[row,k+1]-x[row,k]
            routes.append('interior_right' if (x[row,k+1]-z[row])/width<(z[row]-x[row,k])/width else 'interior_left')
    reject(~np.isfinite(z)|(np.abs(z)>=1e6),'Inverse coordinate outside numerical domain')
    values=np.empty(n);gradient=np.empty((n,D))
    def param(rows,table,column,offset):
        vals=table[rows,column];jac=np.zeros((len(rows),D));jac[np.arange(len(rows)),column+offset]=1.
        return _Jet(vals,jac)
    try:
        with np.errstate(over='raise',under='raise',invalid='raise',divide='raise'):
            for route in ('left_tail','right_tail','interior_left','interior_right'):
                rows=np.flatnonzero(np.array(routes)==route)
                if not len(rows):continue
                if route.endswith('tail'):
                    column=np.full(len(rows),0 if route=='left_tail' else m-1,dtype=int)
                    X=param(rows,x,column,0);Y=param(rows,y,column,m);der=param(rows,d,column,2*m)
                    q=_Jet(query[rows],np.zeros((len(rows),D)))
                    Z=X+(q-Y)/der;logder=der.log()
                else:
                    k=indices[rows];X0=param(rows,x,k,0);X1=param(rows,x,k+1,0)
                    Y0=param(rows,y,k,m);Y1=param(rows,y,k+1,m)
                    d0=param(rows,d,k,2*m);d1=param(rows,d,k+1,2*m)
                    W=X1-X0;H=Y1-Y0;delta=H/W
                    q=_Jet(query[rows],np.zeros((len(rows),D)))
                    right=route=='interior_right'
                    V=Y1-q if right else q-Y0
                    left,rightd=(d1,d0) if right else (d0,d1)
                    S=left+rightd-2*delta
                    A=V*S+H*(delta-left);B=H*left-V*S;C=-delta*V
                    # Do not recover a tiny local distance by subtracting the
                    # reconstructed global inverse from its knot anchor.
                    coefficient_scale=np.maximum(np.abs(A.value),np.maximum(np.abs(B.value),np.abs(C.value)))
                    reject(coefficient_scale<=0,'Degenerate local inverse polynomial',rows)
                    roots=[]
                    for j,row in enumerate(rows):
                        try:roots.append(_root(A.value[j]/coefficient_scale[j],B.value[j]/coefficient_scale[j],C.value[j]/coefficient_scale[j]))
                        except ArithmeticError as exc:raise BatchDomainError('Local real root unresolved',(row,)) from exc
                    u=np.array(roots)
                    reject((u<=0)|(u>=1),'Interior root unresolved',rows)
                    denominator=2*A.value*u+B.value
                    scale=np.maximum(np.abs(2*A.value*u),np.maximum(np.abs(B.value),np.finfo(float).tiny))
                    reject(np.abs(denominator)<=1e-10*scale,'Implicit root conditioning unresolved',rows)
                    residual=np.abs((A.value*u+B.value)*u+C.value)
                    bound=128*EPS*(np.abs(A.value*u*u)+np.abs(B.value*u)+np.abs(C.value))
                    reject(residual>bound,'Implicit polynomial residual unresolved',rows)
                    du=-(A.jac*(u*u)[:,None]+B.jac*u[:,None]+C.jac)/denominator[:,None]
                    U=_Jet(u,du)
                    Z=X1-U*W if right else X0+U*W
                    one=1-U
                    den=delta+S*U*one
                    numerator=rightd*U*U+2*delta*U*one+left*one*one
                    logder=2*delta.log()+numerator.log()-2*den.log()
                ll=-.5*Z*Z-.5*math.log(2*math.pi)-logder-query[rows]
                values[rows]=ll.value;gradient[rows]=ll.jac
    except FloatingPointError as exc:
        raise BatchDomainError('Unrepresentable gradient arithmetic') from exc
    reject(~np.isfinite(values)|np.any(~np.isfinite(gradient),axis=1),'Nonfinite local gradient')
    reject(np.any(np.abs(gradient)>=1e12,axis=1),'Local gradient outside numerical domain')
    reject(np.abs(values-reference)>512*EPS*(1+np.abs(reference)),'Frozen scalar log-density parity unresolved')
    values.setflags(write=False);gradient.setflags(write=False)
    names=tuple(prefix+str(k) for prefix in ('x','y','d') for k in range(m))
    return BatchResult(values,gradient,names,tuple(routes))
