"""Synthetic Fed features/source guards; never read real parent or ledger."""
from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path
import pytest

from scripts import build_fed_policy_context_v54 as build
from src.features import fed_policy_context_v54 as feature
from src.data import fed_policy_v54 as original


def fixture():
    versions=[{'id':'HTML:2018-12-31','announcement_date':'2018-12-31','event_date':'2018-12-31','pair':['1','2'],'source_url':'invented-old'},
              {'id':'HTML:2019-01-01','announcement_date':'2019-01-01','event_date':'2019-01-01','pair':['2','3'],'source_url':'invented-active'}]
    rows=[];joins=[]
    for day in ('2019-01-03','2019-01-04'):
        rows += [dict(session=day,mode='globex_open',cutoff=day+'T00:00:00+00:00',feature_source_latest=None,
                      features={'old':7.},valid=False,training_valid=False,hod=999.,lod=-999.),
                 dict(session=day,mode='midnight',cutoff=day+'T00:00:00-05:00',feature_source_latest=None,
                      features={'old':8.},valid=False,training_valid=False,hod=999.,lod=-999.)]
        joins.append({'session':day,'cutoff':day+'T00:00:00-05:00','active_id':'HTML:2019-01-01',
            'announcement_date':'2019-01-01','active_version_event_date':'2019-01-01','upper_pct':'3',
            'change_date':'2019-01-01','age':(date.fromisoformat(day)-date(2019,1,1)).days,
            'active_target_available_at':'2019-01-02T00:00:00-05:00','evidence_latest_event_date':'2019-01-01',
            'available_at':'2019-01-02T00:00:00-05:00'})
    ledger={'schema':'FED_SOURCE_CANDIDATE_VERSIONS_V54','readiness':False,'errors':[], 'versions':versions,'joins':joins}
    counts={'parent_rows':4,'midnight_rows':2,'training_midnights':0,'validation_rows':2,'versions':2,'announcements':2}
    return rows,ledger,counts


def reconstruct(rows,ledger,counts):
    return build.reconstruct(rows,ledger,global_audit_passed=True,expected_counts=counts)


def test_source_classes_resolver_imported_by_identity():
    assert build.PolicyEvent is feature.PolicyEvent is original.PolicyEvent
    assert build.resolve_policy is feature.resolve_policy is original.resolve_policy


@pytest.mark.parametrize('passed',[False,None,0,1,'true'])
def test_global_gate_before_any_parent_or_ledger_access(passed):
    class Poison:
        def __iter__(self):raise AssertionError('Parent touched')
        def get(self,*a):raise AssertionError('Ledger touched')
    with pytest.raises(ValueError):build.reconstruct(Poison(),Poison(),global_audit_passed=passed)
    with pytest.raises(ValueError):build.lazy_events(Poison(),global_audit_passed=passed)
    with pytest.raises(ValueError):feature.augment_rows(Poison(),[],global_audit_passed=passed)


def test_complete_parent_preserved_and_exact3_fields_globex_structural_zero():
    rows,ledger,counts=fixture();out,audit=reconstruct(rows,ledger,counts)
    assert audit['rows']==4 and audit['midnight_rows']==2
    assert [r['mode'] for r in out]==[r['mode'] for r in rows]
    for old,new in zip(rows,out):
        assert set(new['features'])==set(old['features'])|set(feature.COLUMNS)
        for k,v in old.items():
            if k not in ('features','feature_source_latest'):assert new[k]==v
        assert new['features']['old']==old['features']['old']
        if new['mode']=='globex_open':
            assert [new['features'][c] for c in feature.COLUMNS]==[0.,None,None]
            assert new['feature_source_latest']==old['feature_source_latest']
        else:
            assert new['features'][feature.COLUMNS[0]]==1.
            assert new['features'][feature.COLUMNS[1]]==3.
            assert new['fed_policy_active_event_id']=='HTML:2019-01-01'
            assert new['fed_policy_evidence_event_ids']==['HTML:2018-12-31','HTML:2019-01-01']
    assert all('fed_policy_available' not in r['features'] for r in rows)


