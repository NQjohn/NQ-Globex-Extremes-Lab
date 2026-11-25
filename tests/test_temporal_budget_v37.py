import ast,copy,hashlib,inspect,textwrap
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
import src.models.temporal_coverage_v36 as original
import src.models.temporal_budget_v37 as budget
from src.models.temporal_budget_v37 import TemporalBudgetRectangle,V36_SHA256
from src.models.smooth_rectangle_v12 import SmoothRectangle
from tests.test_temporal_coverage_v36 import fixture


def test_v36_unchanged_and_prepare_diff_is_only_budget_and_provenance():
    assert hashlib.sha256(Path(original.__file__).read_bytes()).hexdigest()==V36_SHA256
    before=ast.parse(textwrap.dedent(inspect.getsource(original.TemporalCoverageRectangle.prepare)))
    after=ast.parse(textwrap.dedent(inspect.getsource(TemporalBudgetRectangle.prepare)))
    class Normalize(ast.NodeTransformer):
        def visit_Expr(self,node):
            call=node.value
            if isinstance(call,ast.Call) and any(k.arg=='temporal_optimizer_budget' for k in call.keywords):return None
            return self.generic_visit(node)
        def visit_keyword(self,node):
            if node.arg=='maxiter' and isinstance(node.value,ast.Constant) and node.value.value==2000:
                node.value=ast.Constant(value=200)
            return self.generic_visit(node)
    after=Normalize().visit(after)
    assert ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False)
    assert budget.loss_gradient is original.loss_gradient
    assert budget.initial_parameters is original.initial_parameters


@pytest.mark.parametrize('kind',['chronological','permuted'])
def test_mock_naturally_converged_path_identical_and_only_budget_differs(monkeypatch,kind):
    calls=[]
    def finite(fun,theta,args,jac,method,options):
        calls.append((theta.copy(),copy.deepcopy(args),dict(options)))
        assert fun is original.loss_gradient and jac and method=='L-BFGS-B'
        _,gradient=fun(theta,*args)
        return SimpleNamespace(x=theta-.01*gradient,success=True,status=0,nit=37,nfev=41,
            message='CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH')
    monkeypatch.setattr(original,'minimize',finite);monkeypatch.setattr(budget,'minimize',finite)
    h,q=fixture();old=original.TemporalCoverageRectangle(['x'],kind);new=TemporalBudgetRectangle(['x'],kind)
    a,ma,_=old.scores(h,q,'W1');b,mb,_=new.scores(h,q,'W1')
    assert np.array_equal(a,b) and np.array_equal(calls[0][0],calls[1][0])
    for first,second in zip(calls[0][1],calls[1][1]):assert np.array_equal(first,second)
    assert calls[0][2]==dict(maxiter=200,ftol=1e-9,gtol=1e-6,maxls=20)
    assert calls[1][2]==dict(maxiter=2000,ftol=1e-9,gtol=1e-6,maxls=20)
    assert mb['temporal_optimizer_iterations']==ma['temporal_optimizer_iterations']==37
    assert mb['temporal_optimizer_budget']==2000 and mb['temporal_budget_reference_experiment']=='EXP-20261125-044'
    poison={**q,'hod':-1e30,'lod':1e30,'future_hod':1e40,'future_lod':-1e40,'true_extension_state':99,'training_valid':False}
    poisoned,_,_=new.scores(h,poison,'W1');assert np.array_equal(b,poisoned)


def test_2000_limit_finite_usable_and_caps(monkeypatch):
    def finite(fun,theta,args,jac,method,options):
        assert options['maxiter']==2000
        return SimpleNamespace(x=theta,success=False,status=1,nit=2000,nfev=2120,message='iteration limit fixture')
    monkeypatch.setattr(budget,'minimize',finite)
    h,q=fixture();model=TemporalBudgetRectangle(['x'],'chronological')
    for wm in ['W1','W2']:
        p=model.forecast(h,q,wm);m=p['metadata']
        assert m['temporal_nonconverged_parameters_usable'] and not m['temporal_optimizer_success']
        assert m['temporal_optimizer_iterations']==2000 and not m['temporal_fallback']
        assert p['predictive_rectangle_mass'] is None and p['state_probabilities'] is None
        for lo,hi in [p['hod_zone'],p['lod_zone']]:assert hi-lo<=p['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)


@pytest.mark.parametrize('reason',['short','incomplete','error'])
def test_budget_fallback_exact_baseline(monkeypatch,reason):
    def finite(fun,theta,args,jac,method,options):
        if reason=='error':raise FloatingPointError('fixture')
        return SimpleNamespace(x=theta,success=True,status=0,nit=37,nfev=41,message='fixture')
    monkeypatch.setattr(budget,'minimize',finite)
    h,q=fixture()
    if reason=='short':h=h[:100]
    if reason=='incomplete':q['features']['prefix_h1_rv']=None
    model=TemporalBudgetRectangle(['x'],'permuted');old=SmoothRectangle(['x'],'scott')
    p=model.forecast(h,q,'W1');ref=old.forecast(h,q,'W1')
    assert p['metadata']['temporal_fallback'] and p['metadata']['temporal_optimizer_budget']==2000
    for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],ref[k])


def test_budget_baseline_exact_v36():
    h,q=fixture();new=TemporalBudgetRectangle(['x'],'baseline');old=original.TemporalCoverageRectangle(['x'],'baseline')
    for wm in ['W1','W2']:
        p=new.forecast(h,q,wm);ref=old.forecast(h,q,wm)
        for k in ['hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass']:assert np.array_equal(p[k],ref[k])
