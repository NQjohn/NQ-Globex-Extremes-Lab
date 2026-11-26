"""Invented rows/support only. Never call the real audit or fit a forest."""
from datetime import date,timedelta
import ast
import copy
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
import pandas as pd
import pytest

from scripts import audit_fed_policy_predictions_v54 as audit
from src.models.smooth_rectangle_v12 import SmoothRectangle


def row(day,valid=True):
    cut=pd.Timestamp(day+'T00:00:00',tz='America/New_York')
    return dict(session=day,mode='midnight',cutoff=cut,end=cut+pd.Timedelta(hours=17),
      valid=valid,training_valid=True,anchor=15000.,atr=100.,observed=(15010.,14990.),hod=15100.,lod=14900.,
      feature_source_latest=pd.Timestamp('2018-01-02T00:00:00-05:00'),fed_policy_global_audit_passed=True,
      fed_policy_available_at='2018-01-02T00:00:00-05:00',fed_policy_active_target_available_at='2018-01-02T00:00:00-05:00',
      fed_policy_last_change_date='2018-01-01',features=dict(zip(['x',*audit.FIELDS],[.25,1.,7.75,float((date.fromisoformat(day)-date(2018,1,1)).days)])))


class Source:
    def __init__(self,columns):self.columns=columns;self.month=None;self.calls=[]
    def samples(self,history,current):
        self.calls.append((history,current));self.month=current['session'][:7]
        return (np.array([[.1,.2],[.3,0.],[0.,.2]]),np.array([.4,.3,.3]),np.array([0.,.3,.3,.4]),
          dict(training_samples=len(history),training_latest_end=history[-1]['end'],model_fit_cutoff=current['cutoff'],
               calibration_samples=0,fallback=False))


def groups():return {**{g:[] for g in audit.GROUPS},'base':['x'],'fed_policy_context':audit.FIELDS}


def persisted(source,method,cap,*,reference=False):
    saved={k:audit.safe(v) for k,v in source.items() if k!='features' and not (reference and k.startswith('fed_policy_'))}
    saved.update(model_family='smooth_scott' if reference else method,
        feature_set='smooth_scott__deviations' if reference else method+'__fed_policy_context',
        feature_groups=audit.GROUPS[:-1] if reference else audit.GROUPS)
    h,l=source['observed']
    saved['true_extension_state']=None if source['hod'] is None or source['lod'] is None else (
        int((source['hod']-h)/source['atr']>1e-9)+2*int((l-source['lod'])/source['atr']>1e-9))
    return saved


def missing(source,method,cap,*,reference=False):
    saved=persisted(source,method,cap,reference=reference)
    saved.update(hod_zone=None,lod_zone=None)
    return saved


def fixtures():
    history=[row(str(date(2018,6,1)+timedelta(days=i))) for i in range(180)]
    data=[*history,row('2019-01-03'),row('2019-02-04')]
    columns=['x',*audit.FIELDS];journals={(m,c):[] for m in audit.METHODS for c in audit.CAPS}
    references={c:[] for c in audit.CAPS};supports={m:{} for m in audit.METHODS}
    for method in audit.METHODS:
        for idx in range(180,182):
            current=data[idx];past=[audit.independent_mask(r,method,columns)[0] for r in data[:idx]]
            query,cols=audit.independent_mask(current,method,columns,current=True)
            payload=Source(cols).samples(past,query)
            latent,digest=audit.latent_signature(cols,payload)
            supports[method][(current['session'],current['cutoff'].tz_convert('UTC').isoformat())]={
                'latent':latent,'latent_sha256':digest}
            original=SmoothRectangle(cols,'scott');original.model=audit.Snapshot(payload)
            for cap in audit.CAPS:
                prediction=original.forecast(past,query,cap)
                saved=persisted(current,method,cap)
                saved.update({k:audit.safe(v) for k,v in prediction.items() if k!='metadata'})
                saved.update(audit.safe(prediction['metadata']),session=current['session'])
                saved.update(hod=current['hod'],lod=current['lod'])
                if method=='fed_baseline':
                    ref=copy.deepcopy(saved)
                    ref={k:v for k,v in ref.items() if not k.startswith('fed_policy_')}
                    ref.update(persisted(current,None,cap,reference=True))
                    references[cap].append(ref)
                saved.update(fed_policy_context_mode=method.removeprefix('fed_'),
                    fed_policy_evidence_level='conditional_R1_dated_documentary',fed_policy_visual_verification='PENDING',
                    fed_policy_historical_receipts_certified=False,control_mass_abs_tolerance=1e-12)
                journals[(method,cap)].append(saved)
    return data,journals,references,supports


