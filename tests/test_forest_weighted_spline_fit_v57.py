import math
import numpy as np
import pytest
from src.numerics import forest_weighted_spline_fit_v57 as f
from src.numerics.positive_spline_v57r2 import RationalQuadraticSpline,PositiveSeverity


def invented(n=80,state=3):
    t=np.linspace(-1.7,1.8,n)+.07*np.sin(np.arange(n)*1.3)
    v=.3*t+.6*np.sin(np.arange(n)*2.1)+.13*np.cos(np.arange(n)*.7)
    y=np.zeros((n,2))
    if state in (1,3):y[:,0]=np.exp(t)
    if state in (2,3):y[:,1]=np.exp(v)
    p=np.zeros(4);p[state]=1
    return y,np.full(n,1/n),p


def data(state=3):return f.prepare(*invented(state=state))[3][0]


def independent_value(theta,d):
    def scalar(th,obs):
        yy=[float(th[0])]
        for h in th[1:4]:yy.append(float(yy[-1]+h))
        law=PositiveSeverity(RationalQuadraticSpline(tuple(f.X),tuple(yy),tuple(th[4:8])))
        nll=-sum(float(a)*(law.log_density(math.exp(float(t)))+float(t)) for a,t in zip(d.alpha,obs))
        return nll+.01*(sum((y-x)**2 for y,x in zip(yy,f.X))/4+sum(math.log(v)**2 for v in th[4:8])/4)
    val=scalar(theta[:8],d.observations[:,0])
    if d.state==3:val+=scalar(theta[8:16],d.observations[:,1]-theta[16]*d.observations[:,0])+.01*theta[16]**2
    return val


@pytest.mark.parametrize('s',[1,2,3])
def test_independent_objective_gradient(s):
    d=data(s);theta=np.array([-2.8,1.8,2.3,1.7,.9,1.2,.8,1.1])
    if s==3:theta=np.r_[theta,theta+.01,.23]
    val,g,_=f.objective(theta,d)
    assert val==pytest.approx(independent_value(theta,d),abs=2e-12)
    for j in range(len(theta)):
        e=np.zeros(len(theta));e[j]=2e-6
        central=(independent_value(theta+e,d)-independent_value(theta-e,d))/4e-6
        assert g[j]==pytest.approx(central,abs=2e-6,rel=2e-5)


def test_penalty_and_direct_prefix():
    theta=f.INITIAL.copy();yy,dd=f.reconstruct(theta)
    assert np.array_equal(yy,f.X)
    _,_,_,pen=f.scalar(theta,np.array([.13,.4]),np.array([.5,.5]));assert pen==0
    theta[0]=-.1;theta[1:4]=[.1,.1,.1]
    yy,_=f.reconstruct(theta);expected=[theta[0]]
    for h in theta[1:4]:expected.append(float(expected[-1]+h))
    assert np.array_equal(yy,expected)


def test_projected_mapping_kkt():
    bounds=np.array([[0,1],[0,1],[0,1]])
    assert np.array_equal(f.projected([0,1,.5],[2,-3,0],bounds),[0,0,0])
    assert np.array_equal(f.projected([0,1,.5],[-2,3,1],bounds),[-1,1,.5])


def test_hard_budget_and_final_cache():
    counter=f.CountedObjective(data(1))
    for _ in range(200):counter(f.INITIAL)
    counter.final(f.INITIAL);assert counter.cached_final and counter.calls==200
    with pytest.raises(f.StatisticalUnresolved):counter(f.INITIAL)
    assert counter.rejected_requests==1 and counter.calls==200


def test_all_prechecks_before_solver(monkeypatch):
    y,w,p=invented(state=1);p[:]=[0,.5,0,.5]
    monkeypatch.setattr(f,'minimize',lambda *a,**kw:pytest.fail('Solver before all state checks'))
    result=f.fit_measure(y,w,p);assert result.status=='UNRESOLVED' and result.diagnostics['solver_count']==0


@pytest.mark.parametrize('change',['shape','negative','nan','sum','complex'])
def test_global_schema(change):
    y,w,p=invented()
    if change=='shape':y=y[:,0]
    elif change=='negative':w[0]=-1
    elif change=='nan':y[0,0]=np.nan
    elif change=='sum':p*=.5
    else:y=y.astype(complex)
    with pytest.raises(f.GlobalSchemaError):f.fit_measure(y,w,p)


