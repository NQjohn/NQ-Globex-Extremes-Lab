"""Independent audit tests with invented donor payloads; no fit/cache reads."""
import copy
import dataclasses
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.models.correlated_renderer_v55 import CorrelatedRendererV55, FixedSamples
from src.models.smooth_rectangle_v12 import SmoothRectangle

spec=importlib.util.spec_from_file_location('v55_independent_audit',Path(__file__).resolve().parents[1]/'scripts/audit_correlated_renderer_v55.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


def fixture(control=False):
    current={'session':'2022-01-04','cutoff':pd.Timestamp('2022-01-04T05:00Z'),'mode':'midnight',
             'anchor':15000.,'atr':100.,'observed':(15020.,14980.),'features':{'x':.2}}
    history=[{'session':'2022-01-03','end':pd.Timestamp('2022-01-03T22:00Z')}]
    y=np.array([[-1e-12,0.],[.2,0.],[0.,.3],[.1,.2],[.4,.6],[.8,.5]])
    w=np.array([.1,.1,.1,.2,.2,.3]);prob=np.array([.1,.1,.1,.7])
    meta={'training_latest_end':history[0]['end'],'model_fit_cutoff':current['cutoff'],
          'training_samples':1,'calibration_samples':0,'fallback':False}
    payload=(y,w,prob,meta)
    baseline=SmoothRectangle(['x'],'scott');baseline.model=FixedSamples(payload)
    pair={cap:baseline.forecast(history,current,cap) for cap in audit.CAPS}
    model=CorrelatedRendererV55(['x'],correlated=not control);model.model=FixedSamples(payload)
    new={cap:model.forecast(history,current,cap) for cap in reversed(audit.CAPS)}
    return y,w,current,model.audit(current['session'],current['cutoff']),pair,new


@pytest.mark.parametrize('control',[False,True])
def test_complete_synthetic_publication_independent_audit(control):
    y,w,current,sidecar,pair,new=fixture(control)
    result=audit.audit_publication(y,w,current,sidecar,pair,new,control=control)
    assert result['readiness'] is False
    assert result['identity'] is control
    if not control:
        assert set(result['caps'])==set(audit.CAPS)
        assert all(r['contender_count']>=1 and r['oracle'] for r in result['caps'].values())


def test_geometry_and_rho_do_not_call_producer_helpers(monkeypatch):
    y,w,current,sidecar,pair,new=fixture()
    def forbidden(*args,**kwargs):raise AssertionError('Producer helper called by audit')
    monkeypatch.setattr('src.models.correlated_renderer_v55.legacy_spec',forbidden)
    monkeypatch.setattr('src.models.correlated_renderer_v55.weighted_rho',forbidden)
    audit.audit_publication(y,w,current,sidecar,pair,new)


@pytest.mark.parametrize('kind',['support','rho','grid','errors','winner','atomic','zone','lineage','geometry'])
def test_source_grid_decision_or_forecast_tamper_invalidates_whole_publication(kind):
    y,w,current,sidecar,pair,new=fixture();sidecar=audit.safe(sidecar)
    if kind=='support':sidecar['ordered_donors'][0][0]+=.1
    elif kind=='rho':sidecar['rho']+=.1
    elif kind=='grid':sidecar['caps']['W2']['scores'][0][0]+=.1
    elif kind=='errors':sidecar['caps']['W1']['series_errors'][0][0]+=.01
    elif kind=='winner':sidecar['decision']['caps'][1]['winner']['index']=[0,0]
    elif kind=='atomic':sidecar['decision']['use_original022_for_both']=True
    elif kind=='zone':new['W1']['hod_zone']=(1.,2.)
    elif kind=='lineage':sidecar['original_lineage']['training_latest_end']='2030-01-01T00:00Z'
    else:sidecar['caps']['W2']['scott_bands'][0]+=.01
    with pytest.raises(audit.AuditFailure):audit.audit_publication(y,w,current,sidecar,pair,new)


def test_all_potential_winners_include_low_ranked_uncertain_cell_and_touching():
    result=audit.contender_test([[.6,.59,.1]],[[0.,0.,.6]])
    assert result['resolved'] is False
    assert result['quad_candidates']==[(0,0),(0,2)]
    touching=audit.contender_test([[0.,2*audit.FP]],[[0.,0.]])
    assert not touching['resolved']


def test_unresolved_full_grid_quadratures_every_potential_contender(monkeypatch):
    y,w,current,sidecar,pair,new=fixture()
    from src.models.correlated_renderer_v55 import legacy_spec
    from src.numerics.correlated_selection_v55 import evaluate_publication,evaluate_cap
    # Invented one-cap duplicate candidates, leaving the other cap intact.
    geom={cap:legacy_spec(y,w,current,cap) for cap in audit.CAPS}
    source_spec=geom['W2'][0]
    tied=dataclasses.replace(source_spec,x_starts=np.array([0.,0.]),y_starts=np.array([0.,0.]),other_state_scores=np.zeros((2,2)))
    decision=evaluate_publication({'W1':geom['W1'][0],'W2':tied},sidecar['rho'])
    assert not decision.caps[1].winner.resolved
    score,error=evaluate_cap(tied,sidecar['rho'])
    check=audit.contender_test(score,error.total_analytic_error_bound)
    assert len(check['quad_candidates'])==4
    oracle=audit.oracle_cells(tied,sidecar['rho'],check['quad_candidates'])
    assert {r['index'] for r in oracle}=={(0,0),(0,1),(1,0),(1,1)}


def test_oracle_keeps_quad_and_omitted_tail_budgets_and_positive_margin(monkeypatch):
    spec=audit.CapInput(np.array([0.]),np.array([0.]),.3,np.array([[.2,.3]]),np.array([.4,.6]),np.array([.4]),np.zeros((1,1)))
    def invented(x,y,rho):return (.5,1e-10,1e-12) if np.isinf(x[1]) else (.2,2e-10,2e-12)
    monkeypatch.setattr(audit,'original_event_integral',invented)
    item=audit.oracle_cells(spec,.5,[(0,0)])[0]
    assert item['value']==pytest.approx(.16)
    assert item['estimated_quad_error']==pytest.approx(.4*3e-10/(.5-1e-10-1e-12),rel=1e-14)
    assert item['omitted_tail_error']==pytest.approx(.4*3e-12/(.5-1e-10-1e-12),rel=1e-14)
    monkeypatch.setattr(audit,'original_event_integral',lambda *args:(.1,.2,0.))
    with pytest.raises(audit.AuditFailure,match='denominator'):audit.oracle_cells(spec,.5,[(0,0)])


def test_original_event_oracle_remote_interval_and_failure_diagnostics(monkeypatch):
    value,error,tail=audit.original_event_integral((-1e6,1e6),(-1e6,1e6),-.95)
    assert value==pytest.approx(1.,abs=2e-13) and error>=0 and tail>0
    monkeypatch.setattr(audit,'quad',lambda *args,**kwargs:(0.,0.,{},'invented failure'))
    with pytest.raises(audit.AuditFailure,match='QUADPACK'):audit.original_event_integral((-1.,1.),(-1.,1.),.5)


def test_preflight_rejects_before_any_cache_decode(monkeypatch,tmp_path):
    def forbidden(*args,**kwargs):raise AssertionError('No source/fit/file access allowed')
    monkeypatch.setattr(Path,'read_bytes',forbidden)
    monkeypatch.setattr(audit.subprocess,'check_output',forbidden)
    with pytest.raises(audit.AuditFailure,match='Full final freeze'):audit.preflight('813dead',tmp_path/'missing.json')


def test_private_outputs_exclusive_and_sidecar_integrity(tmp_path):
    path=tmp_path/'audit.json';audit.write_once(path,{'hash':'synthetic'})
    with pytest.raises(FileExistsError):audit.write_once(path,{'hash':'changed'})
    sidecar=tmp_path/'sidecar.jsonl';sidecar.write_text('{"audit":{},"audit_sha256":"bad"}\n')
    with pytest.raises(audit.AuditFailure,match='hash'):audit.load_sidecar(sidecar)


@pytest.mark.parametrize('field',['support_sha256','candidate_sha256','analytic_error_sha256'])
def test_every_declared_grid_support_error_hash_is_verified(field):
    y,w,c,s,b,n=fixture();s=audit.safe(s);s['caps']['W1'][field]='0'*64
    with pytest.raises(audit.AuditFailure,match='hash'):audit.audit_publication(y,w,c,s,b,n)


@pytest.mark.parametrize('kind',['probability','legacy_meta','correlation_meta','source_identity','extra_cap','missing_cap','degree','support_count','state3_mass','state3_count'])
def test_published_metadata_and_exact_cap_schema_cannot_be_tampered(kind):
    y,w,c,s,b,n=fixture();s=audit.safe(s);identity=None
    if kind=='probability':n['W1']['state_probabilities']=np.ones(4)/4
    elif kind=='legacy_meta':n['W1']['metadata']['effective_support']+=1
    elif kind=='correlation_meta':n['W2']['metadata']['correlated_renderer_v55']['rho']+=.1
    elif kind=='source_identity':identity='0'*64
    elif kind=='extra_cap':s['decision']['caps'].append(copy.deepcopy(s['decision']['caps'][0]))
    elif kind=='missing_cap':s['caps'].pop('W2')
    elif kind=='degree':s['decision']['caps'][0]['order']+=1
    elif kind=='support_count':s['support_count']+=1
    elif kind=='state3_mass':s['state3_mass']+=.1
    else:s['state3_positive_weight_donors']+=1
    with pytest.raises(audit.AuditFailure):audit.audit_publication(y,w,c,s,b,n,expected_source_identity=identity)


def test_unreproduced_numerical_reason_cannot_justify_baseline_fallback():
    y,w,c,s,b,n=fixture();s=audit.safe(s);s['decision']='recoverable_numerical_failure_original022_both';s['numerical_error']='invented failure'
    with pytest.raises(audit.AuditFailure,match='not independently reproducible'):audit.audit_publication(y,w,c,s,b,b)


@pytest.mark.parametrize('change',['nanosecond','naive','future_feature','NaT_feature'])
def test_independent_clock_and_feature_guards(change):
    y,w,c,s,b,n=fixture()
    if change=='nanosecond':c['cutoff']+=pd.Timedelta('1ns')
    elif change=='naive':c['cutoff']=c['cutoff'].tz_localize(None)
    elif change=='future_feature':c['feature_source_latest']=c['cutoff']+pd.Timedelta('1ns')
    else:c['feature_source_latest']=pd.NaT
    with pytest.raises(audit.AuditFailure):audit.audit_publication(y,w,c,s,b,n)


def test_implementation_only_preflight_stops_before_any_artifact_read(monkeypatch,tmp_path):
    monkeypatch.setattr(audit,'ROOT',tmp_path)
    config={'implementation_only':True};raw=json.dumps(config).encode()
    path=tmp_path/'configs/midnight_correlated_renderer_v55.json';path.parent.mkdir();path.write_bytes(raw)
    monkeypatch.setattr(audit.subprocess,'check_output',lambda *args,**kwargs:raw)
    with pytest.raises(audit.AuditFailure,match='Implementation-only'):audit.preflight('a'*40,tmp_path/'no_binding.json')


def test_all1551_missing_cli_preserved_with_no_samples_or_fit(monkeypatch,tmp_path):
    """Full CLI control flow on invented metadata, never a market cache."""
    monkeypatch.setattr(audit,'ROOT',tmp_path)
    dates=list(pd.bdate_range('2017-01-03',periods=514))+list(pd.bdate_range('2019-01-01',periods=1551))
    examples=[]
    for day in dates:
        cut=day.tz_localize('America/New_York').tz_convert('UTC')
        row={'session':day.date().isoformat(),'cutoff':cut.isoformat(),'end':(cut+pd.Timedelta('17h')).isoformat(),
             'feature_source_latest':None,'mode':'midnight','valid':False,'training_valid':False,'features':{}}
        examples.extend([row,dict(row,mode='globex_open')])
    paths=audit.expected_artifacts()
    for path in paths.values():(tmp_path/path).parent.mkdir(parents=True,exist_ok=True)
    (tmp_path/paths['input']).write_text(json.dumps(examples))
    (tmp_path/paths['groups']).write_text('{"synthetic": ["x"]}')
    for role,path in paths.items():
        if role.startswith('original_') or role.endswith('_W1') or role.endswith('_W2'):
            (tmp_path/path).write_text(json.dumps([{'session':day.date().isoformat(),'hod_zone':None,'lod_zone':None} for day in dates[514:]]))
        elif role.endswith('_sidecar'):(tmp_path/path).write_text('')
    cfg={'feature_sets':{'deviations':['synthetic']}}
    monkeypatch.setattr(audit,'preflight',lambda *args:(cfg,paths,{'synthetic_only':True}))
    class NoFit:
        def __init__(self,*args,**kwargs):self.month=None
        def samples(self,*args):raise AssertionError('Missing publications cannot query/fit')
    monkeypatch.setattr('src.models.extension_distributions.MonthlyDistribution',NoFit)
    audit.main(['--final-freeze','a'*40,'--bindings','synthetic'])
    result=json.loads((tmp_path/'results/CORRELATED_RENDERER_V55_INDEPENDENT_AUDIT.json').read_text())
    assert result['audit_passed'] is True and result['attempted']==1551
    assert result['predictive_metrics_computed']==0


@pytest.mark.parametrize('axis',['x','y','both'])
@pytest.mark.parametrize('stream',['original_uniform','additional_random'])
def test_independent_constant_axis_exact_mathematical_degeneracy(axis,stream):
    rng=np.random.default_rng(552)
    for n in range(2,21):
        w=rng.uniform(.1,1,n) if stream=='original_uniform' else rng.random(n)
        w/=w.sum();y=np.tile([.1,.2],(n,1))
        if axis=='x':y[:,1]=np.linspace(.1,.9,n)
        elif axis=='y':y[:,0]=np.linspace(.1,.9,n)
        assert audit.rebuild_rho(y,w)==0.


def test_recorded_zero_route_after_independent_last_bit_agreement(monkeypatch):
    y,w,c,s,b,n=fixture();s=audit.safe(s);s['rho']=0.;s['decision']='rho_zero_original022_identity'
    monkeypatch.setattr(audit,'rebuild_rho',lambda *args:1e-16)
    assert audit.audit_publication(y,w,c,s,b,b)['identity'] is True
    s['rho']=1e-16;s['decision']='invalid_nonzero_decision'
    monkeypatch.setattr(audit,'rebuild_rho',lambda *args:0.)
    with pytest.raises(audit.AuditFailure,match='Missing nonzero decision'):audit.audit_publication(y,w,c,s,b,b)


def test_zero_route_requires_its_exact_predeclared_reason():
    y,w,c,s,b,n=fixture(True);s['decision']='invented zero reason'
    with pytest.raises(audit.AuditFailure,match='zero-route decision'):audit.audit_publication(y,w,c,s,b,b,control=True)


@pytest.mark.parametrize('rho',[-.95,-.4,.4,.95])
@pytest.mark.parametrize('mass',[.01,.65,1.])
def test_independent_adaptive_degree_is_fixed_and_covers_budget(rho,mass):
    n=audit.expected_order(rho,mass);m=.25+np.arcsin(rho)/(2*np.pi)
    q=np.exp(-72)/(12*np.sqrt(2*np.pi));t=abs(rho)**(n+1)
    assert mass*(t/2)/(m-2*q-t/4)+mass*6*q/(m-2*q)<=1e-10


def preflight_fixture(monkeypatch,tmp_path):
    monkeypatch.setattr(audit,'ROOT',tmp_path)
    paths=audit.expected_artifacts();raw=b'{"invented_metadata_only":true}\n';digest=audit.sha(raw)
    required=['scripts/audit_correlated_renderer_v55.py','tests/test_audit_correlated_renderer_v55.py',
              'src/models/correlated_renderer_v55.py','src/numerics/correlated_selection_v55.py',
              'src/numerics/correlated_kernel_v55r1.py','src/numerics/correlated_kernel_v55.py',
              'src/models/smooth_rectangle_v12.py','src/models/extension_distributions.py',
              'scripts/run_correlated_renderer_v55.py','experiments/run_extensions_v7.py','src/cli.py',
              'results/CORRELATED_RENDERER_V55_CONSTANT_AXIS_INCIDENT.json',
              'docs/CORRELATED_RENDERER_V55_AUDIT_PROTOCOL.md','docs/CORRELATED_RENDERER_V55_STATISTICAL_PROTOCOL.md']
    for path in list(paths.values())+required:
        file=tmp_path/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(raw)
    cfg={'implementation_only':False,'python_version':'synthetic','package_versions':{k:'synthetic' for k in ['numpy','scipy','scikit-learn','pandas','threadpoolctl']},
         'experiment_id':'EXP-20261126-062','holdout_start':'2025-01-01','evaluation_start':'2019-01-01','evaluation_end':'2024-12-31',
         'width_models':['W1','W2'],'train_window':504,'min_train':60,'frozen_source_sha256':{k:digest for k in required},
         'feature_input_sha256':digest,'feature_groups_working_sha256':digest,'feature_manifest_sha256':digest,
         'reference_manifest':paths['reference_manifest'],'reference_manifest_sha256':digest,
         'reference_journal_sha256':{paths['original_'+c]:digest for c in audit.CAPS}}
    config=tmp_path/'configs/midnight_correlated_renderer_v55.json';config.parent.mkdir(exist_ok=True)
    config.write_text(json.dumps(cfg))
    binding={'freeze_commit':'a'*40,'config_sha256':audit.sha(config.read_bytes()),'artifact_sha256':{p:digest for p in paths.values()}}
    bind_path=tmp_path/'bindings.json';bind_path.write_text(json.dumps(binding))
    frozen={path:(tmp_path/path).read_bytes() for path in required+['configs/midnight_correlated_renderer_v55.json']}
    monkeypatch.setattr(audit.subprocess,'check_output',lambda args,**kwargs:frozen[args[-1].split(':',1)[1]])
    monkeypatch.setattr(audit.platform,'python_version',lambda:'synthetic')
    monkeypatch.setattr(audit.importlib.metadata,'version',lambda name:'synthetic')
    return cfg,binding,bind_path,config,frozen,paths


def test_complete_hash_preflight_only_reads_metadata_and_opaque_bytes(monkeypatch,tmp_path):
    cfg,binding,path,config,frozen,paths=preflight_fixture(monkeypatch,tmp_path)
    got,actual,_=audit.preflight('a'*40,path)
    assert got==cfg and actual==paths
    # The fake input is not a dataset: passing proves it was hashed, not decoded.
    assert json.loads((tmp_path/paths['input']).read_bytes())=={'invented_metadata_only':True}


@pytest.mark.parametrize('kind',['reference_pin','source_hash','artifact_hash','dependency','missing_required_code'])
def test_preflight_rejects_frozen_reference_and_environment_tamper_before_decode(monkeypatch,tmp_path,kind):
    cfg,binding,path,config,frozen,paths=preflight_fixture(monkeypatch,tmp_path)
    if kind=='reference_pin':cfg['reference_journal_sha256'][paths['original_W1']]='0'*64
    elif kind=='source_hash':(tmp_path/'src/models/correlated_renderer_v55.py').write_text('changed synthetic source')
    elif kind=='artifact_hash':(tmp_path/paths['input']).write_text('changed synthetic artifact')
    elif kind=='dependency':monkeypatch.setattr(audit.importlib.metadata,'version',lambda name:'different')
    else:cfg['frozen_source_sha256'].pop('scripts/audit_correlated_renderer_v55.py')
    if kind in ('reference_pin','missing_required_code'):
        config.write_text(json.dumps(cfg));frozen['configs/midnight_correlated_renderer_v55.json']=config.read_bytes()
        binding['config_sha256']=audit.sha(config.read_bytes());path.write_text(json.dumps(binding))
    with pytest.raises(audit.AuditFailure):audit.preflight('a'*40,path)
