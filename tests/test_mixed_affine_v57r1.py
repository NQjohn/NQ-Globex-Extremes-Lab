"""Invented affine laws, independent Decimal/analytic oracles; no fit/data."""
from dataclasses import FrozenInstanceError
from decimal import Decimal,localcontext
from fractions import Fraction
import math
import time
import tracemalloc
import pytest
from scipy.special import ndtr
from src.numerics.positive_spline_v57r2 import RationalQuadraticSpline
from src.numerics.mixed_affine_v57r1 import AffineLaw,MixedLaw,Rectangle,Budget,BudgetPolicy,select_pair,normal_mass,LEVEL


def affine(mu=0.,scale=1.):
    return AffineLaw(RationalQuadraticSpline((-1,1),(mu-scale,mu+scale),(scale,scale)))


def law(p=(0.,0.,0.,1.),partition=(-math.inf,math.inf),cells=None,h=None):
    unit=affine()
    return MixedLaw(p,unit,unit,h or unit,partition,cells or (unit,)*(len(partition)-1))


def decimal_phi(z):
    if z==math.inf:return Decimal(1)
    if z==-math.inf:return Decimal(0)
    z=Decimal(z);term=z;total=z
    for n in range(500):
        term*=(-z*z/2)*Decimal(2*n+1)/(Decimal(n+1)*Decimal(2*n+3))
        total+=term
        if abs(term)<Decimal('1e-78'):break
    else:raise AssertionError('Independent Decimal normal series did not converge')
    pi=Decimal('3.141592653589793238462643383279502884197169399375105820974944592307816406286')
    return Decimal('.5')+total/(2*pi).sqrt()


def oracle_independent_rectangle(r):
    with localcontext() as ctx:
        ctx.prec=90
        def margin(lo,hi):
            if hi<=0 or lo==hi:return Decimal(0)
            a=-math.inf if lo<=0 else Decimal.from_float(lo).ln()
            b=math.inf if hi==math.inf else Decimal.from_float(hi).ln()
            return decimal_phi(b)-decimal_phi(a)
        return float(margin(r.h_lower,r.h_upper)*margin(r.l_lower,r.l_upper))


@pytest.mark.parametrize('state',[0,1,2,3])
def test_pure_states_full_quadrant_and_atom_axes(state):
    p=tuple(float(i==state) for i in range(4));m=law(p)
    full=m.mass(Rectangle(0,math.inf,0,math.inf),Budget())
    assert full.status=='RESOLVED' and full.estimate==1 and full.omitted_tail_error==0
    assert full.evidence_level==LEVEL
    point=m.mass(Rectangle(0,0,0,0),Budget())
    assert point.estimate==float(state==0)
    axis=m.mass(Rectangle(0,0,0,math.inf),Budget())
    assert axis.estimate==float(state in (0,2))


def test_mixture_axes_and_exact_probability_sum_drift():
    p=(.1,.2,.3,.4);m=law(p)
    assert m.probabilities==p
    expected=float(abs(sum(map(Fraction.from_float,p))-1))
    assert expected>0 and m.normalization_drift==expected
    full=m.mass(Rectangle(0,math.inf,0,math.inf),Budget())
    assert full.normalization_drift==expected and full.estimate==math.fsum(p)
    assert m.mass(Rectangle(0,0,0,math.inf),Budget()).estimate==pytest.approx(.4)
    assert m.mass(Rectangle(-1,0,-1,0),Budget()).estimate==.1


@pytest.mark.parametrize('r',[Rectangle(.2,2.,.5,3.),Rectangle(0.,1.,0.,1.),Rectangle(.8,1.2,.9,1.3)])
def test_independent_decimal_product_oracle(r):
    value=law().mass(r,Budget());oracle=oracle_independent_rectangle(r)
    assert value.status=='RESOLVED'
    assert value.estimate==pytest.approx(oracle,abs=2e-15)
    assert value.lower<=oracle<=value.upper


