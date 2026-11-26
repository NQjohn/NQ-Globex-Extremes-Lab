"""Independent Fed feature audit: invented fixtures, no producer/resolver calls."""
import copy
from datetime import date
from fractions import Fraction
import json
from pathlib import Path

import pandas as pd
import pytest

from scripts import audit_fed_policy_context_v54 as audit


def fixture():
    versions=[{'id':'a','announcement_date':'2018-12-31','event_date':'2018-12-31','pair':['1','2'],'source_url':'invented-seed'},
              {'id':'b','announcement_date':'2019-01-01','event_date':'2019-01-01','pair':['2','3'],'source_url':'invented-active'}]
    parent=[];features=[];joins=[]
    for day in ('2019-01-03','2019-01-04'):
        for mode in ('globex_open','midnight'):
            original={'session':day,'mode':mode,'cutoff':day+('T00:00:00+00:00' if mode=='globex_open' else 'T05:00:00+00:00'),
                      'feature_source_latest':None,'features':{'old':8.},'valid':False,'training_valid':False,'hod':999.,'lod':-999.}
            parent.append(original);new=copy.deepcopy(original)
            new.update({k:None for k in audit.PROVENANCE})
            new.update(fed_policy_global_audit_passed=True,fed_policy_evidence_event_ids=[])
            new['features'].update(dict(zip(audit.COLUMNS,[0.,None,None])))
            if mode=='midnight':
                age=(date.fromisoformat(day)-date(2019,1,1)).days
                new['features'].update(dict(zip(audit.COLUMNS,[1.,3.,float(age)])))
                new.update(fed_policy_active_announcement_date='2019-01-01',fed_policy_active_version_event_date='2019-01-01',
                    fed_policy_last_change_date='2019-01-01',fed_policy_available_at='2019-01-02T00:00:00-05:00',
                    fed_policy_active_target_available_at='2019-01-02T00:00:00-05:00',fed_policy_evidence_latest_event_date='2019-01-01',
                    fed_policy_active_event_id='b',fed_policy_evidence_event_ids=['a','b'],fed_policy_active_source_url='invented-active',
                    feature_source_latest='2019-01-02T00:00:00-05:00')
                joins.append({'session':day,'cutoff':day+'T00:00:00-05:00','active_id':'b','announcement_date':'2019-01-01',
                    'active_version_event_date':'2019-01-01','change_date':'2019-01-01','age':age,'upper_pct':'3',
                    'available_at':'2019-01-02T00:00:00-05:00','active_target_available_at':'2019-01-02T00:00:00-05:00',
                    'evidence_latest_event_date':'2019-01-01'})
            features.append(new)
    ledger={'schema':'FED_SOURCE_CANDIDATE_VERSIONS_V54','readiness':False,'errors':[],'versions':versions,'joins':joins}
    counts={'parent_rows':4,'midnight_rows':2,'training_midnights':0,'validation_rows':2,'versions':2,'announcements':2}
    return parent,features,ledger,counts


def check(parent,features,ledger,counts):
    return audit.audit_features(parent,features,ledger,global_audit_passed=True,
        conditional_r1_documentary_review_passed=True,expected_counts=counts)


def test_independent_exact_features_both_modes_and_utc_ny_cutoff_preserved():
    p,f,l,c=fixture();result=check(p,f,l,c)
    assert result['rows']==4 and result['midnight_rows']==2 and result['globex_rows']==2
    assert result['all_legacy_fields_and_cutoffs_preserved'] is True
    assert f[1]['cutoff']==p[1]['cutoff']=='2019-01-03T05:00:00+00:00'


@pytest.mark.parametrize('passed,conditional',[(False,True),(None,True),(1,True),('true',True),(True,False),(True,1)])
def test_literal_gates_before_any_iteration_or_payload_access(passed,conditional):
    class Poison:
        def __len__(self):raise AssertionError('Rows touched before approval')
        def __getitem__(self,k):raise AssertionError('Ledger touched before approval')
    with pytest.raises(audit.AuditFailure):audit.audit_features(Poison(),Poison(),Poison(),
        global_audit_passed=passed,conditional_r1_documentary_review_passed=conditional)