def test_sparse_variance_and_p_not_s():
    y,w,p=invented(20,1);assert f.fit_measure(y,w,p).status=='UNRESOLVED'
    y,w,p=invented(80,1);y[:,0]=1;assert f.fit_measure(y,w,p).status=='UNRESOLVED'
    y,w,p=invented(80,1);p[:]=[.7,.3,0,0]
    prepared=f.prepare(y,w,p);assert prepared[3][0].state==1
    assert prepared[4]['state_weight_sums'][1]==pytest.approx(1)


def test_duplicate_objective_not_admission():
    y,w,p=invented(40,1);d=f.prepare(y,w,p)[3][0]
    dd=f.prepare(np.repeat(y,2,axis=0),np.repeat(w/2,2),p)[3][0]
    theta=f.INITIAL.copy();theta[0]+=.13
    assert f.objective(theta,d)[0]==pytest.approx(f.objective(theta,dd)[0],abs=2e-13)
    assert d.neff!=dd.neff and len(d.ids)!=len(dd.ids)
    ys,ws,ps=invented(12,1)
    with pytest.raises(f.StatisticalUnresolved):f.prepare(ys,ws,ps)
    assert len(f.prepare(np.repeat(ys,2,axis=0),np.repeat(ws/2,2),ps)[3][0].ids)==24


def test_absent_states_readonly_and_determinism():
    y=np.zeros((1,2));w=np.ones(1);p=np.array([1,0,0,0])
    a=f.fit_measure(y,w,p);b=f.fit_measure(y,w,p)
    assert a.status==b.status=='RESOLVED_SYNTHETIC_ONLY' and a.blocks==() and a.diagnostics['solver_count']==0
    for v in (a.y,a.w,a.p):
        with pytest.raises(ValueError):v.flat[0]=2
    assert np.array_equal(y,[[0,0]])


def test_trial_failure_stops_measure(monkeypatch):
    def bad(fun,theta,**kw):
        trial=theta.copy();trial[0]=100;fun(trial)
    monkeypatch.setattr(f,'minimize',bad)
    result=f.fit_measure(*invented(state=1))
    assert result.status=='UNRESOLVED' and result.blocks==() and result.diagnostics['attempts'][0]['calls']==1


def test_joint_call_once_residual_not_clipped():
    d=data();theta=np.r_[f.INITIAL,f.INITIAL,2.]
    counter=f.CountedObjective(d);v,g=counter(theta)
    assert counter.calls==1 and np.isfinite(v) and g.shape==(17,)


def test_frozen_config_matches():
    import json
    from pathlib import Path
    c=json.loads(Path('configs/forest_weighted_spline_fit_v57_synthetic.json').read_text())
    assert np.array_equal(c['x_knots'],f.X) and np.array_equal(c['scalar_bounds'],f.BOUNDS)
    assert np.array_equal(c['initial_scalar'],f.INITIAL)


def test_solver_ftol_success_not_stationarity(monkeypatch):
    from types import SimpleNamespace
    def pretend(fun,theta,**kw):
        fun(theta)
        return SimpleNamespace(x=theta,success=True,message='ftol',nit=0)
    monkeypatch.setattr(f,'minimize',pretend)
    result=f.fit_measure(*invented(state=1))
    assert result.status=='UNRESOLVED'
    assert result.diagnostics['attempts'][0]['projected_gradient']>1e-6
    assert result.diagnostics['attempts'][0]['cached_final']


def test_query_gradient_c_sign_analytic_identity():
    d=data();theta=np.r_[f.INITIAL,f.INITIAL,.2]
    _,g,_=f.objective(theta,d)
    t,v=d.observations.T
    # Standard-normal real-query score is minus the residual.
    expected=np.sum(d.alpha*t*(-(v-.2*t)))+.004
    assert g[-1]==pytest.approx(expected,abs=2e-13)


def test_distinct_fraction_drift_retained_without_renormalization():
    y,w,p=invented(state=1);w[0]=np.nextafter(w[0],np.inf)
    yy,ww,pp,blocks,meta=f.prepare(y,w,p)
    assert np.array_equal(ww,w) and np.array_equal(pp,p)
    from fractions import Fraction
    assert meta['weight_exact_drift']==str(sum(map(Fraction,w),Fraction())-1)
    for a in (blocks[0].alpha,blocks[0].observations,blocks[0].means,blocks[0].scales):
        assert not a.flags.writeable