@pytest.mark.parametrize('method',audit.METHODS)
def test_masks_are_independent_exact_and_current_truth_not_copied(method):
    original=row('2019-01-03');original['hod']=object();original['lod']=object()
    masked,cols=audit.independent_mask(original,method,['x',*audit.FIELDS],current=True)
    assert 'hod' not in masked and 'lod' not in masked and 'valid' not in masked and 'training_valid' not in masked
    if method=='fed_baseline':assert cols==['x'] and masked['features']=={'x':.25}
    else:
        expected={'fed_blank':[0.,0.,0.],'fed_quality':[1.,0.,0.],
                  'fed_values':[original['features'][k] for k in audit.FIELDS]}[method]
        assert [masked['features'][k] for k in audit.FIELDS]==expected
    assert original['features'][audit.FIELDS[1]]==7.75


def test_four_fresh_sources_eight_journals_two_months_support_and_baseline():
    data,journals,references,supports=fixtures();instances=[]
    def factory(columns):
        instance=Source(columns);instances.append(instance);return instance
    result=audit.replay(data,groups(),journals,references,supports,factory,
        lambda columns:SmoothRectangle(columns,'scott'),expected_sessions=2,expected_monthly=8)
    assert result['audit_passed'] and result['comparisons']==16 and result['baseline_reference_rows']==4
    assert result['monthly_reconstructions']==8 and len(instances)==4
    assert all(len(instance.calls)==2 for instance in instances)
    assert instances[0].columns==['x']
    assert all(instance.columns==['x',*audit.FIELDS] for instance in instances[1:])


@pytest.mark.parametrize('tamper',['zone','mass','state','scott','support','missing','month','extra_support'])
def test_any_mismatch_invalidates_candidate_without_replacing_predictions(tamper):
    data,journals,references,supports=fixtures()
    if tamper=='zone':journals[('fed_values','W1')][0]['hod_zone'][0]+=.25
    elif tamper=='mass':journals[('fed_values','W1')][0]['predictive_rectangle_mass']+=2e-12
    elif tamper=='state':journals[('fed_quality','W2')][0]['state_probabilities'][0]=1.
    elif tamper=='scott':journals[('fed_values','W1')][0]['effective_support']+=1.
    elif tamper=='support':next(iter(supports['fed_values'].values()))['latent_sha256']='0'*64
    elif tamper=='missing':journals[('fed_blank','W1')][0]['hod_zone']=None
    elif tamper=='extra_support':supports['fed_values'][('2024-01-01','bad')]={}
    original=copy.deepcopy(journals)
    result=audit.replay(data,groups(),journals,references,supports,Source,
        lambda columns:SmoothRectangle(columns,'scott'),expected_sessions=2,expected_monthly=7 if tamper=='month' else 8)
    assert not result['audit_passed'] and result['errors']
    assert journals==original