@pytest.mark.parametrize('kind',['upper','age','flag','globex','cutoff_repr','old_field','old_feature','active_url','evidence_ids','available','legacy_latest','join','extra_feature'])
def test_feature_provenance_or_legacy_tamper_fails_globally(kind):
    p,f,l,c=fixture()
    if kind in ('upper','age','flag'):f[1]['features'][audit.COLUMNS[{'flag':0,'upper':1,'age':2}[kind]]]+=1
    elif kind=='globex':f[0]['features'][audit.COLUMNS[1]]=0.
    elif kind=='cutoff_repr':f[1]['cutoff']='2019-01-03T00:00:00-05:00'
    elif kind=='old_field':f[1]['valid']=True
    elif kind=='old_feature':f[1]['features']['old']=9.
    elif kind=='active_url':f[1]['fed_policy_active_source_url']='wrong'
    elif kind=='evidence_ids':f[1]['fed_policy_evidence_event_ids']=['b']
    elif kind=='available':f[1]['fed_policy_available_at']='2019-01-01T00:00:00-05:00'
    elif kind=='legacy_latest':p[1]['feature_source_latest']='2019-01-03T05:00:01+00:00'
    elif kind=='join':l['joins'][0]['age']=77
    else:f[1]['features']['hidden_fourth']=1
    with pytest.raises(audit.AuditFailure):check(p,f,l,c)


def test_current_labels_and_validity_do_not_control_new_context():
    p,f,l,c=fixture()
    class Truth:
        def __float__(self):raise AssertionError('Current truth cast')
    for old,new in zip(p,f):
        for field in ('hod','lod'):old[field]=new[field]=Truth()
        old['valid']=new['valid']=False;old['training_valid']=new['training_valid']=False
    assert check(p,f,l,c)['midnight_rows']==2


def test_future_and_superseded_pair_payloads_remain_unread():
    class Poison(dict):
        def __getitem__(self,k):
            if k=='pair':raise AssertionError('Unselected pair read')
            return super().__getitem__(k)
    versions=[Poison(id='old',announcement_date='2018-12-31',event_date='2018-12-31',source_url='old'),
              {'id':'seed-fixed','announcement_date':'2018-12-31','event_date':'2019-01-02','source_url':'fixed','pair':['1','2']},
              {'id':'active','announcement_date':'2019-01-01','event_date':'2019-01-01','source_url':'active','pair':['2','3']},
              Poison(id='future',announcement_date='2024-12-01',event_date='2024-12-01',source_url='future')]
    values,meta,exact=audit.expected_context(versions,'2019-01-03T05:00:00Z')
    assert exact==Fraction(3) and values[audit.COLUMNS[2]]==2.
    assert meta['fed_policy_evidence_event_ids']==['active','seed-fixed']
    assert meta['fed_policy_available_at']=='2019-01-03T00:00:00-05:00'


def test_old_correction_changes_all_evidence_without_regressing_active_announcement():
    versions=[{'id':'jan','announcement_date':'2020-01-01','event_date':'2020-01-01','pair':['1','2'],'source_url':'jan'},
      {'id':'feb','announcement_date':'2020-02-01','event_date':'2020-02-01','pair':['2','3'],'source_url':'feb'},
      {'id':'mar','announcement_date':'2020-03-01','event_date':'2020-03-01','pair':['2','3'],'source_url':'mar'},
      {'id':'correction','announcement_date':'2020-02-01','event_date':'2020-04-01','pair':['1','2'],'source_url':'newfeb'}]
    values,meta,_=audit.expected_context(versions,'2020-04-02T04:00:00Z')
    assert meta['fed_policy_active_event_id']=='mar' and meta['fed_policy_last_change_date']=='2020-03-01'
    assert meta['fed_policy_available_at']=='2020-04-02T00:00:00-04:00'
    assert meta['fed_policy_active_target_available_at']=='2020-03-02T00:00:00-05:00'
    assert values[audit.COLUMNS[2]]==32.


def test_pair_lower_change_resets_age_even_when_upper_is_unchanged():
    p,f,l,c=fixture();l['versions'][0]['pair']=['1','3']
    assert check(p,f,l,c)['midnight_rows']==2


def test_unchanged_confirmation_never_resets_actual_pair_change_age():
    _,_,ledger,_=fixture()
    versions=ledger['versions']+[{'id':'hold','announcement_date':'2019-01-02','event_date':'2019-01-02','pair':['2','3'],'source_url':'hold'}]
    values,meta,_=audit.expected_context(versions,'2019-01-04T05:00:00Z')
    assert values[audit.COLUMNS[2]]==3. and meta['fed_policy_active_event_id']=='hold'
    assert meta['fed_policy_last_change_date']=='2019-01-01'


