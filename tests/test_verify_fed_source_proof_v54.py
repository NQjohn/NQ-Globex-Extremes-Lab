"""Saved-value sweep verification tests; invented source dictionaries only."""
from fractions import Fraction
import ast
import hashlib
from pathlib import Path
import re

import pytest
from scripts import verify_fed_source_proof_v54 as review


def v(identity,announced,event,pair):
    return dict(id=identity,announcement_date=announced,event_date=event,pair=pair)


def key(day):return day,day+'T00:00:00-05:00'


def test_sweep_lower_only_change_unchanged_age_and_first_admission():
    rows=[v('a','2020-01-01','2020-01-01',['1','3']),v('b','2020-01-02','2020-01-02',['2','3']),
          v('c','2020-01-05','2020-01-05',['2','3'])]
    rebuilt,used=review.sweep(rows,[key('2020-01-03'),key('2020-01-06')])
    assert rebuilt[0]['age']==1 and rebuilt[0]['active_id']=='b'
    assert rebuilt[1]['age']==4 and rebuilt[1]['change_date']=='2020-01-02'
    assert rebuilt[1]['active_id']=='c' and used=={'a','b','c'}


def test_old_correction_updates_age_evidence_without_active_regression():
    rows=[v('a','2020-01-01','2020-01-01',['1','2']),v('b','2020-01-02','2020-01-02',['2','3']),
          v('c','2020-01-03','2020-01-03',['2','3']),v('b-update','2020-01-02','2020-01-10',['1','2'])]
    rebuilt,_=review.sweep(list(reversed(rows)),[key('2020-01-10'),key('2020-01-11')])
    assert rebuilt[0]['change_date']=='2020-01-02' and rebuilt[1]['change_date']=='2020-01-03'
    assert rebuilt[1]['active_id']=='c' and rebuilt[1]['evidence_latest_event_date']=='2020-01-10'
    assert rebuilt[1]['available_at']=='2020-01-11T00:00:00-05:00'


def test_future_and_superseded_values_never_touched():
    class Poison(dict):
        def __getitem__(self,k):
            if k=='pair':raise AssertionError('Unneeded value read')
            return super().__getitem__(k)
    rows=[Poison(v('old','2020-01-01','2020-01-01',None)),
          v('replacement','2020-01-01','2020-01-02',['1','2']),v('new','2020-01-03','2020-01-03',['2','3']),
          Poison(v('future','2020-01-20','2020-01-20',None))]
    rebuilt,used=review.sweep(rows,[key('2020-01-04')])
    assert rebuilt[0]['active_id']=='new' and used=={'replacement','new'}


def test_unknown_eligible_pair_and_missing_seed_stop():
    with pytest.raises(ValueError,match='seed'):
        review.sweep([v('a','2020-01-01','2020-01-01',['1','2'])],[key('2020-01-02')])
    with pytest.raises((ValueError,TypeError)):
        review.sweep([v('a','2020-01-01','2020-01-01',['1','2']),v('b','2020-01-02','2020-01-02',None)],
                     [key('2020-01-03')])


def test_duplicate_version_and_nonzero_nanoseconds_rejected():
    with pytest.raises(ValueError,match='duplicate'):
        review.sweep([v('a','2020-01-01','2020-01-01',['1','2']),v('b','2020-01-01','2020-01-01',['2','3'])],
                     [key('2020-01-02')])
    for cut in ('2020-01-01T00:00:00.000000001-05:00','2020-01-01T00:01-05:00','2020-01-01T00:00'):
        with pytest.raises(ValueError):review.canonical_cut('2020-01-01',cut)


def test_dst_weekends_and_reserve_fence():
    assert review.next_midnight('2020-03-08').isoformat()=='2020-03-09T00:00:00-04:00'
    assert review.next_midnight('2020-03-15').isoformat()=='2020-03-16T00:00:00-04:00'
    with pytest.raises(ValueError):review.canonical_cut('2025-01-01','2025-01-01T00:00-05:00')


def test_sweep_rejects_backward_or_duplicate_queries():
    rows=[v('a','2020-01-01','2020-01-01',['1','2']),v('b','2020-01-02','2020-01-02',['2','3'])]
    for keys in ([key('2020-01-04'),key('2020-01-03')],[key('2020-01-03'),key('2020-01-03')]):
        with pytest.raises(ValueError,match='sweep key'):review.sweep(rows,keys)


def test_hash_before_decode_workspace_and_new_freeze_guards(tmp_path,monkeypatch):
    monkeypatch.setattr(review,'ROOT',tmp_path)
    (tmp_path/'fake.json').write_text('not JSON; hash must reject first')
    with pytest.raises(ValueError,match='SHA'):review.read_bound('fake.json','0'*64)
    with pytest.raises(ValueError,match='workspace'):review.path('../unrelated.json')
    with pytest.raises(ValueError,match='Full verifier freeze'):review.verifier_preflight('HEAD')