def test_only_absolute_mass_tolerance_no_relative_or_zone_tolerance():
    _,journals,_,_=fixtures();saved=copy.deepcopy(journals[('fed_values','W1')][0])
    expected={k:copy.deepcopy(saved[k]) for k in ('hod_zone','lod_zone','width_cap','state_probabilities','predictive_rectangle_mass')}
    expected['metadata']={k:saved[k] for k in ('training_latest_end','model_fit_cutoff','effective_support')}
    saved['predictive_rectangle_mass']+=5e-13
    audit.compare_forecast(saved,expected,'fed_values')
    saved['predictive_rectangle_mass']+=2e-12
    with pytest.raises(audit.AuditFailure):audit.compare_forecast(saved,expected,'fed_values')


def test_canonical_support_little_endian_shapes_and_integrity():
    payload=(np.array([[1.,2.]],dtype='>f8'),np.array([1.]),np.array([0.,0.,0.,1.]),{})
    latent,digest=audit.latent_signature(['invented'],payload)
    assert latent['y']=={'dtype':'<f8','shape':[1,2],'sha256':hashlib.sha256(struct.pack('<dd',1.,2.)).hexdigest()}
    item=dict(schema='FED_POLICY_SUPPORT_V54',method='fed_values',session='2019-01-03',cutoff='2019-01-03T00:00-05:00',
              latent=latent,latent_sha256=digest)
    raw=json.dumps(item)
    assert len(audit.support_records(raw,'fed_values'))==1
    with pytest.raises(audit.AuditFailure):audit.support_records(raw+'\n'+raw,'fed_values')
    item['latent']['columns']=['changed']
    with pytest.raises(audit.AuditFailure):audit.support_records(json.dumps(item),'fed_values')


def test_all_missing_sessions_remain_in_every_denominator_without_source_or_fit():
    data=[row('2019-01-03',False),row('2019-02-04',False)]
    journals={(m,c):[missing(r,m,c) for r in data] for m in audit.METHODS for c in audit.CAPS}
    class NoSource:
        month=None
        def samples(self,*unused):pytest.fail('No source or fit permitted')
    result=audit.replay(data,groups(),journals,{c:[missing(r,None,c,reference=True) for r in data] for c in audit.CAPS},
        {m:{} for m in audit.METHODS},lambda columns:NoSource(),lambda columns:pytest.fail('No renderer'),
        expected_sessions=2,expected_monthly=0)
    assert result['audit_passed'] and result['comparisons']==16 and result['baseline_reference_rows']==4


def test_actual_all1551_denominator_fake_cohort_with_no_source_calls():
    data=[row(str(date(2017,1,1)+timedelta(days=i)),False) for i in range(514)]
    data += [row(str(date(2019,1,1)+timedelta(days=i)),False) for i in range(1551)]
    for item in data:item['training_valid']=False
    evaluation=data[514:]
    for item in evaluation[:23]:item['hod']=None
    class Forbidden:
        month=None
        def samples(self,*args):pytest.fail('No source sample/fit allowed')
    result=audit.replay(data,groups(),{(m,c):[missing(r,m,c) for r in evaluation] for m in audit.METHODS for c in audit.CAPS},
        {c:[missing(r,None,c,reference=True) for r in evaluation] for c in audit.CAPS},{m:{} for m in audit.METHODS},lambda cols:Forbidden(),
        lambda cols:pytest.fail('No renderer'),expected_monthly=0,expected_nonmissing=0,expected_unknown=23)
    assert result['audit_passed'] and result['comparisons']==12408 and result['baseline_reference_rows']==3102
    assert result['missing_forecast_rows']==12408 and set(result['unknown_targets_by_journal'].values())=={23}


def test_gate_rejects_missing_hash_before_file_or_payload_access(monkeypatch,tmp_path):
    monkeypatch.setattr(Path,'read_bytes',lambda *args:pytest.fail('File read before binding guard'))
    with pytest.raises(audit.AuditFailure):audit.preflight(tmp_path,'unused',None)


def test_no_producer_model_or_transport_imports():
    tree=ast.parse(Path(audit.__file__).read_text())
    imports=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert 'src.models.fed_policy_context_v54' not in imports
    assert 'scripts.run_fed_policy_context_v54' not in imports


