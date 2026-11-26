"""Invented explicit parameters only: no optimizer or parameter update."""
import math
import time
import tracemalloc
import numpy as np
import pytest
from src.numerics.positive_spline_v57r2 import RationalQuadraticSpline,PositiveSeverity
from src.numerics.spline_local_gradient_v57 import log_density_gradient,BatchDomainError


def parameters(n=1):
    return (np.tile([-3.,-1.,.5,3.],(n,1)),np.tile([-4.,-.2,1.,2.],(n,1)),np.tile([.7,2.,.4,1.3],(n,1)))


def real_oracle(severity,flat,m):
    s=RationalQuadraticSpline(tuple(flat[:m]),tuple(flat[m:2*m]),tuple(flat[2*m:]))
    return PositiveSeverity(s).log_density(float(severity))


def central_oracle(severity,flat,m):
    # Full fresh real scalar construction/search for EVERY perturbation.
    answer=[]
    for j in range(3*m):
        h=1e-5*max(1.,abs(flat[j]));up=flat.copy();down=flat.copy();up[j]+=h;down[j]-=h
        answer.append((real_oracle(severity,up,m)-real_oracle(severity,down,m))/(2*h))
    return np.array(answer)


@pytest.mark.parametrize('q',[-5.,-2.,-.6,.2,.8,1.8,2.7])
def test_nonaffine_primal_and_all_local_parameters_against_fresh_real_centrals(q):
    x,y,d=parameters();severity=np.array([math.exp(q)])
    result=log_density_gradient(severity,x,y,d)
    flat=np.r_[x[0],y[0],d[0]]
    assert result.log_density[0]==pytest.approx(real_oracle(severity[0],flat,4),abs=2e-13)
    expected=central_oracle(severity[0],flat,4)
    np.testing.assert_allclose(result.gradient[0],expected,atol=3e-7,rtol=3e-6)
    assert result.parameter_order==tuple(p+str(k) for p in ('x','y','d') for k in range(4))


def identity_closed_gradient(z,x):
    # Independent symbolic formula at f(z)=z: d log p / dtheta = z*G-G',
    # where G is the forward spline perturbation at FIXED z.
    k=np.searchsorted(x,z)-1;w=x[k+1]-x[k];t=(z-x[k])/w
    C=t*(1-t)*(2*t-1);Cp=-6*t*t+6*t-1
    G=np.array([C-(1-t),-C-t,1-t-C,t+C,w*t*(1-t)**2,-w*t*t*(1-t)])
    Gp=np.array([(Cp+1)/w,(-Cp-1)/w,(-1-Cp)/w,(1+Cp)/w,1-4*t+3*t*t,-2*t+3*t*t])
    out=np.zeros(3*len(x));slots=[k,k+1,len(x)+k,len(x)+k+1,2*len(x)+k,2*len(x)+k+1]
    out[slots]=z*G-Gp
    return out


@pytest.mark.parametrize('q',[-1.5,-1.,-.2,.3,1.,1.5])
def test_identity_a_zero_retains_full_implicit_coefficient_derivatives(q):
    x=np.array([[-2.,0.,2.]]);d=np.ones((1,3));severity=np.array([math.exp(q)])
    result=log_density_gradient(severity,x,x.copy(),d)
    expected=identity_closed_gradient(q,x[0])
    np.testing.assert_allclose(result.gradient[0],expected,atol=3e-14,rtol=3e-14)
    # Also perturb away from a=0, recalculating all real branches.
    central=central_oracle(severity[0],np.r_[x[0],x[0],d[0]],3)
    np.testing.assert_allclose(result.gradient[0],central,atol=3e-8,rtol=3e-7)


@pytest.mark.parametrize('q',[-6.,4.])
def test_affine_tail_complete_analytic_anchor_and_slope_gradient(q):
    x,y,d=parameters();result=log_density_gradient(np.array([math.exp(q)]),x,y,d)
    k=0 if q<y[0,0] else 3;z=x[0,k]+(q-y[0,k])/d[0,k]
    expected=np.zeros(12);expected[k]=-z;expected[4+k]=z/d[0,k]
    expected[8+k]=z*(q-y[0,k])/d[0,k]**2-1/d[0,k]
    np.testing.assert_allclose(result.gradient[0],expected,atol=3e-14,rtol=3e-14)


def test_directional_chain_rule_check_without_parameter_updates():
    x,y,d=parameters();v=np.array([math.exp(.4)]);flat=np.r_[x[0],y[0],d[0]]
    direction=np.linspace(-.3,.4,12);h=1e-5
    result=log_density_gradient(v,x,y,d)
    central=(real_oracle(v[0],flat+h*direction,4)-real_oracle(v[0],flat-h*direction,4))/(2*h)
    assert result.gradient[0]@direction==pytest.approx(central,rel=2e-7,abs=3e-8)


@pytest.mark.parametrize('q',[-3.,.2,3.])
def test_affine_family_chain_rule_matches_closed_lognormal_parameters(q):
    x=np.array([[-3.,-1.,.5,3.]]);shift=.5;scale=2.
    y=shift+scale*x;d=np.full_like(x,scale)
    got=log_density_gradient([math.exp(q)],x,y,d);g=got.gradient[0];z=(q-shift)/scale
    assert np.sum(g[4:8])==pytest.approx(z/scale,abs=3e-14)
    assert g[4:8]@x[0]+np.sum(g[8:])==pytest.approx((z*z-1)/scale,abs=3e-14)


