"""Explicit-parameter rational quadratic spline; synthetic feasibility only.

Durkan et al. arXiv:1906.04032v2. No learned parameters or market interface.
Outside supplied knots the map is linear with the boundary derivative.
Finite float64 arithmetic is validated, not interval-certified.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.special import ndtr, log_ndtr
from scipy.integrate import quad


class SplineArithmeticError(ArithmeticError):
    """Finite arithmetic could not represent the requested calculation."""


def _root(a,b,c):
    if a==0:
        if b==0:raise SplineArithmeticError('Degenerate inverse')
        return -c/b
    disc=b*b-4*a*c
    if not math.isfinite(disc) or disc<0:raise SplineArithmeticError('Invalid discriminant')
    q=-.5*(b+math.copysign(math.sqrt(disc),b))
    candidates=[q/a]
    if q!=0:candidates.append(c/q)
    roots=[r for r in candidates if math.isfinite(r) and 0<=r<=1]
    if len(roots)!=1:raise SplineArithmeticError('Ambiguous/unrepresentable inverse root')
    return roots[0]


@dataclass(frozen=True)
class RationalQuadraticSpline:
    x: tuple
    y: tuple
    derivatives: tuple

    def __post_init__(self):
        arrays=[]
        for value in (self.x,self.y,self.derivatives):
            a=np.asarray(value,dtype=float)
            if a.ndim!=1 or len(a)<2 or not np.isfinite(a).all():
                raise ValueError('Finite one-dimensional knot arrays required')
            arrays.append(a)
        x,y,d=arrays
        if len(x)!=len(y) or len(x)!=len(d) or np.any(np.diff(x)<=0) or np.any(np.diff(y)<=0) or np.any(d<=0):
            raise ValueError('Strictly increasing knots and positive derivatives required')
        if not np.isfinite(np.diff(x)).all() or not np.isfinite(np.diff(y)).all():
            raise ValueError('Unrepresentable knot spans')
        for name,a in zip(('x','y','derivatives'),arrays):
            object.__setattr__(self,name,tuple(float(v) for v in a))

    def _evaluate(self,value,inverse):
        value=float(value)
        if not math.isfinite(value):raise ValueError('Finite spline argument required')
        src=self.y if inverse else self.x
        dst=self.x if inverse else self.y
        d=self.derivatives
        try:
            if value<=src[0] or value>=src[-1]:
                k=0 if value<=src[0] else -1
                slope=1/d[k] if inverse else d[k]
                result=dst[k]+(value-src[k])*slope
                logjac=math.log(slope)
            else:
                k=int(np.searchsorted(src,value,side='right')-1)
                width=self.x[k+1]-self.x[k];height=self.y[k+1]-self.y[k]
                delta=height/width;d0=d[k];d1=d[k+1]
                scale=max(delta,d0,d1)
                if not math.isfinite(scale) or min(delta,d0,d1)<=0:raise SplineArithmeticError('Unrepresentable segment scale')
                s=delta/scale;p=d0/scale;q=d1/scale
                if min(s,p,q)<=0:raise SplineArithmeticError('Segment scale underflow')
                if inverse:
                    f=(value-self.y[k])/height;g=(self.y[k+1]-value)/height
                    v=p+q-2*s
                    solutions=[]
                    for reflected,fraction,dl,dr in ((False,f,p,q),(True,g,q,p)):
                        try:
                            root=_root(fraction*v+s-dl,dl-fraction*v,-s*fraction)
                            solutions.append((root,reflected))
                        except SplineArithmeticError:
                            pass  # The opposite coordinate can retain a tiny distance.
                    if not solutions:raise SplineArithmeticError('Both inverse coordinates unrepresentable')
                    u,right=min(solutions)
                else:
                    t=(value-self.x[k])/width;r=(self.x[k+1]-value)/width
                    right=r<t;u=r if right else t
                if not 0<=u<=1:raise SplineArithmeticError('Inverse outside knot bin')
                left,rightd=(q,p) if right else (p,q)
                den=s+(left+rightd-2*s)*u*(1-u)
                numerator=rightd*u*u+2*s*u*(1-u)+left*(1-u)**2
                if min(den,numerator)<=0:raise SplineArithmeticError('Unrepresentable segment')
                logjac=math.log(scale)+2*math.log(s)+math.log(numerator)-2*math.log(den)
                if inverse:
                    result=self.x[k+1]-u*width if right else self.x[k]+u*width
                    if value not in (self.y[k],self.y[k+1]):
                        if not self.x[k]<result<self.x[k+1]:raise SplineArithmeticError('Interior inverse collapsed to boundary')
                    check,forwardlog=self.forward(result)
                    residual=abs(check-value)
                    tolerance=64*np.finfo(float).eps*max(abs(value),abs(self.y[k]),abs(self.y[k+1]),height)
                    uncertainty=math.ulp(value)*math.exp(-forwardlog)
                    location_budget=128*np.finfo(float).eps*max(abs(result),width)
                    if residual>tolerance or uncertainty>location_budget:
                        raise SplineArithmeticError('Inverse residual/conditioning guard')
                    logjac=-forwardlog
                else:
                    fraction=(s*u*u+left*u*(1-u))/den
                    result=self.y[k+1]-height*fraction if right else self.y[k]+height*fraction
            if not math.isfinite(result) or not math.isfinite(logjac):raise SplineArithmeticError('Nonfinite spline result')
            return result,logjac
        except (OverflowError,ZeroDivisionError) as exc:
            raise SplineArithmeticError('Unrepresentable spline arithmetic') from exc

    def forward(self,value):
        """Return transformed scalar and log(dy/dx)."""
        return self._evaluate(value,False)

    def inverse(self,value):
        """Return original scalar and log(dx/dy)."""
        return self._evaluate(value,True)


@dataclass(frozen=True)
class PositiveSeverity:
    """Z~N(0,1), log(Y)=spline(Z); no atom at zero."""
    spline: RationalQuadraticSpline

    def _z(self,value):
        value=float(value)
        if math.isnan(value) or value<0:raise ValueError('Severity must be nonnegative')
        if value==0:return -math.inf
        if value==math.inf:return math.inf
        return self.spline.inverse(math.log(value))[0]

    def cdf(self,value):
        return float(ndtr(self._z(value)))

    def interval_mass(self,lower,upper):
        """Continuous P(lower<=Y<=upper); stable normal-tail differences."""
        lower=float(lower);upper=float(upper)
        if math.isnan(lower) or math.isnan(upper) or lower<0 or upper<lower:
            raise ValueError('Ordered nonnegative severity bounds required')
        if lower==upper:return 0.
        if lower>0 and math.isfinite(upper) and (upper-lower)/lower<=1e-6:
            width=upper-lower;logwidth=math.log(width)
            def integrand(u):
                exponent=logwidth+self.log_density(lower+u*width)
                return math.exp(exponent)
            output=quad(integrand,0,1,epsabs=0,epsrel=2e-12,limit=100,full_output=1)
            if len(output)!=3:raise SplineArithmeticError('Narrow interval quadrature did not converge')
            result,error,_=output
            if not math.isfinite(result) or not math.isfinite(error) or not 0<=result<=1 or error>max(1e-10*result,np.nextafter(0.,1.)):
                raise SplineArithmeticError('Narrow interval quadrature failed')
            return result
        a=self._z(lower);b=self._z(upper)
        if a>b:raise ValueError('Ordered severity bounds required')
        if a==b:raise SplineArithmeticError('Nonempty interval transformed endpoints collapsed')
        if a>=0:
            hi=float(log_ndtr(-a));lo=float(log_ndtr(-b))
        else:
            hi=float(log_ndtr(b));lo=float(log_ndtr(a))
        if hi==-math.inf:return 0.  # Both endpoints beyond representable tail mass.
        result=math.exp(hi)*(-math.expm1(lo-hi))
        if not math.isfinite(result) or not 0<=result<=1:
            raise SplineArithmeticError('Invalid interval probability')
        return result

    def log_density(self,value):
        value=float(value)
        if not math.isfinite(value) or value<=0:raise ValueError('Finite positive density argument required')
        z,invlogjac=self.spline.inverse(math.log(value))
        result=-.5*z*z-.5*math.log(2*math.pi)+invlogjac-math.log(value)
        if not math.isfinite(result):raise SplineArithmeticError('Unrepresentable log density')
        return result

    def from_normal(self,z):
        transformed,_=self.spline.forward(z)
        try:result=math.exp(transformed)
        except OverflowError as exc:raise SplineArithmeticError('Severity overflow') from exc
        if not math.isfinite(result) or result==0:raise SplineArithmeticError('Severity overflow/underflow')
        return result