def test_raw_rational_upper_compared_exactly_before_float_feature_conversion():
    p,f,l,c=fixture();l['versions'][0]['pair']=['0','1/4'];l['versions'][1]['pair']=['0','1/3']
    for row in f:
        if row['mode']=='midnight':row['features'][audit.COLUMNS[1]]=float(Fraction(1,3))
    for join in l['joins']:join['upper_pct']='1/3'
    assert check(p,f,l,c)['midnight_rows']==2


def test_maximum_legacy_and_all_evidence_availability_and_globex_unchanged():
    p,f,l,c=fixture();p[1]['feature_source_latest']=p[1]['cutoff'];f[1]['feature_source_latest']=p[1]['cutoff']
    assert check(p,f,l,c)['all_legacy_fields_and_cutoffs_preserved']


@pytest.mark.parametrize('cutoff',['2019-01-03T05:00:00.000000001Z','2019-01-03T05:00:00','2025-01-01T05:00:00Z'])
def test_exact_clock_and_reserve_fences(cutoff):
    p,f,l,c=fixture();p[1]['cutoff']=f[1]['cutoff']=cutoff
    with pytest.raises(audit.AuditFailure):check(p,f,l,c)


def test_source_code_has_no_producer_or_original_resolver_import():
    import ast
    source=Path(audit.__file__).read_text(encoding='utf-8');tree=ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node,ast.ImportFrom):assert not (node.module or '').startswith(('src.features.fed_policy_context_v54','src.data.fed_policy_v54','scripts.build_fed_policy_context_v54'))
        if isinstance(node,ast.Name):assert node.id not in {'PolicyEvent','resolve_policy'}


