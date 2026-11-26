"""Frozen externally approved source -> original4130 parent plus3 Fed fields.

PhaseA code only until separate source admission, code/config freeze and root call.
"""
from datetime import date,datetime
from fractions import Fraction
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.data.fed_policy_v54 import PolicyEvent,resolve_policy
from src.features.fed_policy_context_v54 import COLUMNS,PROVENANCE,augment_rows,gate,cutoff_guard

INPUT='data/processed/market_math_examples_v8.json'
PARENT='data/manifests/market_math_features_v8.json'
PARENT_GROUPS='configs/market_math_feature_groups_v8.json'
LEDGER='data/processed/fed_source_candidate_versions_v54.json'
PROOF='data/manifests/fed_source_independent_proof_v54.json'
QA='results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json'
MIDNIGHTS='data/manifests/cpi_required_midnights_v51.json'
CONFIG='configs/fed_policy_context_build_v54.json'
PROTOCOL='docs/FED_POLICY_CONTEXT_BUILD_V54_PROTOCOL.md'
OUTPUTS={'examples':'data/processed/fed_policy_context_examples_v54.json',
         'groups':'configs/fed_policy_context_feature_groups_v54.json',
         'manifest':'data/manifests/fed_policy_context_features_v54.json'}
ROLES={'parent_input':INPUT,'parent_manifest':PARENT,'parent_groups':PARENT_GROUPS,
       'private_ledger':LEDGER,'ledger_proof':PROOF,'required_midnights':MIDNIGHTS,'global_verification':QA}
COUNTS={'parent_rows':4130,'midnight_rows':2065,'training_midnights':514,'validation_rows':1551,'versions':77,'announcements':75}
PARENT_SHA='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
REQUIRED_CODE={'scripts/build_fed_policy_context_v54.py',
 'src/features/fed_policy_context_v54.py','src/data/fed_policy_v54.py',
 'tests/test_fed_policy_context_builder_v54.py',CONFIG,PROTOCOL}
EVIDENCE='conditional dated-primary-text documentary support'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def valid_sha(value):return isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value) is not None
def inside(root,name):
    p=Path(name)
    if p.is_absolute() or '..' in p.parts:raise ValueError('Relative workspace artifact required')
    result=(Path(root)/p).resolve()
    if not result.is_relative_to(Path(root).resolve()):raise ValueError('Artifact outside workspace')
    return result
def verified_json(root,item):
    raw=inside(root,item['path']).read_bytes()
    if sha(raw)!=item['sha256']:raise ValueError('Frozen bytes changed before decode')
    return json.loads(raw)