def preflight_fixture(tmp_path,monkeypatch):
    import scripts.audit_fed_policy_context_v54 as feature_gate
    expected=audit.paths();roles={};blobs={}
    def save(relative,value):
        raw=json.dumps(value,sort_keys=True).encode();target=tmp_path/relative
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);return audit.sha(raw)
    for role,relative in expected.items():roles[role]={'path':relative,'sha256':save(relative,{'synthetic_opaque':role})}
    phase={'scripts/audit_fed_policy_context_v54.py':Path(feature_gate.__file__).read_bytes()}
    phase.update({f'docs/synthetic_phase_{i}.md':b'invented phase metadata' for i in range(15)})
    for relative,raw in {**phase,**{p:b'invented frozen code' for p in audit.REQUIRED_CODE if p not in phase}}.items():
        target=tmp_path/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        blobs[relative]=raw
    code={p:audit.sha(raw) for p,raw in blobs.items()}
    qa={'schema':'FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54','global_audit_passed':True,
        'conditional_r1_documentary_review_passed':True,'evidence_level':'conditional dated-primary-text documentary support'}
    roles['source_qa']['sha256']=save(expected['source_qa'],qa)
    fa={'schema':'FED_POLICY_CONTEXT_INDEPENDENT_AUDIT_V54','audit_passed':True,'errors':[],
        'freeze_commit':audit.PHASE_A,'global_verification_sha256':roles['source_qa']['sha256'],
        'counts':{'rows':4130,'midnight_rows':2065,'training_midnights':514,'validation_rows':1551},
        'private_audit_sha256':roles['private_feature_audit']['sha256'],'evidence_level':qa['evidence_level']}
    roles['feature_audit']['sha256']=save(expected['feature_audit'],fa)
    roles['manifest']['sha256']=save(expected['manifest'],{'code_files_sha256':{p:code[p] for p in phase}})
    roles['reference_manifest']['sha256']=save(expected['reference_manifest'],{'journals':
        [{'file':expected['reference_'+c],'sha256':roles['reference_'+c]['sha256']} for c in audit.CAPS]+
        [{'file':'data/processed/half_scott_'+c+'.json','sha256':'f'*64} for c in audit.CAPS]})
    cfg={'implementation_only':False,'global_source_audit_passed':True,'experiment_id':audit.EXP,
        'evaluation_start':'2019-01-01','evaluation_end':'2024-12-31','holdout_start':'2025-01-01',
        'width_models':list(audit.CAPS),'train_window':504,'min_train':60,
        'methods_by_mode':{'midnight':list(audit.METHODS)},'feature_sets':{'fed_policy_context':audit.GROUPS},
        'feature_columns':audit.FIELDS,'control_predictive_mass_abs_tolerance':1e-12,'promote_to_production':False,
        'expected_all_eligible_sessions':1551,'primary_comparison':'fed_values minus fed_quality',
        'control_zones_ticks_caps_support_weights_exact':True,'source_phase_a_freeze':audit.PHASE_A,
        'python_version':'invented','package_versions':dict.fromkeys(['numpy','scipy','scikit-learn','pandas','threadpoolctl'],'invented'),
        'frozen_code_hashes':code,'model_factories':{m:{'module':'src.models.fed_policy_context_v54',
          'class':'FedPolicyContextRectangle','kwargs':{'kind':m.removeprefix('fed_')}} for m in audit.METHODS},
        'external_verification':roles['source_qa'],'feature_audit':roles['feature_audit'],
        'feature_audit_bindings':roles['feature_audit_bindings'],
        'feature_input':expected['features'],'feature_manifest':expected['manifest'],'feature_groups_file':expected['groups'],
        'reference_manifest':expected['reference_manifest'],
        'reference_journal_sha256':{expected['reference_'+c]:roles['reference_'+c]['sha256'] for c in audit.CAPS}}
    for field,role in [('feature_input_sha256','features'),('feature_manifest_sha256','manifest'),
                      ('feature_groups_sha256','groups'),('reference_manifest_sha256','reference_manifest')]:cfg[field]=roles[role]['sha256']
    config_sha=save(audit.CONFIG,cfg);blobs[audit.CONFIG]=(tmp_path/audit.CONFIG).read_bytes()
    binding={'schema':'FED_POLICY_PREDICTION_AUDIT_BINDINGS_V54','final_freeze':'a'*40,
             'config':{'path':audit.CONFIG,'sha256':config_sha},'frozen_code_hashes':code,'inputs':roles}
    name='data/manifests/synthetic_prediction_binding.json';digest=save(name,binding)
    monkeypatch.setattr(audit.platform,'python_version',lambda:'invented')
    monkeypatch.setattr(audit.importlib.metadata,'version',lambda package:'invented')
    monkeypatch.setattr(audit.subprocess,'check_output',lambda cmd,**kw:blobs[cmd[-1].split(':',1)[1]])
    seen=[]
    monkeypatch.setattr(feature_gate,'preflight',lambda *args:seen.append(args))
    return name,digest,cfg,binding,blobs,seen,save