def test_cli_binding_gate_rejects_before_real_source_access(tmp_path,monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError('No file access before SHA validation')
    monkeypatch.setattr(Path,'read_bytes',forbidden)
    with pytest.raises(audit.AuditFailure):audit.preflight(tmp_path,'missing.json','bad')


def test_exclusive_audit_outputs_preserve_initial_evidence(tmp_path):
    audit.write_once(tmp_path,'audit.json',{'synthetic':True})
    with pytest.raises(FileExistsError):audit.write_once(tmp_path,'audit.json',{'changed':True})


def preflight_fixture(root,monkeypatch,passed=True,conditional=True):
    def put(name,value):
        file=root/name;file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(value if isinstance(value,bytes) else json.dumps(value).encode())
        return {'path':name,'sha256':audit.sha(file.read_bytes())}
    inputs={role:put(name,{'opaque_'+role:True}) for role,name in audit.PATHS.items()}
    monkeypatch.setattr(audit,'PARENT_SHA',inputs['parent_input']['sha256'])
    evidence=put('data/raw/public_fed_v54/invented_evidence.json',{'invented':True})
    source_freeze='b'*40;feature_freeze='c'*40
    proof={'schema':'FED_SOURCE_INDEPENDENT_PROOF_V54','readiness':False,'global_audit_passed':False,
           'errors':[],'candidate_versions':77,'joins_reconstructed':2065,'private_sha256':inputs['private_ledger']['sha256'],
           'freeze_commit':source_freeze,'input_hashes':{evidence['path']:evidence['sha256']}}
    inputs['ledger_proof']=put(audit.PATHS['ledger_proof'],proof)
    inputs['required_midnights']=put(audit.PATHS['required_midnights'],{'source_sha256':{audit.PATHS['parent_input']:audit.PARENT_SHA},'rows':[{}]*2065})
    inputs['parent_manifest']=put(audit.PATHS['parent_manifest'],{'output_sha256':audit.PARENT_SHA})
    approved={inputs[role]['path']:inputs[role]['sha256'] for role in ('parent_input','private_ledger','ledger_proof','required_midnights')}
    approved[evidence['path']]=evidence['sha256']
    qa={'schema':'FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54','global_audit_passed':passed,
        'conditional_r1_documentary_review_passed':conditional,'evidence_level':audit.LEVEL,'source_audit_freeze':source_freeze,
        'counts':{'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551},'input_hashes':approved}
    inputs['global_verification']=put(audit.PATHS['global_verification'],qa)
    code={name:put(name,b'fixed synthetic source')['sha256'] for name in audit.REQUIRED_CODE}
    cfg={'implementation_only':False,'external_verification':inputs['global_verification'],'new_columns':audit.COLUMNS,'promote_to_production':False}
    code[audit.CONFIG]=put(audit.CONFIG,cfg)['sha256']
    source_roles={k:inputs[k] for k in ('parent_input','parent_manifest','parent_groups','private_ledger','ledger_proof','required_midnights','global_verification')}
    pf=put('data/manifests/fed_policy_context_synthetic_preflight.json',{'freeze_commit':feature_freeze,'inputs':source_roles,'frozen_code_hashes':code})
    manifest={'schema':'FED_POLICY_CONTEXT_FEATURES_V54','global_audit_passed':True,'source_phase_a_freeze':feature_freeze,
        'evidence_level':audit.LEVEL,'new_columns':audit.COLUMNS,'input':audit.PATHS['parent_input'],'input_sha256':audit.PARENT_SHA,
        'output':audit.PATHS['features'],'output_sha256':inputs['features']['sha256'],
        'feature_groups':audit.PATHS['feature_groups'],'feature_groups_sha256':inputs['feature_groups']['sha256'],
        'global_verification':audit.PATHS['global_verification'],'global_verification_sha256':inputs['global_verification']['sha256'],
        'approved_artifact_sha256':approved,'code_files_sha256':code,'frozen_inputs':source_roles,
        'rows':4130,'midnight_rows':2065,'globex_rows':2065,'validation_rows':1551,'fits':0,'scores':0,
        'preflight':pf['path'],'preflight_sha256':pf['sha256']}
    inputs['feature_manifest']=put(audit.PATHS['feature_manifest'],manifest)
    binding={'schema':'FED_POLICY_CONTEXT_FEATURE_AUDIT_BINDINGS_V54','freeze_commit':feature_freeze,'inputs':inputs,'frozen_code_hashes':code}
    descriptor=put('audit-bindings.json',binding)
    frozen={name:(root/name).read_bytes() for name in code}
    monkeypatch.setattr(audit.subprocess,'check_output',lambda args,**kwargs:frozen[args[-1].split(':',1)[1]])
    return binding,descriptor


def test_full_synthetic_positive_preflight_hashes_but_never_decodes_parent_ledger_features(tmp_path,monkeypatch):
    binding,descriptor=preflight_fixture(tmp_path,monkeypatch)
    forbidden=[(tmp_path/binding['inputs'][role]['path']).read_bytes() for role in ('parent_input','private_ledger','features')]
    loads=json.loads
    def decode(raw,*args,**kwargs):
        assert raw not in forbidden,'Numeric source JSON decoded during metadata preflight'
        return loads(raw,*args,**kwargs)
    monkeypatch.setattr(audit.json,'loads',decode)
    actual,qa=audit.preflight(tmp_path,descriptor['path'],descriptor['sha256'])
    assert actual==binding and qa['global_audit_passed'] is True


@pytest.mark.parametrize('passed,conditional',[(False,True),(1,True),(True,False),(True,'true')])
def test_external_literal_gates_before_private_or_feature_byte_read(tmp_path,monkeypatch,passed,conditional):
    binding,descriptor=preflight_fixture(tmp_path,monkeypatch,passed,conditional)
    forbidden={(tmp_path/binding['inputs'][role]['path']).resolve() for role in ('parent_input','private_ledger','features')}
    original=Path.read_bytes
    def read(file):
        assert file.resolve() not in forbidden,'Source bytes read before literal admission'
        return original(file)
    monkeypatch.setattr(Path,'read_bytes',read)
    with pytest.raises(audit.AuditFailure):audit.preflight(tmp_path,descriptor['path'],descriptor['sha256'])


@pytest.mark.parametrize('role',['parent_input','private_ledger','features'])
def test_postapproval_hash_tamper_fails_before_payload_decode(tmp_path,monkeypatch,role):
    binding,descriptor=preflight_fixture(tmp_path,monkeypatch)
    file=tmp_path/binding['inputs'][role]['path'];file.write_bytes(b'{"tampered_payload":true}')
    with pytest.raises(audit.AuditFailure,match='drift'):audit.preflight(tmp_path,descriptor['path'],descriptor['sha256'])