def verify_preflight(root,path,digest):
    if not valid_sha(digest):raise ValueError('Explicit frozen preflight SHA required')
    raw=inside(root,path).read_bytes()
    if sha(raw)!=digest:raise ValueError('Frozen preflight mismatch')
    p=json.loads(raw)
    if (p.get('schema')!='FED_POLICY_CONTEXT_BUILD_PREFLIGHT_V54' or p.get('expected_counts')!=COUNTS
            or p.get('outputs')!=OUTPUTS or not re.fullmatch('[0-9a-f]{40}',p.get('freeze_commit',''))):
        raise ValueError('Fixed complete source/parent/code freeze required')
    inputs=p.get('inputs',{})
    if set(inputs)!=set(ROLES):raise ValueError('Complete input role inventory required')
    for role,name in ROLES.items():
        if inputs[role].get('path')!=name or not valid_sha(inputs[role].get('sha256')):raise ValueError('Unbound input role: '+role)
    if inputs['parent_input']['sha256']!=PARENT_SHA:raise ValueError('Original v8 parent SHA required')
    code=p.get('frozen_code_hashes',{})
    if not REQUIRED_CODE<=set(code):raise ValueError('Feature/helper/config/protocol freeze incomplete')
    for name,d in code.items():
        if not name.startswith(('src/','scripts/','tests/','docs/','configs/')) or not valid_sha(d) or sha(inside(root,name).read_bytes())!=d:
            raise ValueError('Frozen code mismatch')
        if inside(root,name).read_bytes()!=subprocess.check_output(['git','show',p['freeze_commit']+':'+name],cwd=root):
            raise ValueError('Code differs from declared Git freeze')
    # Decode ONLY public external approval before even reading parent/ledger bytes.
    qa=verified_json(root,inputs['global_verification'])
    gate(qa.get('global_audit_passed'))
    gate(qa.get('conditional_r1_documentary_review_passed'))
    if (qa.get('schema')!='FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54' or qa.get('evidence_level')!=EVIDENCE
            or any(qa.get('counts',{}).get(k)!=v for k,v in
                   {'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551}.items())
            or not re.fullmatch('[0-9a-f]{40}',qa.get('source_audit_freeze',''))):
        raise ValueError('External whole-source proof identity/counts required')
    approved=qa.get('input_hashes',{})
    if not isinstance(approved,dict) or not approved:raise ValueError('External exact source input bindings required')
    for role in ('parent_input','private_ledger','ledger_proof','required_midnights'):
        if approved.get(inputs[role]['path'])!=inputs[role]['sha256']:raise ValueError('External verification does not approve exact role')
    for name,d in approved.items():
        if not valid_sha(d) or sha(inside(root,name).read_bytes())!=d:raise ValueError('External source proof drift')
    for item in inputs.values():
        if sha(inside(root,item['path']).read_bytes())!=item['sha256']:raise ValueError('Frozen build input drift')
    cfg=verified_json(root,{'path':CONFIG,'sha256':code[CONFIG]})
    if (cfg.get('implementation_only') is not False or cfg.get('external_verification')!=inputs['global_verification']
            or cfg.get('new_columns')!=COLUMNS):raise ValueError('Unadmitted implementation-only build config')
    proof=verified_json(root,inputs['ledger_proof'])
    if (proof.get('schema')!='FED_SOURCE_INDEPENDENT_PROOF_V54' or proof.get('readiness') is not False
            or proof.get('global_audit_passed') is not False or proof.get('errors')!=[]
            or proof.get('candidate_versions')!=77 or proof.get('joins_reconstructed')!=2065
            or proof.get('private_sha256')!=inputs['private_ledger']['sha256']):raise ValueError('Complete immutable candidate proof required')
    if proof.get('freeze_commit')!=qa['source_audit_freeze']:raise ValueError('External certificate approves another source-audit freeze')
    for name,d in proof['input_hashes'].items():
        if approved.get(name)!=d:raise ValueError('Unapproved candidate source input')
    mid=verified_json(root,inputs['required_midnights'])
    if mid.get('source_sha256',{}).get(INPUT)!=PARENT_SHA or len(mid.get('rows',[]))!=2065:raise ValueError('Exact v8 required-midnight graph required')
    parent=verified_json(root,inputs['parent_manifest'])
    if parent.get('output_sha256')!=PARENT_SHA:raise ValueError('Original parent manifest identity')
    return p,qa


def lazy_events(rows,*,global_audit_passed=False,consumed=None):
    gate(global_audit_passed)
    events=[];ids={};seen=set()
    for row in rows:
        announced=date.fromisoformat(row['announcement_date']);event=date.fromisoformat(row['event_date'])
        if not date(2016,1,1)<=announced<=date(2024,12,31) or event<announced:raise ValueError('Version metadata chronology')
        identity=row['id'];key=(str(announced),str(event))
        if identity in seen or key in ids:raise ValueError('Unique static source version required')
        seen.add(identity);ids[key]={'id':identity,'source_url':row['source_url']}
        def payload(record=row,event_id=identity):
            raw=record['pair']  # Only selected eligible callbacks touch these fields.
            if not isinstance(raw,list) or len(raw)!=2 or any(not isinstance(x,str) or not re.fullmatch(r'\d+(?:/\d+)?',x) for x in raw):
                raise ValueError('Exact canonical rational pair strings required')
            pair=tuple(Fraction(x) for x in raw)
            if not 0<=pair[0]<pair[1]:raise ValueError('Known nonnegative strict target pair required')
            if consumed is not None:consumed.add(event_id)
            return pair
        events.append(PolicyEvent(announced,event,payload,terminal_day_proven=True))
    return events,ids


def reconstruct(parent,ledger,*,global_audit_passed=False,expected_counts=None):
    gate(global_audit_passed)
    counts=COUNTS if expected_counts is None else expected_counts
    if ledger.get('schema')!='FED_SOURCE_CANDIDATE_VERSIONS_V54' or ledger.get('readiness') is not False or ledger.get('errors')!=[]:
        raise ValueError('Unmodified externally approved candidate ledger required')
    if len(parent)!=counts['parent_rows']:raise ValueError('Complete original4130 cohort required')
    midnight=[r for r in parent if r['mode']=='midnight'];globex=[r for r in parent if r['mode']=='globex_open']
    if len(midnight)!=counts['midnight_rows'] or len(globex)+len(midnight)!=len(parent):raise ValueError('Original two-mode cohort')
    if (len({(r['mode'],r['session']) for r in parent})!=len(parent)
            or {r['session'] for r in globex}!={r['session'] for r in midnight}):
        raise ValueError('Matched unique original two-mode sessions required')
    keys=[(r['session'],cutoff_guard(r['cutoff'],r['session']).tz_convert('UTC').isoformat()) for r in midnight]
    if len(set(keys))!=len(keys) or len({s for s,_ in keys})!=len(keys) or keys!=sorted(keys):raise ValueError('Complete unique chronological midnight keys')
    if sum(s<'2019-01-01' for s,_ in keys)!=counts['training_midnights'] or sum('2019-01-01'<=s<='2024-12-31' for s,_ in keys)!=counts['validation_rows']:
        raise ValueError('Fixed514/1551 midnight split required')
    joins=ledger['joins']
    approved_keys=[(r['session'],cutoff_guard(r['cutoff'],r['session']).tz_convert('UTC').isoformat()) for r in joins]
    if approved_keys!=keys:raise ValueError('Exact ordered2065 approved joins required')
    versions=ledger['versions']
    if len(versions)!=counts['versions'] or len({r['announcement_date'] for r in versions})!=counts['announcements']:
        raise ValueError('Complete77 source versions/75 announcements required')
    consumed=set();events,identities=lazy_events(versions,global_audit_passed=True,consumed=consumed)
    output=augment_rows(parent,events,global_audit_passed=True,event_ids=identities,consumed=consumed)
    new_midnight=[r for r in output if r['mode']=='midnight']
    for old,new,join in zip(midnight,new_midnight,joins):
        comparisons={'fed_policy_active_event_id':'active_id','fed_policy_active_announcement_date':'announcement_date',
          'fed_policy_active_version_event_date':'active_version_event_date','fed_policy_last_change_date':'change_date',
          'fed_policy_evidence_latest_event_date':'evidence_latest_event_date'}
        if any(new[k]!=join[v] for k,v in comparisons.items()):raise ValueError('Resolved source identity/date differs from approved join')
        for name in ('available_at','active_target_available_at'):
            if datetime.fromisoformat(new['fed_policy_'+name])!=datetime.fromisoformat(join[name]):raise ValueError('Evidence availability differs from approved join')
        if new['features'][COLUMNS[1]]!=float(Fraction(join['upper_pct'])) or new['features'][COLUMNS[2]]!=join['age']:
            raise ValueError('Fed raw upper/actual-change age differs from approved join')
    for old,new in zip(parent,output):
        for key,value in old.items():
            if key=='features':
                if any(new[key][k]!=v for k,v in value.items()):raise ValueError('Legacy feature changed')
            elif key!='feature_source_latest' and new[key]!=value:raise ValueError('Legacy field/order changed')
        if set(new['features'])!=set(old['features'])|set(COLUMNS):raise ValueError('Exactly3 new predictors required')
    return output,{'rows':len(output),'midnight_rows':len(midnight),'globex_rows':len(globex),
                  'validation_rows':counts['validation_rows'],'all_approved_joins_reproduced':True,
                  'legacy_fields_preserved_except_monotone_source_latest':True}


def immutable(root,name,value):
    path=inside(root,name);path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(value,indent=2,allow_nan=False)+'\n').encode()
    with path.open('xb') as f:f.write(raw)
    return sha(raw)


def build(root,path,digest):
    p,qa=verify_preflight(root,path,digest)
    if any(inside(root,n).exists() for n in OUTPUTS.values()):raise FileExistsError('Immutable Fed feature output exists')
    def get(role):return verified_json(root,p['inputs'][role])
    # First parent/ledger numeric JSON decode is after external literalTrue gate.
    parent=get('parent_input');ledger=get('private_ledger')
    rows,audit=reconstruct(parent,ledger,global_audit_passed=True)
    groups=get('parent_groups')
    if 'fed_policy_context' in groups:raise ValueError('Existing feature group cannot be replaced')
    groups['fed_policy_context']=COLUMNS
    verify_preflight(root,path,digest)
    output_sha=immutable(root,OUTPUTS['examples'],rows);groups_sha=immutable(root,OUTPUTS['groups'],groups)
    manifest={'schema':'FED_POLICY_CONTEXT_FEATURES_V54','source_phase_a_freeze':p['freeze_commit'],
      'preflight':path,'preflight_sha256':digest,'global_verification':QA,
      'global_verification_sha256':p['inputs']['global_verification']['sha256'],'global_audit_passed':True,
      'evidence_level':EVIDENCE,'input':INPUT,'input_sha256':PARENT_SHA,
      'output':OUTPUTS['examples'],'output_sha256':output_sha,'feature_groups':OUTPUTS['groups'],
      'feature_groups_sha256':groups_sha,'new_columns':COLUMNS,'frozen_inputs':p['inputs'],
      'approved_artifact_sha256':qa['input_hashes'],'code_files_sha256':p['frozen_code_hashes'],
      'fits':0,'scores':0,'private_candidate_unchanged':True,'source_availability_mask_created':False,
      'visual_verification':'PENDING','historical_bytes_certified':False,'production_allowed':False,**audit}
    immutable(root,OUTPUTS['manifest'],manifest)
    return manifest


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--build',action='store_true');cli.add_argument('--preflight',required=True);cli.add_argument('--frozen-preflight-sha256',required=True);args=cli.parse_args()
    if not args.build:raise ValueError('Separate root-authorized --build required')
    result=build(ROOT,args.preflight,args.frozen_preflight_sha256)
    print(json.dumps({k:result[k] for k in ('rows','midnight_rows','validation_rows','fits','scores')}))
