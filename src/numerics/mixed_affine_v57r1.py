"""Invented-parameter mixed law only; not a learned conditional flow.

All bounds are engineering FP screening bounds, never validated enclosures.
"""
from dataclasses import dataclass,field
from fractions import Fraction
import hashlib
import math
from scipy.special import log_ndtr
from src.numerics.positive_spline_v57r2 import RationalQuadraticSpline

EPS=2.220446049250313e-16
FP=64*EPS
LEVEL='ENGINEERING_FP_CHECKED_NOT_CERTIFIED'


class Unresolved(ArithmeticError):pass


def endpoint(value):
    if type(value) not in (int,float,Fraction):raise ValueError('Explicit numeric endpoint required')
    if isinstance(value,Fraction):return value
    value=float(value)
    if math.isnan(value):raise ValueError('NaN endpoint')
    return value if math.isinf(value) else Fraction.from_float(value)


@dataclass(frozen=True)
class Rectangle:
    h_lower:float
    h_upper:float
    l_lower:float
    l_upper:float

    def __post_init__(self):
        if any(type(v) not in (int,float) for v in (self.h_lower,self.h_upper,self.l_lower,self.l_upper)):
            raise ValueError('Explicit numeric rectangle scalars required')
        values=tuple(float(v) for v in (self.h_lower,self.h_upper,self.l_lower,self.l_upper))
        if any(math.isnan(v) for v in values) or values[0]>values[1] or values[2]>values[3]:
            raise ValueError('Ordered non-NaN rectangle required')
        for key,v in zip(('h_lower','h_upper','l_lower','l_upper'),values):object.__setattr__(self,key,v)


@dataclass(frozen=True)
class AffineLaw:
    spline:RationalQuadraticSpline
    slope:Fraction=field(init=False,repr=False)
    shift:Fraction=field(init=False,repr=False)

    def __post_init__(self):
        if type(self.spline) is not RationalQuadraticSpline:raise ValueError('Explicit frozen scalar spline required; no callbacks')
        s=self.spline;F=Fraction.from_float;d=F(s.derivatives[0])
        if any(F(v)!=d for v in s.derivatives) or any(F(b)-F(a)!=d*(F(v)-F(u)) for a,b,u,v in zip(s.y,s.y[1:],s.x,s.x[1:])):
            raise ValueError('Exact global affinity required')
        object.__setattr__(self,'slope',d);object.__setattr__(self,'shift',F(s.y[0])-d*F(s.x[0]))

    def positive_bounds(self,lower,upper):
        if upper<=0 or lower==upper:return None
        lower=max(lower,0.)
        a=-math.inf if lower==0 else (Fraction.from_float(math.log(lower))-self.shift)/self.slope
        b=math.inf if upper==math.inf else (Fraction.from_float(math.log(upper))-self.shift)/self.slope
        if lower>0 and upper<math.inf and a==b:
            width=math.log1p((upper-lower)/lower)
            if not math.isfinite(width) or width<=0:raise Unresolved('Unrepresentable original log width')
            b=a+Fraction.from_float(width)/self.slope
        if not a<b:raise Unresolved('Ambiguous transformed original bounds')
        return a,b


@dataclass(frozen=True)
class BudgetPolicy:
    max_calls:int=500000
    max_cells:int=4096
    max_bytes:int=64*1024*1024
    def __post_init__(self):
        if any(type(v) is not int or v<=0 for v in (self.max_calls,self.max_cells,self.max_bytes)) or self.max_calls>500000 or self.max_cells>4096 or self.max_bytes>64*1024*1024:
            raise ValueError('Fixed synthetic ceilings may only be lowered')

@dataclass
class _Counters:
    calls:int=0
    cells:int=0
    intersections:int=0
    diagnostic_bytes:int=0