def test_conditional_partition_dependence_analytic_oracle_and_split_invariance():
    m=law(partition=(-math.inf,0.,math.inf),cells=(affine(-2.),affine(2.)))
    r=Rectangle(0.,1.,0.,1.)
    # ZH<=0 always uses mean-log L=-2; exact conditional probability Phi(2).
    expected=.5*ndtr(2.)
    got=m.mass(r,Budget())
    assert got.estimate==pytest.approx(expected,abs=2e-15)
    split=law(partition=(-math.inf,-1.,0.,math.inf),cells=(affine(-2.),affine(-2.),affine(2.)))
    other=split.mass(r,Budget())
    assert other.estimate==pytest.approx(got.estimate,abs=2e-15)
    assert max(got.lower,other.lower)<=min(got.upper,other.upper)


def test_physical_h_compression_is_not_integrated_by_density_sampling():
    m=law(partition=(-math.inf,-1.,1.,math.inf),cells=(affine(10.),affine(-10.),affine(10.)),h=affine(scale=1e-15))
    got=m.mass(Rectangle(.9999999,1.0000001,0.,1.),Budget())
    expected=(ndtr(1.)-ndtr(-1.))*ndtr(10.)+(1-ndtr(1.)+ndtr(-1.))*ndtr(-10.)
    assert got.status=='RESOLVED' and got.estimate==pytest.approx(expected,abs=3e-15)
    assert got.estimate>.68


def test_tiny_zh_cell_mass_survives_collapsed_physical_images():
    m=law(partition=(-math.inf,0.,1e-20,math.inf),cells=(affine(10.),affine(-10.),affine(10.)))
    # Isolate cell via L whose other-cell probability is near zero, not a H
    # exp roundtrip: tiny H cell must remain present in the exact Z partition.
    got=m.mass(Rectangle(0.,math.inf,0.,1e-3),Budget())
    z=math.log(1e-3)
    small=normal_mass(Fraction(0),Fraction.from_float(1e-20),Budget())
    assert small.estimate>0
    expected=small.estimate*ndtr(z+10)+(1-small.estimate)*ndtr(z-10)
    assert got.estimate==pytest.approx(expected,rel=2e-13,abs=0)
    assert math.exp(0.)==math.exp(1e-20)


def test_adjacent_original_h_interval_and_tail_normal_mass():
    lo=3.;hi=math.nextafter(lo,math.inf)
    got=law().mass(Rectangle(lo,hi,0.,math.inf),Budget())
    with localcontext() as ctx:
        ctx.prec=90;a=Decimal.from_float(lo);b=Decimal.from_float(hi)
        expected=decimal_phi(b.ln())-decimal_phi(a.ln())
    assert got.estimate==pytest.approx(float(expected),rel=2e-13,abs=0)
    assert got.estimate>0


def test_callbacks_and_nonaffine_rejected_without_invocation():
    calls=[]
    def poison(*args):calls.append(1);raise AssertionError('Callback invoked')
    unit=affine()
    with pytest.raises(ValueError):AffineLaw(poison)
    with pytest.raises(ValueError):MixedLaw((0,0,0,1),unit,unit,unit,(-math.inf,math.inf),(poison,))
    with pytest.raises(ValueError):MixedLaw((0,0,0,1),unit,unit,unit,(-math.inf,math.inf),poison)
    with pytest.raises(ValueError):AffineLaw(RationalQuadraticSpline((-1,0,1),(-1,0,1),(1,2,1)))
    assert calls==[]


@pytest.mark.parametrize('p,partition,cells',[((0,0,0,.9),(-math.inf,math.inf),1),
 ((0,0,0,1),(-math.inf,0.,0.,math.inf),3),((0,0,0,1),(-1.,math.inf),1),
 ((0,0,0,1),(-math.inf,math.inf),2),((0,0,0,1),(-math.inf,math.nan,math.inf),2)])
def test_schema_rejections(p,partition,cells):
    with pytest.raises(ValueError):law(p,partition,(affine(),)*cells)


