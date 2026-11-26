"""Explicit-parameter rational quadratic spline; synthetic feasibility only.

Durkan et al. arXiv:1906.04032v2. No learned parameters or market interface.
Outside supplied knots the map is linear with the boundary derivative.
Finite float64 arithmetic is validated, not interval-certified.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.special import ndtr, log_ndtr
from fractions import Fraction


class SplineArithmeticError(ArithmeticError):
    """Finite arithmetic could not represent the requested calculation."""


def narrow_normal_mass(lower,width):
    """Midpoint approximation only under a fixed Gaussian log-variation bound.

    In real arithmetic the integral / midpoint estimate is in [exp(-E),exp(E)],
    E=abs(mid)*width/2+width**2/8. This is not an IEEE interval enclosure.
    """
    if not math.isfinite(lower) or not math.isfinite(width) or width<=0:
        raise SplineArithmeticError('Finite positive normal width required')
    if width>1:raise SplineArithmeticError('Affine fallback Gaussian variation exceeds domain')
    midpoint=lower+width/2
    variation=abs(midpoint)*(width/2)+(width/2)**2/2
    if not math.isfinite(variation) or variation>1e-10:
        raise SplineArithmeticError('Affine fallback Gaussian variation exceeds domain')
    logmass=math.log(width)-.5*midpoint*midpoint-.5*math.log(2*math.pi)
    result=math.exp(logmass)
    if not math.isfinite(result) or not 0<=result<=1:
        raise SplineArithmeticError('Invalid affine fallback mass')
    return result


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

    def _affine_slope(self):
        s=self.spline;F=Fraction.from_float
        slope=F(s.derivatives[0])
        if any(F(d)!=slope for d in s.derivatives) or any(
            (F(b)-F(a))!=slope*(F(d)-F(c))
            for a,b,c,d in zip(s.y,s.y[1:],s.x,s.x[1:])):
            return None
        return slope

    def _affine_collapsed_mass(self,lower,upper):
        if not (0<lower<upper<math.inf):
            raise SplineArithmeticError('Unresolved endpoint probability outside affine fallback domain')
        slope=self._affine_slope()
        if slope is None:raise SplineArithmeticError('Unresolved probability requires exact globally affine spline')
        logwidth=math.log1p((upper-lower)/lower)
        width=logwidth/float(slope)
        return narrow_normal_mass(self._z(lower),width)

    def _z(self,value):
        value=float(value)
        if math.isnan(value) or value<0:raise ValueError('Severity must be nonnegative')
        if value==0:return -math.inf
        if value==math.inf:return math.inf
        slope=self._affine_slope()
        if slope is not None:
            F=Fraction.from_float
            exact=F(self.spline.x[0])+(F(math.log(value))-F(self.spline.y[0]))/slope
            try:result=float(exact)
            except OverflowError as exc:raise SplineArithmeticError('Affine inverse overflow') from exc
            if not math.isfinite(result):raise SplineArithmeticError('Affine inverse nonfinite')
            return result
        return self.spline.inverse(math.log(value))[0]

    def cdf(self,value):
        return float(ndtr(self._z(value)))

    def interval_mass(self,lower,upper):
        """Continuous P(lower<=Y<=upper); stable normal-tail differences."""
        lower=float(lower);upper=float(upper)
        if math.isnan(lower) or math.isnan(upper) or lower<0 or upper<lower:
            raise ValueError('Ordered nonnegative severity bounds required')
        if lower==upper:return 0.
        a=self._z(lower);b=self._z(upper)
        if a>b:raise ValueError('Ordered severity bounds required')
        if a==b:return self._affine_collapsed_mass(lower,upper)
        if a>=0:
            hi=float(log_ndtr(-a));lo=float(log_ndtr(-b))
        else:
            hi=float(log_ndtr(b));lo=float(log_ndtr(a))
        if hi==lo or (math.isfinite(hi) and math.isfinite(lo)
                      and hi-lo<=64*np.finfo(float).eps*max(1,abs(hi),abs(lo))):
            return self._affine_collapsed_mass(lower,upper)
        if hi==-math.inf:raise SplineArithmeticError('Unresolved normal tail probability')
        result=math.exp(hi)*(-math.expm1(lo-hi))
        if not math.isfinite(result) or not 0<=result<=1:
            raise SplineArithmeticError('Invalid interval probability')
        return result

    def log_density(self,value):
        value=float(value)
        if not math.isfinite(value) or value<=0:raise ValueError('Finite positive density argument required')
        slope=self._affine_slope()
        if slope is None:z,invlogjac=self.spline.inverse(math.log(value))
        else:z=self._z(value);invlogjac=-math.log(float(slope))
        result=-.5*z*z-.5*math.log(2*math.pi)+invlogjac-math.log(value)
        if not math.isfinite(result):raise SplineArithmeticError('Unrepresentable log density')
        return result

    def from_normal(self,z):
        z=float(z)
        if not math.isfinite(z):raise ValueError('Finite normal argument required')
        slope=self._affine_slope()
        if slope is None:transformed,_=self.spline.forward(z)
        else:
            F=Fraction.from_float
            exact=F(self.spline.y[0])+slope*(F(z)-F(self.spline.x[0]))
            try:transformed=float(exact)
            except OverflowError as exc:raise SplineArithmeticError('Affine forward overflow') from exc
        try:result=math.exp(transformed)
        except OverflowError as exc:raise SplineArithmeticError('Severity overflow') from exc
        if not math.isfinite(result) or result==0:raise SplineArithmeticError('Severity overflow/underflow')
        return result