class Budget:
    """Trusted local work context; policy is immutable, counters private."""
    __slots__=('_policy','_policy_sha','_counters','_law_identity','_claimed')

    def __init__(self,policy=None):
        policy=BudgetPolicy() if policy is None else policy
        if type(policy) is not BudgetPolicy:raise ValueError('Explicit immutable budget policy required')
        policy.__post_init__()
        object.__setattr__(self,'_policy',policy)
        object.__setattr__(self,'_policy_sha',hashlib.sha256(repr(policy).encode()).hexdigest())
        object.__setattr__(self,'_counters',_Counters())
        object.__setattr__(self,'_law_identity',None)
        object.__setattr__(self,'_claimed',False)

    def __setattr__(self,name,value):raise AttributeError('Budget policy/bindings/counters are read-only')
    @property
    def policy(self):return self._policy
    @property
    def policy_sha256(self):return self._policy_sha
    @property
    def calls(self):return self._counters.calls
    @property
    def cells(self):return self._counters.cells
    @property
    def intersections(self):return self._counters.intersections
    @property
    def diagnostic_bytes(self):return self._counters.diagnostic_bytes
    @property
    def max_calls(self):return self.policy.max_calls
    @property
    def max_cells(self):return self.policy.max_cells
    @property
    def max_bytes(self):return self.policy.max_bytes

    def verify(self):
        if type(self.policy) is not BudgetPolicy or hashlib.sha256(repr(self.policy).encode()).hexdigest()!=self.policy_sha256:
            raise ValueError('Budget policy identity changed')
        self.policy.__post_init__()
        if any(type(v) is not int or v<0 for v in (self.calls,self.cells,self.intersections,self.diagnostic_bytes)):
            raise ValueError('Invalid work counters')
        if self.calls>self.max_calls or self.cells>self.max_cells or self.diagnostic_bytes>self.max_bytes:
            raise ValueError('Work counters exceed immutable policy')

    def claim_publication(self):
        self.verify()
        if self._claimed or self._law_identity is not None or any((self.calls,self.cells,self.intersections,self.diagnostic_bytes)):
            raise ValueError('Fresh unclaimed shared BOTH-cap context required')
        object.__setattr__(self,'_claimed',True)

    def prepare(self,law):
        self.verify();identity=hashlib.sha256(repr(law).encode()).hexdigest()
        if self._law_identity is not None:
            if self._law_identity!=identity:raise ValueError('Work context belongs to another law')
            return
        cells=len(law.l_cells)
        if cells>self.max_cells or cells*4096>self.max_bytes:
            raise Unresolved('Partition certification budget exhausted')
        self._counters.cells=cells;self._counters.diagnostic_bytes=cells*4096
        object.__setattr__(self,'_law_identity',identity)

    def call(self):
        self.verify()
        if self.calls>=self.max_calls:raise Unresolved('Shared BOTH-cap scalar budget exhausted')
        self._counters.calls+=1

    def intersect(self):
        self.verify();self._counters.intersections+=1

    def record(self):
        self.verify()
        if self.diagnostic_bytes+4096>self.max_bytes:raise Unresolved('Diagnostic accounting ceiling exhausted')
        self._counters.diagnostic_bytes+=4096


@dataclass(frozen=True)
class MassResult:
    estimate:float|None
    lower:float
    upper:float
    status:str
    route:str
    analytic_error:float=0.
    omitted_tail_error:float=0.
    fp_allowance:float=0.
    normalization_drift:float=0.
    scalar_calls:int=0
    reason:str|None=None
    evidence_level:str=LEVEL
    components:tuple=()
    routes_used:tuple=()
    supplied_total:Fraction=Fraction(1)
    measure_kind:str='APPROXIMATELY_NORMALIZED_SUPPLIED_WEIGHT_MEASURE'


def result(value,analytic=0.,fp=0.,route='normal_log_difference',drift=0.,calls=0,components=(),routes=(),supplied_total=Fraction(1)):
    if not all(math.isfinite(v) and v>=0 for v in (value,analytic,fp,drift)) or value>1+drift+analytic+fp:
        raise Unresolved('Invalid finite probability arithmetic')
    error=analytic+fp+drift
    upper=value+error
    if not math.isfinite(upper):raise Unresolved('Unrepresentable screening upper bound')
    return MassResult(value,max(0.,value-error),upper,'RESOLVED',route,analytic,0.,fp,drift,calls,
                      components=tuple(components),routes_used=tuple(sorted(set(routes))),supplied_total=supplied_total)