def test_row_isolation_and_copied_read_only_outputs():
    x,y,d=parameters(2);v=np.array([math.exp(.4),math.exp(.4)])
    first=log_density_gradient(v,x,y,d);x[0,1]+=.1
    second=log_density_gradient(v,x,y,d)
    np.testing.assert_array_equal(first.gradient[1],second.gradient[1])
    assert not np.array_equal(first.gradient[0],second.gradient[0])
    assert not first.gradient.flags.writeable and not first.log_density.flags.writeable
    with pytest.raises(ValueError):first.gradient[0,0]=100.


@pytest.mark.parametrize('k',[0,1,2,3])
def test_moving_knot_or_tail_boundary_rejects_complete_batch(k):
    x,y,d=parameters(2);v=np.array([math.exp(.4),math.exp(y[1,k])])
    with pytest.raises(BatchDomainError,match='boundary') as exc:log_density_gradient(v,x,y,d)
    assert exc.value.rows==(1,)


@pytest.mark.parametrize('q',[math.nextafter(-.2,0.),math.nextafter(1.,2.)])
def test_near_moving_boundary_rejected(q):
    x,y,d=parameters()
    with pytest.raises(BatchDomainError,match='boundary'):log_density_gradient([math.exp(q)],x,y,d)


@pytest.mark.parametrize('high',[1e8,1e12])
def test_large_derivative_outside_declared_gradient_domain_is_not_fabricated(high):
    x=np.array([[-1.,0.,1.]]);d=np.array([[1.,high,1.]])
    with pytest.raises(BatchDomainError,match='Derivative'):log_density_gradient([math.exp(-.5)],x,x,d)


def test_conditioned_large_derivative_in_declared_domain_matches_real_centrals():
    x=np.array([[-1.,0.,1.]]);d=np.array([[1.,1e4,1.]])
    got=log_density_gradient([math.exp(-.5)],x,x.copy(),d)
    flat=np.r_[x[0],x[0],d[0]];oracle=central_oracle(math.exp(-.5),flat,3)
    np.testing.assert_allclose(got.gradient[0],oracle,rtol=3e-5,atol=3e-7)


@pytest.mark.parametrize('kind',['zero','nan','complex','shape','width','derivative','magnitude'])
def test_invalid_schema_domain_or_underflow_input_rejects_without_partial_results(kind):
    x,y,d=parameters(2);v=np.array([math.exp(.4),math.exp(.5)])
    if kind=='zero':v[1]=0. # Direct exp underflow already occurred at caller.
    elif kind=='nan':d[1,1]=math.nan
    elif kind=='complex':x=x.astype(complex);x[1,1]+=1e-20j
    elif kind=='shape':y=y[:1]
    elif kind=='width':x[1,1]=x[1,0]+1e-8
    elif kind=='derivative':d[1,1]=1e-7
    elif kind=='magnitude':y[1,2]=1e7
    with pytest.raises(BatchDomainError):log_density_gradient(v,x,y,d)


def test_finite_log_density_does_not_exponentiate_underflowing_density():
    x,y,d=parameters();got=log_density_gradient([math.exp(-700.)],x,y,d)
    assert np.isfinite(got.log_density).all() and got.log_density[0]<-100000
    assert np.isfinite(got.gradient).all()


def test_full_n504_d12_supplied_fixture_cost():
    x,y,d=parameters(504);v=np.exp(np.linspace(-3.5,1.8,504))
    tracemalloc.start();start=time.perf_counter();result=log_density_gradient(v,x,y,d)
    elapsed=time.perf_counter()-start;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    assert result.gradient.shape==(504,12) and result.log_density.shape==(504,)
    assert np.isfinite(result.gradient).all()
    print({'N':504,'D':12,'elapsed_seconds':elapsed,'tracemalloc_peak_bytes':peak,'fits':0,'parameter_updates':0})


def test_retained_row313_global_coordinate_reconstruction_residual_failure():
    # Exact original rejected benchmark input; no random seed, row dropped or
    # replacement. The prior source bytes were not archived before correction.
    x,y,d=parameters(504);v=np.exp(np.linspace(-3.5,1.8,504));row=313
    query=math.log(v[row]);s=RationalQuadraticSpline(tuple(x[row]),tuple(y[row]),tuple(d[row]))
    z=s.inverse(query)[0];k=np.searchsorted(y[row],query,side='right')-1
    W=x[row,k+1]-x[row,k];H=y[row,k+1]-y[row,k];delta=H/W
    right=(x[row,k+1]-z)/W<(z-x[row,k])/W
    assert right
    u=(x[row,k+1]-z)/W;left=d[row,k+1];rightd=d[row,k];V=y[row,k+1]-query
    S=left+rightd-2*delta;A=V*S+H*(delta-left);B=H*left-V*S;C=-delta*V
    residual=abs((A*u+B)*u+C)
    bound=128*np.finfo(float).eps*(abs(A*u*u)+abs(B*u)+abs(C))
    assert residual>bound
    # Corrected call evaluates the COMPLETE unchanged batch and allD columns.
    got=log_density_gradient(v,x,y,d)
    assert got.gradient.shape==(504,12)
    flat=np.r_[x[row],y[row],d[row]];independent=central_oracle(v[row],flat,4)
    np.testing.assert_allclose(got.gradient[row],independent,atol=3e-7,rtol=3e-6)
