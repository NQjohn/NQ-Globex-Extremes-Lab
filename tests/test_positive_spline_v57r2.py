"""Invented scalars only; independent derivative and quadrature checks."""
import math
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.optimize import brentq
from decimal import Decimal,localcontext
from src.numerics.positive_spline_v57r2 import RationalQuadraticSpline,PositiveSeverity,SplineArithmeticError,narrow_normal_mass


def spline():return RationalQuadraticSpline((-3.,-1.,.5,3.),(-4.,-.2,1.,2.),(.7,2.,.4,1.3))


def test_monotone_inverse_log_jacobian_and_knots():
    s=spline();xs=np.unique(np.r_[np.linspace(-8,8,501),s.x]);ys=[]
    for x in xs:
        y,j=s.forward(x);back,k=s.inverse(y)
        assert back==pytest.approx(x,abs=3e-14)
        assert j+k==pytest.approx(0,abs=5e-14)
        ys.append(y)
    assert np.all(np.diff(ys)>0)
    for x,y in zip(s.x,s.y):assert s.forward(x)[0]==pytest.approx(y)


@pytest.mark.parametrize('x',[-7.,-2.,-.7,.2,1.,4.])
def test_derivative_independent_finite_difference(x):
    s=spline();h=1e-6
    diff=(s.forward(x+h)[0]-s.forward(x-h)[0])/(2*h)
    assert math.exp(s.forward(x)[1])==pytest.approx(diff,rel=2e-8)


def test_linear_tails_boundary_derivatives():
    s=spline()
    for x,k in [(-10.,0),(10.,-1)]:
        y,j=s.forward(x)
        assert y==pytest.approx(s.y[k]+(x-s.x[k])*s.derivatives[k])
        assert math.exp(j)==pytest.approx(s.derivatives[k])
    for k in [0,-1]:assert math.exp(s.forward(s.x[k])[1])==pytest.approx(s.derivatives[k])


def test_positive_cdf_mass_and_independent_log_coordinate_quadrature():
    law=PositiveSeverity(spline())
    assert law.cdf(0)==0 and law.cdf(math.inf)==1
    assert law.interval_mass(0,math.inf)==1
    assert law.interval_mass(2,2)==0
    for lo,hi in [(0,.2),(.2,1),(1,10),(10,math.inf)]:
        # Integrate density * exp(t), in log-severity coordinates.
        lower=-40 if lo==0 else math.log(lo);upper=40 if hi==math.inf else math.log(hi)
        answer,error=quad(lambda t:math.exp(law.log_density(math.exp(t))+t),lower,upper,
                          epsabs=1e-10,points=[p for p in law.spline.y if lower<p<upper],limit=300)
        assert abs(answer-law.interval_mass(lo,hi))<=max(2e-9,5*error)


def test_identity_log_normal_and_stable_far_tail():
    law=PositiveSeverity(RationalQuadraticSpline((-1,1),(-1,1),(1,1)))
    for z in [-10,-2,0,2,10]:
        y=law.from_normal(z)
        assert law.cdf(y)==pytest.approx(ndtr(z))
    assert law.cdf(math.exp(10))==1
    assert law.interval_mass(math.exp(10),math.exp(10.01))>0
    assert law.interval_mass(0,math.exp(-10))>0


@pytest.mark.parametrize('x,y,d',[([0,0],[0,1],[1,1]),([0,1],[0,0],[1,1]),
 ([0,1],[0,1],[0,1]),([0,1],[0,1],[1]),([0,math.inf],[0,1],[1,1]),([[0,1]],[0,1],[1,1])])
def test_schema_rejects_invalid_parameters(x,y,d):
    with pytest.raises(ValueError):RationalQuadraticSpline(x,y,d)