def test_no_parser_resolver_or_market_imports():
    tree=ast.parse(Path(review.__file__).read_text())
    imported=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert not any(m and (m.startswith('src.') or 'audit_fed' in m) for m in imported)
    assert review.saved_pair(v('a','2020-01-01','2020-01-01',['57/8','33/4']))==(Fraction(57,8),Fraction(33,4))


def test_frozen_default_str_space_and_iso_t_compare_as_aware_instants():
    rows=[v('a','2020-01-01','2020-01-01',['1','2']),v('b','2020-01-02','2020-01-02',['2','3'])]
    rebuilt,_=review.sweep(rows,[key('2020-01-03')])
    saved=[dict(rebuilt[0])]
    for field in ('available_at','active_target_available_at'):saved[0][field]=saved[0][field].replace('T',' ')
    before=repr(saved)
    assert review.equal_join_values(rebuilt,saved)
    assert repr(saved)==before
    saved[0]['available_at']='2020-01-03T05:00:00+00:00'
    assert review.equal_join_values(rebuilt,saved)
    saved[0]['age']+=1
    assert not review.equal_join_values(rebuilt,saved)


@pytest.mark.parametrize('bad',['2020-01-03 00:00:00','2020-01-03T00:00:00.000000001-05:00'])
def test_join_comparison_rejects_naive_or_truncated_submicrosecond_time(bad):
    row=dict(cutoff=key('2020-01-03')[1],available_at=bad,active_target_available_at=key('2020-01-03')[1])
    with pytest.raises(ValueError):review.normalized_join(row)


def locator_rows(text):
    return {int(m[1]):m for m in re.finditer(r'^L(\d+)(?:@P(\d+)(?:-(\d+))?)?: ?(.*)$',text,re.M)}


def test_authorization_anchor_is_separate_from_later_quoted_target_route():
    prefix='In connection with these plans, the Committee voted unanimously to authorize and direct'
    text='L4: '+prefix+' invented recipient.\nL5: > "Effective an invented day, target content is masked."'
    rows=locator_rows(text)
    anchor={'line':4,'kind':'authorization','masked_lead_in':prefix}
    route={'kind':'authorized_directive','locators':[{'line':5}]}
    review.check_anchor_metadata(rows,anchor,route)
    assert anchor['line'] not in {loc['line'] for loc in route['locators']}
    with pytest.raises(ValueError):review.check_anchor_metadata(rows,dict(anchor,line=5),route)
    with pytest.raises(ValueError):review.check_anchor_metadata(rows,anchor,dict(route,locators=[{'line':3}]))


def test_operative_actor_still_belongs_to_its_own_route():
    prefix='Given the economic outlook, the Committee decided to maintain'
    rows=locator_rows('L2: '+prefix+' TARGET MASKED.\nL3: another line')
    anchor={'line':2,'kind':'operative','masked_lead_in':prefix}
    review.check_anchor_metadata(rows,anchor,{'kind':'operative','locators':[{'line':2}]})
    with pytest.raises(ValueError):review.check_anchor_metadata(rows,anchor,{'kind':'operative','locators':[{'line':3}]})


def test_canonical_counts_evidence_interface_and_opaque_hash_without_decode(tmp_path,monkeypatch):
    assert review.canonical_contract()=={
        'evidence_level':'conditional dated-primary-text documentary support',
        'counts':{'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551}}
    monkeypatch.setattr(review,'ROOT',tmp_path)
    raw=b'not JSON: opaque invented file, never decoded'
    (tmp_path/'opaque.bin').write_bytes(raw)
    monkeypatch.setattr(review.json,'loads',lambda *args:pytest.fail('Unexpected JSON decode'))
    assert review.opaque_sha('opaque.bin')==hashlib.sha256(raw).hexdigest()


def test_verifier_preflight_binds_protocol_as_well_as_code_and_tests(tmp_path,monkeypatch):
    monkeypatch.setattr(review,'ROOT',tmp_path)
    relatives=('scripts/verify_fed_source_proof_v54.py','tests/test_verify_fed_source_proof_v54.py',
               'docs/FED_POLICY_SOURCE_PROOF_VERIFIER_V54_PROTOCOL.md')
    blobs={relative:('invented frozen '+relative).encode() for relative in relatives}
    for relative,raw in blobs.items():
        target=tmp_path/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    seen=[]
    def frozen(command,**unused):
        relative=command[-1].split(':',1)[1];seen.append(relative);return blobs[relative]
    monkeypatch.setattr(review.subprocess,'check_output',frozen)
    review.verifier_preflight('a'*40)
    assert tuple(seen)==relatives
    (tmp_path/relatives[-1]).write_bytes(b'changed certification method')
    with pytest.raises(ValueError,match='Verifier freeze differs'):
        review.verifier_preflight('a'*40)