def test_globex_new_metadata_key_order_is_deterministic_and_parent_order_unchanged():
    rows,ledger,counts=fixture();out,_=reconstruct(rows,ledger,counts)
    for old,new in zip(rows,out):
        if old['mode']!='globex_open':continue
        assert list(new)[:len(old)]==list(old)
        assert [k for k in new if k in feature.PROVENANCE]==sorted(feature.PROVENANCE)
        assert [new['features'][k] for k in feature.COLUMNS]==[0.,None,None]


def test_future_payload_and_current_outcome_poison_never_cast():
    rows,ledger,counts=fixture()
    class PoisonPair(dict):
        def __getitem__(self,k):
            if k=='pair':raise AssertionError('Future pair read')
            return super().__getitem__(k)
    ledger['versions'].append(PoisonPair(id='HTML:2024-12-01',announcement_date='2024-12-01',event_date='2024-12-01',source_url='future'))
    counts=dict(counts,versions=3,announcements=3)
    class Outcome:
        def __float__(self):raise AssertionError('Current truth cast')
    for row in rows:row['hod']=row['lod']=Outcome()
    out,_=reconstruct(rows,ledger,counts)
    assert len(out)==4


def test_old_correction_evidence_date_is_not_backdated_and_reissue_preserves_change_age():
    consumed=set()
    raw=[{'id':'jan','announcement_date':'2020-01-01','event_date':'2020-01-01','pair':['1','2'],'source_url':'jan'},
         {'id':'feb','announcement_date':'2020-02-01','event_date':'2020-02-01','pair':['2','3'],'source_url':'feb'},
         {'id':'mar','announcement_date':'2020-03-01','event_date':'2020-03-01','pair':['2','3'],'source_url':'mar'},
         {'id':'feb-correction','announcement_date':'2020-02-01','event_date':'2020-04-01','pair':['1','2'],'source_url':'feb-new'}]
    events,ids=build.lazy_events(raw,global_audit_passed=True,consumed=consumed)
    rows=[dict(session='2020-04-02',cutoff='2020-04-02T00:00:00-04:00',mode='midnight',features={},feature_source_latest=None)]
    out=feature.augment_rows(rows,events,global_audit_passed=True,event_ids=ids,consumed=consumed)[0]
    assert out['fed_policy_active_event_id']=='mar' and out['fed_policy_last_change_date']=='2020-03-01'
    assert out['fed_policy_available_at']=='2020-04-02T00:00:00-04:00'
    assert out['feature_source_latest']==out['fed_policy_available_at']
    assert out['fed_policy_active_target_available_at']=='2020-03-02T00:00:00-05:00'


@pytest.mark.parametrize('change',['session2025','cutoff2025','nanosecond','overwrite','join','missing','badpair'])
def test_final_scope_legacy_overwrite_or_unknown_required_source_globally_aborts(change):
    rows,ledger,counts=fixture()
    if change=='session2025':rows[1]['session']='2025-01-01'
    elif change=='cutoff2025':rows[1]['cutoff']='2025-01-01T00:00:00-05:00'
    elif change=='nanosecond':rows[1]['cutoff']='2019-01-03T00:00:00.000000001-05:00'
    elif change=='overwrite':rows[0]['features'][feature.COLUMNS[0]]=1
    elif change=='join':ledger['joins'][0]['age']=999
    elif change=='missing':ledger['versions'].pop()
    else:ledger['versions'][1]['pair']=['bad','3']
    with pytest.raises(ValueError):reconstruct(rows,ledger,counts)


def test_existing_source_latest_is_monotone_and_future_legacy_lineage_fails():
    rows,ledger,counts=fixture();rows[1]['feature_source_latest']=rows[1]['cutoff']
    out,_=reconstruct(rows,ledger,counts)
    assert out[1]['feature_source_latest']==rows[1]['cutoff']
    rows[1]['feature_source_latest']='2019-01-03T00:00:01-05:00'
    with pytest.raises(ValueError):reconstruct(rows,ledger,counts)