def test_positive_complete_preflight_checks_metadata_only_and_keeps_phase_a_gate(tmp_path,monkeypatch):
    name,digest,cfg,binding,_,seen,_=preflight_fixture(tmp_path,monkeypatch)
    original=audit.load_bound
    def metadata_only(root,item):
        assert item['path'] not in [audit.paths()[r] for r in ['parent','features',*['fed_values_'+c for c in audit.CAPS]]]
        return original(root,item)
    monkeypatch.setattr(audit,'load_bound',metadata_only)
    result,roles,_=audit.preflight(tmp_path,name,digest)
    assert result==cfg and seen==[(tmp_path,roles['feature_audit_bindings']['path'],roles['feature_audit_bindings']['sha256'])]
    assert len([k for k in binding['inputs'] if k.endswith('_support')])==4


@pytest.mark.parametrize('kind',['implementation','qa','feature_audit','role_path','role_hash','reference_pin','config_circular'])
def test_preflight_rejects_invalid_gate_before_any_payload_decode(tmp_path,monkeypatch,kind):
    name,_,cfg,binding,blobs,seen,save=preflight_fixture(tmp_path,monkeypatch)
    if kind=='implementation':cfg['implementation_only']=True
    elif kind=='qa':
        qa=json.loads((tmp_path/audit.paths()['source_qa']).read_bytes());qa['global_audit_passed']=1
        binding['inputs']['source_qa']['sha256']=save(audit.paths()['source_qa'],qa)
        cfg['external_verification']=binding['inputs']['source_qa']
    elif kind=='feature_audit':
        fa=json.loads((tmp_path/audit.paths()['feature_audit']).read_bytes());fa['audit_passed']=False
        binding['inputs']['feature_audit']['sha256']=save(audit.paths()['feature_audit'],fa)
        cfg['feature_audit']=binding['inputs']['feature_audit']
    elif kind=='role_path':binding['inputs']['features']['path']='data/processed/unrelated.json'
    elif kind=='role_hash':binding['inputs']['features']['sha256']='0'*64
    elif kind=='reference_pin':cfg['reference_journal_sha256'][audit.paths()['reference_W1']]='0'*64
    else:cfg['frozen_code_hashes'][audit.CONFIG]='0'*64
    binding['config']['sha256']=save(audit.CONFIG,cfg);blobs[audit.CONFIG]=(tmp_path/audit.CONFIG).read_bytes()
    digest=save(name,binding)
    with pytest.raises(audit.AuditFailure):audit.preflight(tmp_path,name,digest)
    assert not seen