def pair_inputs():
    good=Rectangle(0.,1.5,0.,1.5);bad=Rectangle(10.,11.,10.,11.)
    return {'W1':[good,bad],'W2':[bad,good]},{'W1':bad,'W2':bad}


def test_both_cap_all_contender_strict_separation_and_immutable_snapshot():
    candidates,baseline=pair_inputs();m=law();decision=select_pair(m,candidates,baseline)
    assert decision.status=='ENGINEERING_RESOLVED'
    assert [d.winner for d in decision.caps]==[0,1]
    candidates['W1'].clear();baseline['W2']=Rectangle(0,0,0,0)
    assert decision.for_cap('W1')==decision.for_cap('W2')
    with pytest.raises(FrozenInstanceError):decision.status='tampered'
    assert len(decision.snapshot_sha256)==64


def test_third_contender_tie_forces_atomic_baseline_not_top_two_shortcut():
    candidates,baseline=pair_inputs();candidates['W2'].append(candidates['W2'][1])
    decision=select_pair(law(),candidates,baseline)
    assert decision.status=='BOTH_CAP_BASELINE'
    assert decision.selected==(baseline['W1'],baseline['W2'])
    assert len(decision.caps[1].masses)==3


@pytest.mark.parametrize('budget',[Budget(BudgetPolicy(max_calls=5)),Budget(BudgetPolicy(max_cells=1)),Budget(BudgetPolicy(max_bytes=4096))])
def test_shared_limits_trigger_complete_baseline_pair(budget):
    m=law(partition=(-math.inf,0.,math.inf))
    candidates,baseline=pair_inputs();decision=select_pair(m,candidates,baseline,budget)
    assert decision.status=='BOTH_CAP_BASELINE' and decision.selected==(baseline['W1'],baseline['W2'])
    assert decision.reason
    counts=dict(decision.counts)
    assert counts['scalar_calls']<=budget.max_calls and counts['diagnostic_bytes']<=budget.max_bytes


def test_guard_before_publication_and_no_budget_reuse():
    candidates,baseline=pair_inputs()
    with pytest.raises(ValueError):select_pair(law(),{'W1':candidates['W1']},baseline)
    budget=Budget();select_pair(law(),candidates,baseline,budget)
    with pytest.raises(ValueError):select_pair(law(),candidates,baseline,budget)


def test_full_both_cap_4802_candidate_cost():
    m=law();grid=[i/16 for i in range(49)]
    candidates={cap:tuple(Rectangle(h,h+.5,l,l+.5) for h in grid for l in grid) for cap in ('W1','W2')}
    baseline={cap:Rectangle(0.,.5,0.,.5) for cap in ('W1','W2')}
    tracemalloc.start();start=time.perf_counter();decision=select_pair(m,candidates,baseline)
    elapsed=time.perf_counter()-start;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    assert sum(len(d.masses) for d in decision.caps)==4802
    counts=dict(decision.counts)
    assert counts['scalar_calls']==9604 and counts['intersections']==4802 and counts['cells']==1
    assert counts['diagnostic_bytes']<64*1024*1024 and peak<64*1024*1024
    assert decision.status in ('ENGINEERING_RESOLVED','BOTH_CAP_BASELINE')
    print({'candidates':4802,'elapsed_seconds':elapsed,'tracemalloc_peak_bytes':peak,'status':decision.status,**counts})


def test_tiny_positive_interior_state_never_dropped():
    m=law((1.,0.,0.,1e-20))
    got=m.mass(Rectangle(.2,2.,.2,2.),Budget())
    assert got.estimate>0 and got.components[3]>0 and got.components[:3]==(0.,0.,0.)
    assert got.normalization_drift==1e-20