def preflight_fixture(root,monkeypatch,passed,conditional=True):
    def put(name,value):
        p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(json.dumps(value).encode() if not isinstance(value,bytes) else value)
    code={}
    for name in build.REQUIRED_CODE:
        put(name,b'fixed synthetic source');code[name]=build.sha((root/name).read_bytes())
    monkeypatch.setattr(build.subprocess,'check_output',lambda args,**kwargs:(root/args[-1].split(':',1)[1]).read_bytes())
    qa={'schema':'FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54','global_audit_passed':passed,
        'conditional_r1_documentary_review_passed':conditional}
    put(build.QA,qa)
    inputs={role:{'path':name,'sha256':('a'*64)} for role,name in build.ROLES.items()}
    inputs['parent_input']['sha256']=build.PARENT_SHA
    inputs['global_verification']['sha256']=build.sha((root/build.QA).read_bytes())
    p={'schema':'FED_POLICY_CONTEXT_BUILD_PREFLIGHT_V54','expected_counts':build.COUNTS,'outputs':build.OUTPUTS,
       'freeze_commit':'b'*40,'inputs':inputs,'frozen_code_hashes':code}
    put('preflight.json',p)
    return build.sha((root/'preflight.json').read_bytes())


@pytest.mark.parametrize('passed,conditional',[(False,True),(1,True),('true',True),(True,False),(True,1)])
def test_hashbound_external_literal_gate_before_any_parent_or_ledger_byte_read(tmp_path,monkeypatch,passed,conditional):
    digest=preflight_fixture(tmp_path,monkeypatch,passed,conditional)
    original_read=Path.read_bytes;seen=[]
    forbidden={str((tmp_path/build.INPUT).resolve()),str((tmp_path/build.LEDGER).resolve())}
    def read(path):
        seen.append(str(path.resolve()))
        if str(path.resolve()) in forbidden:raise AssertionError('Private/parent bytes read before literalTrue gate')
        return original_read(path)
    monkeypatch.setattr(Path,'read_bytes',read)
    with pytest.raises(ValueError):build.verify_preflight(tmp_path,'preflight.json',digest)
    assert not forbidden&set(seen)


def test_implementation_config_has_no_approval_or_stale_freeze_bindings():
    cfg=json.loads((Path(__file__).resolve().parents[1]/build.CONFIG).read_bytes())
    assert type(cfg['implementation_only']) is bool
    if cfg['implementation_only']:
        assert cfg['external_verification']=={'path':None,'sha256':None}
    else:
        assert cfg['external_verification']['path']==build.QA
        assert build.valid_sha(cfg['external_verification']['sha256'])
    assert cfg['new_columns']==feature.COLUMNS and cfg['retain_globex_rows'] is True
    assert cfg['parent_input_sha256']==build.PARENT_SHA and cfg['promote_to_production'] is False


def test_equivalent_utc_parent_ny_ledger_keys_preserve_original_cutoff_literal():
    rows,ledger,counts=fixture()
    rows[1]['cutoff']='2019-01-03T05:00:00+00:00'
    rows[3]['cutoff']='2019-01-04T05:00:00+00:00'
    out,_=reconstruct(rows,ledger,counts)
    assert out[1]['cutoff']=='2019-01-03T05:00:00+00:00'
    assert out[3]['cutoff']=='2019-01-04T05:00:00+00:00'
    assert ledger['joins'][0]['cutoff']=='2019-01-03T00:00:00-05:00'