def test_arguments_overflow_and_no_silent_zero_clipping():
    law=PositiveSeverity(spline())
    for value in [math.nan,-1]:
        with pytest.raises(ValueError):law.cdf(value)
    with pytest.raises(ValueError):law.interval_mass(2,1)
    for value in [0,math.inf,math.nan]:
        with pytest.raises(ValueError):law.log_density(value)
    for z in [-2000,2000]:
        with pytest.raises(SplineArithmeticError):law.from_normal(z)
    with pytest.raises(ValueError):law.spline.forward(math.inf)


def test_input_arrays_are_copied_to_immutable_tuples():
    x=np.array([-1.,1.]);s=RationalQuadraticSpline(x,x.copy(),[1,1]);x[0]=-9
    assert s.x==(-1.,1.)


@pytest.mark.parametrize('m',[1e8,1e12])
def test_review_cancellation_reproducer_against_decimal_and_brent(m):
    s=RationalQuadraticSpline((-1,0,1),(-1,0,1),(1,m,1))
    x,j=s.inverse(-.5)
    with localcontext() as ctx:
        ctx.prec=90;M=Decimal.from_float(m)
        # Independent first-bin polynomial in x=t-1: (M-1)x²+(M+1)x+1=0.
        b=M+1;a=M-1
        expected=-Decimal(2)/(b+(b*b-4*a).sqrt())
        u=-expected;d0=M;d1=Decimal(1);sec=Decimal(1)
        den=sec+(d0+d1-2*sec)*u*(1-u)
        derivative=(d1*u*u+2*sec*u*(1-u)+d0*(1-u)**2)/(den*den)
    assert x==pytest.approx(float(expected),rel=3e-15,abs=0)
    assert math.exp(-j)==pytest.approx(float(derivative),rel=8e-15)
    assert s.forward(x)[0]==pytest.approx(-.5,abs=2e-15)
    independent=brentq(lambda v:s.forward(v)[0]+.5,-1,0,xtol=5e-324,rtol=1e-15)
    assert x==pytest.approx(independent,rel=3e-15,abs=0)


@pytest.mark.parametrize('lo',[3.,1e10])
def test_adjacent_original_bounds_mass_not_lost_and_reverse_rejected(lo):
    law=PositiveSeverity(RationalQuadraticSpline((-1,1),(-1,1),(1,1)))
    hi=math.nextafter(lo,math.inf)
    assert math.log(lo)==math.log(hi)
    with localcontext() as ctx:
        ctx.prec=90;a=Decimal.from_float(lo);b=Decimal.from_float(hi)
        midpoint=(a+b)/2;t=midpoint.ln()
        # Independent high-precision midpoint integral; relative curvature
        # error is O(((hi-lo)/lo)^2) for these particular adjacent fixtures.
        pi=Decimal('3.141592653589793238462643383279502884197169399375105820974944592307816406286')
        expected=(b-a)*(-t*t/2).exp()/(midpoint*(2*pi).sqrt())
    assert law.interval_mass(lo,hi)==pytest.approx(float(expected),rel=2e-13,abs=0)
    with pytest.raises(ValueError):law.interval_mass(hi,lo)


def test_forward_brent_normal_quadrature_oracle():
    s=spline();law=PositiveSeverity(s)
    for lo,hi in [(.1,.8),(.8,3),(3,100)]:
        a=brentq(lambda z:s.forward(z)[0]-math.log(lo),-20,20,xtol=1e-14)
        b=brentq(lambda z:s.forward(z)[0]-math.log(hi),-20,20,xtol=1e-14)
        oracle,error=quad(lambda z:math.exp(-z*z/2)/math.sqrt(2*math.pi),a,b,epsabs=1e-13)
        assert abs(law.interval_mass(lo,hi)-oracle)<=max(1e-12,4*error)


def test_unrepresentable_interior_fails_explicitly():
    s=RationalQuadraticSpline((1e16,1e16+2),(0,1),(1,1))
    with pytest.raises(SplineArithmeticError,match='collapsed|conditioning'):s.inverse(.5)


def test_flat_endpoint_conditioning_fails_instead_of_claiming_accuracy():
    s=RationalQuadraticSpline((-1,1),(-1,1),(1e-20,1e-20))
    with pytest.raises(SplineArithmeticError,match='conditioning'):
        s.inverse(math.nextafter(-1.,0.))