def test_new_keys_and_payloads_are_immutable_after_input_list_mutation():
    p=[0.,0.,0.,1.];partition=[-math.inf,0.,math.inf];cells=[affine(-2.),affine(2.)]
    m=law(p,partition,cells);p[0]=1.;partition[1]=10.;cells.clear()
    assert m.probabilities==(0.,0.,0.,1.) and m.partition[1]==0 and len(m.l_cells)==2
    with pytest.raises(FrozenInstanceError):m.h_axis.slope=Fraction(2)


def test_cap_dictionary_order_does_not_change_atomic_result():
    candidates,baseline=pair_inputs()
    first=select_pair(law(),candidates,baseline)
    second=select_pair(law(),dict(reversed(list(candidates.items()))),dict(reversed(list(baseline.items()))))
    assert first==second
    assert first.for_cap('W2')==first.for_cap('W1')


def test_near_tie_overlap_falls_back_even_with_distinct_point_estimates():
    near1=Rectangle(0.,1.,0.,1.)
    near2=Rectangle(0.,math.nextafter(1.,math.inf),0.,1.)
    baseline={'W1':Rectangle(0,0,0,0),'W2':Rectangle(0,0,0,0)}
    got=select_pair(law(),{'W1':[near1,near2],'W2':[near1]},baseline)
    assert got.status=='BOTH_CAP_BASELINE' and len(got.caps[0].masses)==2


def test_lowered_budget_may_not_be_mutated_to_exceed_frozen_ceiling():
    budget=Budget(BudgetPolicy(max_calls=5))
    with pytest.raises(AttributeError):budget.max_calls=500001
    with pytest.raises(FrozenInstanceError):budget.policy.max_calls=500000


def test_empty_positive_rectangle_does_not_manufacture_mass():
    got=law().mass(Rectangle(-2.,0.,-2.,0.),Budget())
    assert got.estimate==0 and got.components==(0.,0.,0.,0.)


def test_nonzero_atoms_are_not_reclassified_using_donor_threshold():
    got=law((0.,1.,0.,0.)).mass(Rectangle(0.,1e-10,0.,0.),Budget())
    assert got.components[0]==0 and got.components[1]>0
    assert got.estimate>0


def test_review_trial73_estimate_above_one_inside_own_screening_interval():
    partition=(-math.inf,-4.015243282522697,-1.881766544134523,-1.8760407452444596,
               -.5782088984016891,1.0274362823420544,1.6671537387022166,
               1.6687355263632035,3.2243613021770727,3.6513231447168426,math.inf)
    got=law(partition=partition).mass(Rectangle(0.,math.inf,0.,math.inf),Budget())
    assert got.status=='RESOLVED' and got.estimate==1.0000000000000002
    assert got.lower<=got.estimate<=got.upper and got.upper>1.


def test_review_exact_supplied_weight_total_is_not_clipped_from_bounds():
    m=law((.1,.2,.3,.4));got=m.mass(Rectangle(0.,math.inf,0.,math.inf),Budget())
    exact=Fraction(36028797018963969,36028797018963968)
    assert m.supplied_total==got.supplied_total==exact
    assert Fraction.from_float(got.lower)<=exact<=Fraction.from_float(got.upper)
    assert got.upper>1 and got.estimate==1. # Natural float sum, not overwritten.
    assert got.measure_kind=='APPROXIMATELY_NORMALIZED_SUPPLIED_WEIGHT_MEASURE'


def test_review_direct_mass_checks_partition_and_bytes_before_any_work():
    m=law(partition=(-math.inf,0.,math.inf));budget=Budget(BudgetPolicy(max_cells=1,max_bytes=1))
    got=m.mass(Rectangle(0.,math.inf,0.,math.inf),budget)
    assert got.status=='UNRESOLVED' and 'Partition' in got.reason
    assert (budget.cells,budget.calls,budget.intersections,budget.diagnostic_bytes)==(0,0,0,0)