def normal_mass(a,b,budget):
    budget.call()
    if a>b:raise Unresolved('Reversed normal bounds')
    if a==b:return result(0.,route='exact_empty')
    if a==-math.inf and b==math.inf:return result(1.,route='exact_full')
    try:x=float(a);y=float(b)
    except OverflowError as exc:raise Unresolved('Normal endpoint overflow') from exc
    if (math.isfinite(x) and not math.isfinite(y) and b!=math.inf) or (not math.isfinite(x) and a!=-math.inf):
        raise Unresolved('Nonrepresentable finite normal endpoint')
    hi,lo=(float(log_ndtr(-x)),float(log_ndtr(-y))) if x>=0 else (float(log_ndtr(y)),float(log_ndtr(x)))
    if x==y or hi==lo or (math.isfinite(hi) and math.isfinite(lo) and hi-lo<=FP*max(1.,abs(hi),abs(lo))):
        if not isinstance(a,Fraction) or not isinstance(b,Fraction):raise Unresolved('Unresolved infinite normal tail')
        width=float(b-a)
        if not math.isfinite(width) or width<=0 or width>1:raise Unresolved('Narrow normal width outside domain')
        mid=x+width/2;E=abs(mid)*width/2+(width/2)**2/2
        if not math.isfinite(E) or E>1e-10:raise Unresolved('Narrow normal variation exceeds domain')
        value=math.exp(math.log(width)-mid*mid/2-math.log(2*math.pi)/2)
        analytic=value*math.expm1(E)
        return result(value,analytic,FP,'affine_narrow_variation')
    if hi==-math.inf:raise Unresolved('Unresolved normal underflow')
    return result(math.exp(hi)*(-math.expm1(lo-hi)),fp=FP)


def product(a,b):
    value=a.estimate*b.estimate
    analytic=a.analytic_error*b.estimate+b.analytic_error*a.estimate+a.analytic_error*b.analytic_error
    bound=max(abs(value-a.lower*b.lower),abs(a.upper*b.upper-value))
    return value,analytic,max(0.,bound-analytic)+FP


@dataclass(frozen=True)
class MixedLaw:
    probabilities:tuple
    h_axis:AffineLaw
    l_axis:AffineLaw
    h_interior:AffineLaw
    partition:tuple
    l_cells:tuple
    normalization_drift:float=field(init=False)
    supplied_total:Fraction=field(init=False)

    def __post_init__(self):
        if any(type(v) not in (tuple,list) for v in (self.probabilities,self.partition,self.l_cells)):
            raise ValueError('Explicit finite parameter sequences required')
        if any(type(v) not in (int,float) for v in self.probabilities):raise ValueError('Explicit probability scalars required')
        p=tuple(float(v) for v in self.probabilities)
        if len(p)!=4 or any(not math.isfinite(v) or v<0 for v in p) or math.fsum(p)!=1.:
            raise ValueError('Four nonnegative unrenormalized probabilities must float-sum to1')
        partition=tuple(endpoint(v) for v in self.partition);cells=tuple(self.l_cells)
        if len(partition)<2 or partition[0]!=-math.inf or partition[-1]!=math.inf or any(a>=b for a,b in zip(partition,partition[1:])) or any(not isinstance(v,Fraction) for v in partition[1:-1]) or len(cells)!=len(partition)-1:
            raise ValueError('Complete ordered finite explicit partition required')
        if any(type(v) is not AffineLaw for v in (self.h_axis,self.l_axis,self.h_interior,*cells)):
            raise ValueError('Only explicit affine laws; no callback or nonaffine cells')
        if len(cells)>4096:raise ValueError('Partition cell ceiling exceeded')
        object.__setattr__(self,'probabilities',p);object.__setattr__(self,'partition',partition);object.__setattr__(self,'l_cells',cells)
        drift=abs(sum(map(Fraction.from_float,p))-1)
        object.__setattr__(self,'normalization_drift',float(drift))
        object.__setattr__(self,'supplied_total',sum(map(Fraction.from_float,p)))

    def mass(self,rectangle,budget):
        if type(rectangle) is not Rectangle or type(budget) is not Budget:raise ValueError('Explicit immutable rectangle and shared budget required')
        before=budget.calls
        try:
            budget.prepare(self);budget.record()
            return self._mass(rectangle,budget,before)
        except (Unresolved,OverflowError,ZeroDivisionError) as exc:
            return MassResult(None,0.,float(self.supplied_total)+FP+self.normalization_drift,'UNRESOLVED','rejected',
                              fp_allowance=FP,normalization_drift=self.normalization_drift,
                              scalar_calls=budget.calls-before,reason=str(exc),supplied_total=self.supplied_total)

    def _mass(self,r,budget,before):
        p=self.probabilities;terms=[];anal=[];fps=[];components=[0.,0.,0.,0.];routes=[];inside=[]
        hzero=r.h_lower<=0<=r.h_upper;lzero=r.l_lower<=0<=r.l_upper
        if p[0]:components[0]=p[0]*int(hzero and lzero);terms.append(components[0])
        for state,(weight,law,lower,upper,atom) in enumerate(((p[1],self.h_axis,r.h_lower,r.h_upper,lzero),(p[2],self.l_axis,r.l_lower,r.l_upper,hzero)),1):
            if weight and atom:
                interval=law.positive_bounds(lower,upper)
                m=result(0.,route='exact_empty') if interval is None else normal_mass(*interval,budget)
                terms.append(weight*m.estimate);anal.append(weight*m.analytic_error);fps.append(weight*m.fp_allowance)
                components[state]=weight*m.estimate;routes.append(m.route)
        if p[3]:
            h=self.h_interior.positive_bounds(r.h_lower,r.h_upper)
            if h is not None:
                for left,right,law in zip(self.partition,self.partition[1:],self.l_cells):
                    budget.intersect()
                    a=max(left,h[0]);b=min(right,h[1])
                    if a>=b:continue
                    l=law.positive_bounds(r.l_lower,r.l_upper)
                    if l is None:continue
                    mh=normal_mass(a,b,budget);ml=normal_mass(*l,budget)
                    value,error,fp=product(mh,ml)
                    terms.append(p[3]*value);anal.append(p[3]*error);fps.append(p[3]*fp)
                    inside.append(p[3]*value);routes.extend((mh.route,ml.route))
        components[3]=math.fsum(inside)
        return result(math.fsum(terms),math.fsum(anal),math.fsum(fps)+FP,'mixed_atom_axes_partition',self.normalization_drift,budget.calls-before,components,routes,self.supplied_total)