@pytest.mark.parametrize('derivative',[1e8,1e12])
def test_large_internal_derivative_both_sides_and_near_boundaries(derivative):
    s=RationalQuadraticSpline((-1,0,1),(-1,0,1),(1,derivative,1))
    for y in [-1.,-.99,-.5,-1e-8,0,1e-8,.5,.99,1.]:
        x,j=s.inverse(y)
        assert s.forward(x)[0]==pytest.approx(y,abs=2e-14)
        assert math.isfinite(j)


@pytest.mark.parametrize('radius',[1e-7,4.9e-7,5.1e-7,1e-6])
def test_compressed_knot_crossing_uses_endpoint_tail_oracle(radius):
    s=RationalQuadraticSpline((-1,0,1),(0,1e-15,2e-15),(1,1,1))
    law=PositiveSeverity(s);lo=1-radius;hi=1+radius
    # Independent endpoints in known affine tails, no production inverse/density.
    a=-1+math.log(lo);b=1+math.log(hi)-2e-15
    oracle,error=quad(lambda z:math.exp(-z*z/2)/math.sqrt(2*math.pi),a,b,epsabs=1e-13)
    assert abs(law.interval_mass(lo,hi)-oracle)<=max(5e-15,3*error)
    assert law.interval_mass(lo,hi)>.68


def test_non_affine_collapsed_endpoint_fails_instead_of_quadrature():
    s=RationalQuadraticSpline((-1,0,1),(-1,0,1),(1,2,1))
    law=PositiveSeverity(s);lo=3.;hi=math.nextafter(lo,math.inf)
    with pytest.raises(SplineArithmeticError,match='globally affine'):
        law.interval_mass(lo,hi)


def test_fraction_proof_rejects_one_ulp_derivative_difference():
    s=RationalQuadraticSpline((-1,1),(-1,1),(1,math.nextafter(1.,2.)))
    with pytest.raises(SplineArithmeticError,match='globally affine'):
        PositiveSeverity(s).interval_mass(3.,math.nextafter(3.,math.inf))


@pytest.mark.parametrize('z',[-10.,-1.,0.,1.,10.])
def test_narrow_normal_mass_independent_decimal_variation_oracle(z):
    width=1e-18
    with localcontext() as ctx:
        ctx.prec=90;Z=Decimal.from_float(z);W=Decimal.from_float(width);mid=Z+W/2
        pi=Decimal('3.141592653589793238462643383279502884197169399375105820974944592307816406286')
        expected=W*(-mid*mid/2).exp()/(2*pi).sqrt()
    assert narrow_normal_mass(z,width)==pytest.approx(float(expected),rel=2e-14,abs=0)


def test_distinct_preimages_but_identical_logcdf_use_affine_proof():
    from scipy.special import log_ndtr
    s=RationalQuadraticSpline((-1,1),(-1e16,1e16),(1e16,1e16))
    law=PositiveSeverity(s);lo=math.exp(-1.);hi=lo+1e-7
    a=law._z(lo);b=law._z(hi)
    assert a!=b and log_ndtr(a)==log_ndtr(b)
    width=math.log1p((hi-lo)/lo)/1e16
    expected=width/math.sqrt(2*math.pi)
    assert law.interval_mass(lo,hi)==pytest.approx(expected,rel=2e-14,abs=0)


def test_unresolved_nonaffine_logcdf_difference_is_not_declared_underflow():
    s=RationalQuadraticSpline((-1,1),(-1e16,1e16),(1e16,math.nextafter(1e16,math.inf)))
    law=PositiveSeverity(s);lo=math.exp(-1.);hi=lo+1e-7
    with pytest.raises(SplineArithmeticError,match='globally affine'):
        law.interval_mass(lo,hi)


def test_affine_fallback_variation_domain_rejects_without_clipping():
    with pytest.raises(SplineArithmeticError,match='variation'):
        narrow_normal_mass(1.,1e-5)