@pytest.mark.parametrize('method',audit.METHODS)
@pytest.mark.parametrize('field,value',[
    ('cutoff','2030-01-01T00:00:00-05:00'),('mode','globex_open'),
    ('model_family','wrong_method'),('feature_set','wrong_set'),('feature_groups',['base']),
    ('width_model','W2'),('valid',False),('training_valid',False),('future_hod',123.)])
def test_persisted_identity_false_accepts_now_globally_fail(method,field,value):
    data,journals,references,supports=fixtures()
    if field=='future_hod':
        for r in data:r['future_hod']=5.
        for rows in journals.values():
            for r in rows:r['future_hod']=5.
        for rows in references.values():
            for r in rows:r['future_hod']=5.
    journals[(method,'W1')][0][field]=value
    result=audit.replay(data,groups(),journals,references,supports,Source,
        lambda c:SmoothRectangle(c,'scott'),expected_sessions=2,expected_monthly=8)
    assert not result['audit_passed'] and result['errors']


def test_equivalent_persisted_timestamps_are_semantic_not_literal_strings():
    data,journals,references,supports=fixtures()
    for rows in [*journals.values(),*references.values()]:
        for saved in rows:
            for field in ('cutoff','end','feature_source_latest'):
                saved[field]=pd.Timestamp(saved[field]).tz_convert('UTC').isoformat()
    result=audit.replay(data,groups(),journals,references,supports,Source,
        lambda c:SmoothRectangle(c,'scott'),expected_sessions=2,expected_monthly=8)
    assert result['audit_passed']


@pytest.mark.parametrize('field,value',[('cutoff','2030-01-01T00:00:00-05:00'),('mode','globex_open'),
    ('model_family','fed_baseline'),('feature_set','fed_baseline__fed_policy_context'),
    ('feature_groups',audit.GROUPS),('width_model','W2')])
def test_original022_reference_identity_is_also_strict(field,value):
    data,journals,references,supports=fixtures();references['W1'][0][field]=value
    result=audit.replay(data,groups(),journals,references,supports,Source,
        lambda c:SmoothRectangle(c,'scott'),expected_sessions=2,expected_monthly=8)
    assert not result['audit_passed']


def test_original_reference_uses_unenriched_parent_source_latest():
    data,journals,references,supports=fixtures()
    parent=[{k:copy.deepcopy(v) for k,v in r.items() if not k.startswith('fed_policy_')} for r in data]
    for r in parent:r['feature_source_latest']=pd.Timestamp('2018-01-01T00:00:00-05:00')
    for rows in references.values():
        for r in rows:r['feature_source_latest']='2018-01-01T00:00:00-05:00'
    result=audit.replay(data,groups(),journals,references,supports,Source,
        lambda c:SmoothRectangle(c,'scott'),expected_sessions=2,expected_monthly=8,parent_data=parent)
    assert result['audit_passed']


@pytest.mark.parametrize('fault',['missing','duplicate','wrong_sha'])
def test_public022_manifest_must_uniquely_bind_selected_scott_journals(tmp_path,monkeypatch,fault):
    name,_,cfg,binding,blobs,seen,save=preflight_fixture(tmp_path,monkeypatch)
    role=binding['inputs']['reference_manifest'];manifest=json.loads((tmp_path/role['path']).read_bytes())
    if fault=='missing':manifest['journals']=manifest['journals'][1:]
    elif fault=='duplicate':manifest['journals'].append(copy.deepcopy(manifest['journals'][0]))
    else:manifest['journals'][0]['sha256']='0'*64
    role['sha256']=save(role['path'],manifest);cfg['reference_manifest_sha256']=role['sha256']
    binding['config']['sha256']=save(audit.CONFIG,cfg);blobs[audit.CONFIG]=(tmp_path/audit.CONFIG).read_bytes()
    digest=save(name,binding)
    with pytest.raises(audit.AuditFailure,match='Selected022 Scott'):
        audit.preflight(tmp_path,name,digest)
    assert not seen