@dataclass(frozen=True)
class CapDecision:
    cap:str
    masses:tuple
    winner:int|None


@dataclass(frozen=True)
class PairedDecision:
    status:str
    selected:tuple
    caps:tuple
    snapshot_sha256:str
    counts:tuple
    reason:str|None
    evidence_level:str=LEVEL

    def for_cap(self,cap):
        if cap not in ('W1','W2'):raise ValueError('Unknown cap')
        return self.selected[0 if cap=='W1' else 1]


def select_pair(law,candidates,baseline,budget=None):
    """Atomic invented baseline pair; all contender bounds are engineering only."""
    if type(law) is not MixedLaw or type(candidates) is not dict or set(candidates)!= {'W1','W2'} or type(baseline) is not dict or set(baseline)!={'W1','W2'}:
        raise ValueError('Exact BOTH-cap inputs required')
    menus=tuple(tuple(candidates[cap]) for cap in ('W1','W2'));base=tuple(baseline[cap] for cap in ('W1','W2'))
    if any(not menu for menu in menus) or sum(map(len,menus))>4802 or any(type(r) is not Rectangle for r in (*base,*(r for m in menus for r in m))):
        raise ValueError('Immutable explicit candidate/baseline rectangles required')
    budget=Budget() if budget is None else budget
    if type(budget) is not Budget:raise ValueError('Explicit budget context required')
    budget.claim_publication()
    snapshot=(law,menus,base,budget.policy,budget.policy_sha256,(0,0,0,0))
    identity=hashlib.sha256(repr(snapshot).encode()).hexdigest()
    decisions=[];chosen=[];reason=None;cap=None;masses=[]
    try:
        budget.prepare(law)
        for cap,menu in zip(('W1','W2'),menus):
            masses=[]
            for r in menu:
                m=law.mass(r,budget);masses.append(m)
                if m.status!='RESOLVED':raise Unresolved(m.reason)
            winner=max(range(len(masses)),key=lambda i:masses[i].estimate)
            strict=all(i==winner or masses[winner].lower>m.upper for i,m in enumerate(masses))
            decisions.append(CapDecision(cap,tuple(masses),winner if strict else None))
            if not strict:reason='All-contender engineering intervals overlap'
            chosen.append(menu[winner])
    except Unresolved as exc:
        reason=str(exc)
        if cap is not None and not any(d.cap==cap for d in decisions):
            decisions.append(CapDecision(cap,tuple(masses),None))
    budget.verify()
    if hashlib.sha256(repr((law,menus,base,budget.policy,budget.policy_sha256,(0,0,0,0))).encode()).hexdigest()!=identity:raise ValueError('Immutable publication snapshot changed')
    status='ENGINEERING_RESOLVED' if reason is None and len(decisions)==2 else 'BOTH_CAP_BASELINE'
    counts=(('scalar_calls',budget.calls),('cells',budget.cells),('intersections',budget.intersections),('diagnostic_bytes',budget.diagnostic_bytes))
    return PairedDecision(status,tuple(chosen) if status=='ENGINEERING_RESOLVED' else base,tuple(decisions),identity,counts,reason)
