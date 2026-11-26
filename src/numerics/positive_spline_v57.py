"""Explicit-parameter rational quadratic spline; synthetic feasibility only.

Durkan et al. arXiv:1906.04032v2. No learned parameters or market interface.
Outside supplied knots the map is linear with the boundary derivative.
Finite float64 arithmetic is validated, not interval-certified.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.special import ndtr, log_ndtr


class SplineArithmeticError(ArithmeticError):
    """Finite arithmetic could not represent the requested calculation."""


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
                if inverse:
                    v=value-self.y[k];s=d0+d1-2*delta
                    a=v*s+height*(delta-d0);b=height*d0-v*s;c=-delta*v
                    disc=b*b-4*a*c
                    if not math.isfinite(disc) or disc<0:raise SplineArithmeticError('Invalid inverse discriminant')
                    denominator=-b-math.sqrt(disc)
                    if denominator==0:raise SplineArithmeticError('Singular inverse root')
                    t=2*c/denominator
                else:t=(value-self.x[k])/width
                if not 0<=t<=1:raise SplineArithmeticError('Inverse outside knot bin')
                denominator=delta+(d0+d1-2*delta)*t*(1-t)
                deriv=delta*delta*(d1*t*t+2*delta*t*(1-t)+d0*(1-t)**2)/(denominator*denominator)
                if deriv<=0 or not math.isfinite(deriv):raise SplineArithmeticError('Invalid derivative')
                logjac=math.log(deriv)
                if inverse:result=self.x[k]+t*width;logjac=-logjac
                else:result=self.y[k]+height*(delta*t*t+d0*t*(1-t))/denominator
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
        a=self._z(lower);b=self._z(upper)
        if a>b:raise ValueError('Ordered severity bounds required')
        if a==b:return 0.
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