def admitted_preflight_fixture(root,monkeypatch):
    """Complete invented certificate interface; never consult real artifacts."""
    def put(name,value):
        p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
        raw=json.dumps(value,sort_keys=True).encode();p.write_bytes(raw)
        return {'path':name,'sha256':build.sha(raw)}
    put(build.INPUT,{'invented_private_parent_payload':[1,2,3]})
    parent_sha=build.sha((root/build.INPUT).read_bytes())
    monkeypatch.setattr(build,'PARENT_SHA',parent_sha)
    put(build.LEDGER,{'schema':'FED_SOURCE_CANDIDATE_VERSIONS_V54','readiness':False,
                      'versions':[{'invented_pair':['7','8']}]*77,'joins':[],'errors':[]})
    ledger_sha=build.sha((root/build.LEDGER).read_bytes())
    source_item=put('data/manifests/invented_source_evidence.json',{'positive_synthetic_source_evidence':True})
    put(build.PROOF,{'schema':'FED_SOURCE_INDEPENDENT_PROOF_V54','readiness':False,'global_audit_passed':False,
        'errors':[],'candidate_versions':77,'joins_reconstructed':2065,'private_sha256':ledger_sha,
        'freeze_commit':'a'*40,'input_hashes':{source_item['path']:source_item['sha256']}})
    put(build.MIDNIGHTS,{'source_sha256':{build.INPUT:parent_sha},'rows':[{'invented_key':i} for i in range(2065)]})
    put(build.PARENT,{'output_sha256':parent_sha})
    put(build.PARENT_GROUPS,{'base':['x']})
    inputs={role:{'path':name,'sha256':build.sha((root/name).read_bytes())}
            for role,name in build.ROLES.items() if role!='global_verification'}
    approved={r['path']:r['sha256'] for r in inputs.values()}
    approved[source_item['path']]=source_item['sha256']
    qa={'schema':'FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54','global_audit_passed':True,
        'conditional_r1_documentary_review_passed':True,'evidence_level':build.EVIDENCE,
        'counts':{'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551},
        'source_audit_freeze':'a'*40,'input_hashes':approved}
    qa_item=put(build.QA,qa);inputs['global_verification']=qa_item
    code={}
    for name in build.REQUIRED_CODE:
        if name==build.CONFIG:
            put(name,{'implementation_only':False,'external_verification':qa_item,'new_columns':feature.COLUMNS})
        else:
            p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'invented fixed source')
        code[name]=build.sha((root/name).read_bytes())
    monkeypatch.setattr(build.subprocess,'check_output',lambda args,**kwargs:(root/args[-1].split(':',1)[1]).read_bytes())
    p={'schema':'FED_POLICY_CONTEXT_BUILD_PREFLIGHT_V54','expected_counts':build.COUNTS,'outputs':build.OUTPUTS,
       'freeze_commit':'b'*40,'inputs':inputs,'frozen_code_hashes':code}
    item=put('admitted_preflight.json',p)
    return item['sha256'],qa


def test_complete_positive_synthetic_preflight_certificate_interface(tmp_path,monkeypatch):
    digest,expected=admitted_preflight_fixture(tmp_path,monkeypatch)
    forbidden={(tmp_path/name).read_bytes() for name in (build.INPUT,build.LEDGER)}
    original_loads=json.loads
    def loads(raw,*args,**kwargs):
        if isinstance(raw,bytes) and raw in forbidden:raise AssertionError('Parent/ledger payload decoded in preflight')
        return original_loads(raw,*args,**kwargs)
    monkeypatch.setattr(build.json,'loads',loads)
    preflight,qa=build.verify_preflight(tmp_path,'admitted_preflight.json',digest)
    assert qa==expected and qa['global_audit_passed'] is True
    assert preflight['inputs']['global_verification']['path']==build.QA
    assert preflight['expected_counts']==build.COUNTS


@pytest.mark.parametrize('role',['parent_input','private_ledger'])
def test_post_true_certificate_role_tamper_rejected_before_private_decode(tmp_path,monkeypatch,role):
    digest,_=admitted_preflight_fixture(tmp_path,monkeypatch)
    path=tmp_path/build.ROLES[role]
    with path.open('ab') as stream:stream.write(b'INVALID_AFTER_EXTERNAL_TRUE')
    forbidden={(tmp_path/name).read_bytes() for name in (build.INPUT,build.LEDGER)}
    original_loads=json.loads
    def loads(raw,*args,**kwargs):
        if isinstance(raw,bytes) and raw in forbidden:raise AssertionError('Tampered source/parent decoded')
        return original_loads(raw,*args,**kwargs)
    monkeypatch.setattr(build.json,'loads',loads)
    with pytest.raises(ValueError,match='source proof drift'):
        build.verify_preflight(tmp_path,'admitted_preflight.json',digest)