def test_direct_shared_context_accounts_partition_once_and_every_result_once():
    m=law(partition=(-math.inf,0.,math.inf));budget=Budget()
    r=Rectangle(0.,math.inf,0.,math.inf)
    one=m.mass(r,budget)
    assert one.status=='RESOLVED'
    assert (budget.cells,budget.calls,budget.intersections,budget.diagnostic_bytes)==(2,4,2,12288)
    two=m.mass(r,budget)
    assert two.status=='RESOLVED'
    assert (budget.cells,budget.calls,budget.intersections,budget.diagnostic_bytes)==(2,8,4,16384)


def test_direct_diagnostic_exhaustion_preserves_prior_counters_and_no_scalar_work():
    m=law(partition=(-math.inf,0.,math.inf));budget=Budget(BudgetPolicy(max_bytes=12288))
    r=Rectangle(0.,math.inf,0.,math.inf)
    assert m.mass(r,budget).status=='RESOLVED'
    before=(budget.cells,budget.calls,budget.intersections,budget.diagnostic_bytes)
    fail=m.mass(r,budget)
    assert fail.status=='UNRESOLVED' and fail.scalar_calls==0
    assert before==(budget.cells,budget.calls,budget.intersections,budget.diagnostic_bytes)


def test_direct_scalar_exhaustion_retains_work_without_exceeding_limit():
    m=law(partition=(-math.inf,0.,math.inf));budget=Budget(BudgetPolicy(max_calls=3))
    got=m.mass(Rectangle(0.,math.inf,0.,math.inf),budget)
    assert got.status=='UNRESOLVED' and got.scalar_calls==budget.calls==3
    assert budget.intersections==2 and budget.cells==2 and budget.diagnostic_bytes==12288


def test_context_cannot_change_law_or_become_fresh_selector_after_direct_call():
    m=law();budget=Budget();m.mass(Rectangle(0.,1.,0.,1.),budget)
    other=law(partition=(-math.inf,0.,math.inf))
    with pytest.raises(ValueError,match='another law'):other.mass(Rectangle(0.,1.,0.,1.),budget)
    candidates,baseline=pair_inputs()
    with pytest.raises(ValueError,match='Fresh'):select_pair(m,candidates,baseline,budget)


def test_policy_is_bound_to_snapshot_and_no_mutation_or_same_context_retry():
    m=law(partition=(-math.inf,0.,math.inf));candidates,baseline=pair_inputs()
    low=Budget(BudgetPolicy(max_calls=5));high=Budget(BudgetPolicy())
    a=select_pair(m,candidates,baseline,low);b=select_pair(m,candidates,baseline,high)
    assert a.status=='BOTH_CAP_BASELINE' and b.status=='ENGINEERING_RESOLVED'
    assert a.snapshot_sha256!=b.snapshot_sha256 and low.policy_sha256!=high.policy_sha256
    for name,value in [('policy',high.policy),('_policy',high.policy),('max_calls',500000),('calls',0)]:
        with pytest.raises(AttributeError):setattr(low,name,value)
    with pytest.raises(ValueError,match='Fresh'):select_pair(m,candidates,baseline,low)


def test_failed_partition_preparation_still_consumes_publication_claim():
    m=law(partition=(-math.inf,0.,math.inf));budget=Budget(BudgetPolicy(max_cells=1))
    candidates,baseline=pair_inputs()
    assert select_pair(m,candidates,baseline,budget).status=='BOTH_CAP_BASELINE'
    assert budget.calls==0 and budget.cells==0
    with pytest.raises(ValueError,match='Fresh'):select_pair(m,candidates,baseline,budget)


def test_forced_private_policy_tamper_detected_before_mass_work():
    # Deliberate bypass of frozen dataclass only tests the integrity digest;
    # this is not a claim of a Python security sandbox.
    budget=Budget(BudgetPolicy(max_calls=5));object.__setattr__(budget.policy,'max_calls',500000)
    with pytest.raises(ValueError,match='identity changed'):
        law().mass(Rectangle(0.,1.,0.,1.),budget)
    assert budget.calls==budget.cells==budget.intersections==budget.diagnostic_bytes==0
