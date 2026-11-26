"""Invented latent supports only; no historical source or price data."""
from datetime import datetime, timezone
import hashlib
import json
from types import SimpleNamespace
from pathlib import Path
import sys

import numpy as np
import pytest

from scripts import run_fed_policy_context_v54 as transport


class Fake:
    def __init__(self):
        self.model = SimpleNamespace(columns=['invented'])
        self.y = np.array([[0., .2], [.3, .4]])
        self.w = np.array([.4, .6])
        self.prob = np.array([0., 0., .4, .6])
        self.meta = {'training_samples': 2, 'calibration_samples': 0, 'training_latest_end': datetime(2020, 1, 1, tzinfo=timezone.utc), 'model_fit_cutoff': datetime(2020, 1, 1, tzinfo=timezone.utc), 'fallback': False}
    def forecast(self, *args):
        return {'unchanged': True}


def current():
    return {'session': '2020-01-02', 'cutoff': datetime(2020, 1, 2, tzinfo=timezone.utc)}


def test_support_is_hash_only_durable_before_return_and_once_for_both_caps(tmp_path):
    path = tmp_path/'support.jsonl'
    model = transport.SupportTransport(Fake(), 'fed_values', path)
    assert model.forecast([], current(), 'W2') == {'unchanged': True}
    raw = path.read_bytes()
    record = json.loads(raw)
    assert record['schema'] == 'FED_POLICY_SUPPORT_V54'
    expected = np.ascontiguousarray(model.wrapped.y, dtype='<f8').tobytes(order='C')
    assert record['latent']['y'] == {'shape': [2, 2], 'dtype': '<f8', 'sha256': hashlib.sha256(expected).hexdigest()}
    encoded = json.dumps(record['latent'], sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    assert record['latent_sha256'] == hashlib.sha256(encoded).hexdigest()
    model.forecast([], current(), 'W1')
    assert path.read_bytes() == raw and b'\r\n' not in raw
    with pytest.raises(FileExistsError):
        transport.SupportTransport(Fake(), 'fed_values', path)


def test_changed_latent_state_rejected_before_second_cap_return(tmp_path):
    model = transport.SupportTransport(Fake(), 'fed_values', tmp_path/'support.jsonl')
    model.forecast([], current(), 'W1')
    model.wrapped.w[:] = [.5, .5]
    with pytest.raises(ValueError, match='Latent source changed'):
        model.forecast([], current(), 'W2')


def test_current_truth_not_accessed_by_transport(tmp_path):
    class Poison:
        def __float__(self):
            raise AssertionError('Current truth read')
        def __reduce__(self):
            raise AssertionError('Current truth serialized')
    row = current()
    row.update(hod=Poison(), lod=Poison())
    model = transport.SupportTransport(Fake(), 'fed_values', tmp_path/'support.jsonl')
    model.forecast([], row, 'W1')


def test_nonfinite_support_stops_before_a_record_or_forecast_escapes(tmp_path):
    fake = Fake()
    fake.y[0, 0] = np.nan
    path = tmp_path/'support.jsonl'
    model = transport.SupportTransport(fake, 'fed_values', path)
    with pytest.raises(ValueError, match='Nonfinite'):
        model.forecast([], current(), 'W1')
    assert path.read_bytes() == b''


@pytest.mark.parametrize('field,value', [('raw_prices',[1.,2.]), ('training_samples',True),
 ('calibration_samples',-1), ('fallback','false'), ('training_latest_end',None),
 ('training_latest_end',datetime(2020,1,1)), ('model_fit_cutoff',datetime(2030,1,1,tzinfo=timezone.utc))])
def test_source_metadata_is_closed_typed_and_causal(tmp_path,field,value):
    fake=Fake();fake.meta[field]=value
    path=tmp_path/'support.jsonl';model=transport.SupportTransport(fake,'fed_values',path)
    with pytest.raises(ValueError):model.forecast([],current(),'W1')
    assert path.read_bytes()==b''


def test_implementation_gate_before_any_feature_access(tmp_path, monkeypatch):
    config = tmp_path/transport.CONFIG
    config.parent.mkdir()
    config.write_bytes(b'{"implementation_only":true,"global_source_audit_passed":false}')
    monkeypatch.setattr(transport, 'ROOT', tmp_path)
    monkeypatch.setattr(transport.subprocess, 'check_output', lambda *a, **k: config.read_bytes())
    with pytest.raises(ValueError, match='gate remains closed'):
        transport.preflight(transport.CONFIG, 'a'*40)


def complete_preflight_fixture(tmp_path,monkeypatch,global_passed=True,conditional_passed=True):
    """Metadata and opaque bytes only; no real cache or model fitting."""
    monkeypatch.setattr(transport,'ROOT',tmp_path)
    def put(name,value):
        file=tmp_path/name;file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(value if isinstance(value,bytes) else json.dumps(value).encode())
        return {'path':name,'sha256':transport.sha(file.read_bytes())}
    qa=put('results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json',{
        'schema':'FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54','global_audit_passed':global_passed,
        'conditional_r1_documentary_review_passed':conditional_passed,'evidence_level':transport.LEVEL,
        'source_audit_freeze':'c'*40,'counts':{'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551}})
    report=put('results/FED_POLICY_CONTEXT_V54_INDEPENDENT_AUDIT.json',{
        'schema':'FED_POLICY_CONTEXT_INDEPENDENT_AUDIT_V54','audit_passed':True,'errors':[],
        'freeze_commit':'b'*40,'global_verification_sha256':qa['sha256'],'evidence_level':transport.LEVEL,
        'counts':{'rows':4130,'midnight_rows':2065,'globex_rows':2065,'training_midnights':514,'validation_rows':1551,
                  'all_legacy_fields_and_cutoffs_preserved':True},'fits':0,'scores':0,'production_allowed':False})
    binding=put('data/manifests/fed_policy_context_feature_audit_bindings_v54.json',{'metadata_only_fixture':True})
    features=put('data/processed/fed_policy_context_examples_v54.json',b'{"opaque_feature_payload":true}')
    manifest=put('data/manifests/fed_policy_context_features_v54.json',{'metadata_only_fixture':True})
    groups=put('configs/fed_policy_context_feature_groups_v54.json',{'metadata_only_fixture':True})
    refs={}
    for cap in ('W1','W2'):
        descriptor=put('data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_'+cap+'_journal.json',b'{"opaque_original_reference":true}')
        refs[descriptor['path']]=descriptor['sha256']
    ref=put('data/manifests/EXP-20261125-022.json',{'journals':[{'file':p,'sha256':d} for p,d in refs.items()]})
    required=getattr(transport,'REQUIRED_CODE',{'scripts/run_fed_policy_context_v54.py','src/models/fed_policy_context_v54.py'})
    code={name:put(name,b'fixed synthetic code')['sha256'] for name in required}
    cfg={'feature_sets':transport.FEATURE_SETS,'feature_columns':transport.FEATURE_COLUMNS,
         'model_factories':json.loads(json.dumps(transport.FACTORIES)),
         'implementation_only':False,'global_source_audit_passed':True,'experiment_id':transport.EXP,
         'evaluation_start':'2019-01-01','evaluation_end':'2024-12-31','holdout_start':'2025-01-01',
         'width_models':['W1','W2'],'train_window':504,'min_train':60,'methods_by_mode':{'midnight':transport.METHODS},
         'promote_to_production':False,'control_predictive_mass_abs_tolerance':1e-12,'python_version':sys.version.split()[0],
         'package_versions':{k:'synthetic' for k in ['numpy','scipy','pandas','scikit-learn','threadpoolctl']},
         'frozen_code_hashes':code,'external_verification':qa,'feature_audit':report,
         'feature_audit_bindings':binding,'source_phase_a_freeze':'b'*40,
         'feature_input':features['path'],'feature_input_sha256':features['sha256'],
         'feature_manifest':manifest['path'],'feature_manifest_sha256':manifest['sha256'],
         'feature_groups_file':groups['path'],'feature_groups_sha256':groups['sha256'],
         'reference_manifest':ref['path'],'reference_manifest_sha256':ref['sha256'],'reference_journal_sha256':refs}
    put(transport.CONFIG,cfg)
    frozen={name:(tmp_path/name).read_bytes() for name in list(code)+[transport.CONFIG]}
    monkeypatch.setattr(transport.subprocess,'check_output',lambda args,**kwargs:frozen[args[-1].split(':',1)[1]])
    monkeypatch.setattr(transport.importlib.metadata,'version',lambda name:'synthetic')
    from scripts import audit_fed_policy_context_v54 as source_audit
    source_inputs={'global_verification':qa,'features':features,'feature_manifest':manifest,'feature_groups':groups}
    source_state={'freeze_commit':'b'*40,'inputs':source_inputs}
    source_qa=json.loads((tmp_path/qa['path']).read_bytes())
    calls=[]
    def source_preflight(root,path,digest):
        calls.append((root,path,digest));return source_state,source_qa
    monkeypatch.setattr(source_audit,'preflight',source_preflight)
    return cfg,frozen,source_state,source_qa,calls


def test_full_positive_preflight_keeps_feature_and_reference_payloads_opaque(tmp_path,monkeypatch):
    cfg,_,_,_,calls=complete_preflight_fixture(tmp_path,monkeypatch)
    loads=json.loads
    forbidden={(tmp_path/cfg['feature_input']).read_bytes()}
    forbidden.update((tmp_path/p).read_bytes() for p in cfg['reference_journal_sha256'])
    def decode(raw,*args,**kwargs):
        assert raw not in forbidden,'Price or journal payload decoded by transport preflight'
        return loads(raw,*args,**kwargs)
    monkeypatch.setattr(transport.json,'loads',decode)
    assert transport.preflight(transport.CONFIG,'a'*40)==cfg and len(calls)==1


@pytest.mark.parametrize('global_passed,conditional_passed',[(False,True),(1,True),(True,False),(True,'true')])
def test_external_literal_qa_rejects_before_feature_bytes_or_source_preflight(tmp_path,monkeypatch,global_passed,conditional_passed):
    cfg,_,_,_,calls=complete_preflight_fixture(tmp_path,monkeypatch,global_passed,conditional_passed)
    original=Path.read_bytes;forbidden=(tmp_path/cfg['feature_input']).resolve()
    def read(file):
        assert file.resolve()!=forbidden,'Feature bytes read before literal QA gate'
        return original(file)
    monkeypatch.setattr(Path,'read_bytes',read)
    with pytest.raises(ValueError,match='not admitted'):transport.preflight(transport.CONFIG,'a'*40)
    assert not calls


@pytest.mark.parametrize('kind',['code','features','original_reference'])
def test_declared_hash_drift_stops_before_runner_payload_decode(tmp_path,monkeypatch,kind):
    cfg,_,_,_,_=complete_preflight_fixture(tmp_path,monkeypatch)
    name=(next(iter(cfg['frozen_code_hashes'])) if kind=='code' else cfg['feature_input'] if kind=='features' else next(iter(cfg['reference_journal_sha256'])))
    (tmp_path/name).write_bytes(b'changed invented bytes')
    with pytest.raises(ValueError,match='drift'):transport.preflight(transport.CONFIG,'a'*40)


@pytest.mark.parametrize('kind',['result','manifest','journal','support'])
def test_any_prior_attempt_refuses_implicit_resume(tmp_path,monkeypatch,kind):
    cfg,_,_,_,_=complete_preflight_fixture(tmp_path,monkeypatch)
    name={'result':f'results/{transport.EXP}.json','manifest':f'data/manifests/{transport.EXP}.json',
          'journal':f'data/processed/{transport.EXP}_invented_journal.json',
          'support':f'data/processed/{transport.EXP}_fed_values_support.jsonl'}[kind]
    file=tmp_path/name;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(b'prior attempt')
    with pytest.raises(FileExistsError):transport.preflight(transport.CONFIG,'a'*40)


@pytest.mark.parametrize('kind',['qa_path','audit_path','bindings_path','package','code','reference','qa_binding','freeze_binding','feature_binding','qa_content'])
def test_complete_gate_rejects_missing_roles_or_cross_binding_drift(tmp_path,monkeypatch,kind):
    cfg,frozen,binding,qa,_=complete_preflight_fixture(tmp_path,monkeypatch)
    if kind.endswith('_path'):
        role={'qa_path':'external_verification','audit_path':'feature_audit','bindings_path':'feature_audit_bindings'}[kind]
        cfg[role]['path']=cfg['feature_input']
    elif kind=='package':cfg['package_versions'].pop('scipy')
    elif kind=='code':cfg['frozen_code_hashes'].pop(next(iter(transport.REQUIRED_CODE)))
    elif kind=='reference':cfg['reference_journal_sha256'].pop(next(iter(transport.REFERENCES)))
    elif kind=='qa_binding':binding['inputs']['global_verification']={'path':'different','sha256':'0'*64}
    elif kind=='freeze_binding':binding['freeze_commit']='d'*40
    elif kind=='feature_binding':binding['inputs']['features']={'path':cfg['feature_input'],'sha256':'0'*64}
    elif kind=='qa_content':qa['extra']='changed returned QA'
    raw=json.dumps(cfg).encode();(tmp_path/transport.CONFIG).write_bytes(raw);frozen[transport.CONFIG]=raw
    with pytest.raises(ValueError):transport.preflight(transport.CONFIG,'a'*40)


@pytest.mark.parametrize('kind',['factory','columns','groups'])
def test_exact_control_and_feature_mapping_required(tmp_path,monkeypatch,kind):
    cfg,frozen,_,_,_=complete_preflight_fixture(tmp_path,monkeypatch)
    if kind=='factory':cfg['model_factories']['fed_blank']['kwargs']['kind']='values'
    elif kind=='columns':cfg['feature_columns']=list(reversed(cfg['feature_columns']))
    else:cfg['feature_sets']={'fed_policy_context':['base','fed_policy_context']}
    raw=json.dumps(cfg).encode();(tmp_path/transport.CONFIG).write_bytes(raw);frozen[transport.CONFIG]=raw
    with pytest.raises(ValueError,match='feature/control mapping'):transport.preflight(transport.CONFIG,'a'*40)
