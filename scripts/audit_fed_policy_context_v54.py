"""Independent Fed feature audit; no producer/resolver import or implicit build."""
import argparse
from datetime import date,datetime,timedelta,time
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
NY=ZoneInfo('America/New_York')
COLUMNS=['fed_policy_available','fed_policy_target_upper_pct','fed_policy_change_age_days']
PROVENANCE={'fed_policy_global_audit_passed','fed_policy_active_announcement_date',
 'fed_policy_active_version_event_date','fed_policy_last_change_date','fed_policy_available_at',
 'fed_policy_active_target_available_at','fed_policy_evidence_latest_event_date',
 'fed_policy_active_event_id','fed_policy_evidence_event_ids','fed_policy_active_source_url'}
COUNTS={'parent_rows':4130,'midnight_rows':2065,'training_midnights':514,'validation_rows':1551,'versions':77,'announcements':75}
PARENT_SHA='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
LEVEL='conditional dated-primary-text documentary support'
CONFIG='configs/fed_policy_context_build_v54.json'
PATHS={'parent_input':'data/processed/market_math_examples_v8.json',
 'parent_manifest':'data/manifests/market_math_features_v8.json',
 'parent_groups':'configs/market_math_feature_groups_v8.json',
 'private_ledger':'data/processed/fed_source_candidate_versions_v54.json',
 'ledger_proof':'data/manifests/fed_source_independent_proof_v54.json',
 'required_midnights':'data/manifests/cpi_required_midnights_v51.json',
 'global_verification':'results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json',
 'features':'data/processed/fed_policy_context_examples_v54.json',
 'feature_groups':'configs/fed_policy_context_feature_groups_v54.json',
 'feature_manifest':'data/manifests/fed_policy_context_features_v54.json'}
REQUIRED_CODE={'scripts/audit_fed_policy_context_v54.py','tests/test_audit_fed_policy_context_v54.py',
 'scripts/build_fed_policy_context_v54.py','tests/test_fed_policy_context_builder_v54.py',
 'src/features/fed_policy_context_v54.py','src/data/fed_policy_v54.py',CONFIG,
 'docs/FED_POLICY_CONTEXT_BUILD_V54_PROTOCOL.md'}


class AuditFailure(ValueError):pass
def require(ok,message):
    if not ok:raise AuditFailure(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def valid_sha(s):return isinstance(s,str) and re.fullmatch('[0-9a-f]{64}',s) is not None
def gate(global_passed,conditional_passed):
    require(global_passed is True and conditional_passed is True,'Both external literal True approvals required')
def path(root,name):
    item=Path(name)
    require(not item.is_absolute() and '..' not in item.parts,'Relative workspace artifact required')
    target=(Path(root)/item).resolve();require(target.is_relative_to(Path(root).resolve()),'Workspace boundary')
    return target
def load_bound(root,item):
    raw=path(root,item['path']).read_bytes();require(sha(raw)==item['sha256'],'Artifact changed before decode')
    return json.loads(raw)


def stamp(value,session=None,midnight=True):
    ts=pd.Timestamp(value)
    require(not pd.isna(ts) and ts.tzinfo is not None,'Aware nonmissing timestamp required')
    local=ts.tz_convert(NY)
    require(local.year<2025 and (session is None or str(session)<'2025-01-01'),'Reserve remains closed')
    if midnight:require(not any((local.hour,local.minute,local.second,local.microsecond,local.nanosecond))
                       and (session is None or session==local.date().isoformat()),'Exact NY midnight/session required')
    return ts
def admission(day):return datetime.combine(day+timedelta(days=1),time.min,NY)


def expected_context(versions,cutoff):
    """Select metadata first; parse ONLY chosen eligible rational pairs."""
    cutoff=stamp(cutoff);chosen={};ids=set();slots=set()
    for record in versions:
        identity=record['id'];announced=date.fromisoformat(record['announcement_date']);event=date.fromisoformat(record['event_date'])
        require(identity not in ids and (announced,event) not in slots,'Duplicate/unordered static source identity')
        ids.add(identity);slots.add((announced,event))
        require(date(2016,1,1)<=announced<=date(2024,12,31) and event>=announced,'Invalid source metadata chronology')
        if admission(event)>cutoff:continue
        previous=chosen.get(announced)
        if previous is None or event>previous[0]:chosen[announced]=(event,record)
    require(bool(chosen),'No admitted policy evidence')
    previous_pair=None;last_change=None;evidence=[];active=None;upper=None
    for announced,(event,record) in sorted(chosen.items()):
        raw=record['pair']
        require(isinstance(raw,list) and len(raw)==2 and all(isinstance(v,str) and re.fullmatch(r'\d+(?:/\d+)?',v) for v in raw),'Invalid chosen rational pair')
        pair=tuple(Fraction(v) for v in raw);require(0<=pair[0]<pair[1],'Invalid chosen target pair')
        if previous_pair is not None and pair!=previous_pair:last_change=announced
        previous_pair=pair;upper=pair[1];active=(announced,event,record);evidence.append(record)
    require(last_change is not None,'Observed actual-pair-change seed missing')
    announced,event,record=active;latest=max(date.fromisoformat(v['event_date']) for v in evidence)
    age=(cutoff.tz_convert(NY).date()-last_change).days;require(age>=1,'Positive civil change age required')
    values=dict(zip(COLUMNS,[1.,float(upper),float(age)]))
    metadata={'fed_policy_global_audit_passed':True,'fed_policy_active_announcement_date':announced.isoformat(),
      'fed_policy_active_version_event_date':event.isoformat(),'fed_policy_last_change_date':last_change.isoformat(),
      'fed_policy_available_at':admission(latest).isoformat(),'fed_policy_active_target_available_at':admission(event).isoformat(),
      'fed_policy_evidence_latest_event_date':latest.isoformat(),'fed_policy_active_event_id':record['id'],
      'fed_policy_evidence_event_ids':sorted(v['id'] for v in evidence),'fed_policy_active_source_url':record['source_url']}
    return values,metadata,upper


def equal(a,b):
    if a is b:return True
    if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(equal(v,b[k]) for k,v in a.items())
    if isinstance(a,(list,tuple)):return isinstance(b,(list,tuple)) and len(a)==len(b) and all(equal(v,w) for v,w in zip(a,b))
    return a==b


def audit_features(parent,features,ledger,*,global_audit_passed=False,conditional_r1_documentary_review_passed=False,expected_counts=None):
    gate(global_audit_passed,conditional_r1_documentary_review_passed)
    counts=COUNTS if expected_counts is None else expected_counts
    require(len(parent)==len(features)==counts['parent_rows'],'Complete preserved parent row count required')
    require(ledger.get('schema')=='FED_SOURCE_CANDIDATE_VERSIONS_V54' and ledger.get('readiness') is False and ledger.get('errors')==[],'Immutable unpromoted source candidate required')
    versions=ledger['versions'];joins=ledger['joins']
    require(len(versions)==counts['versions'] and len({v['announcement_date'] for v in versions})==counts['announcements'],'Complete source versions/announcements required')
    midnight=[r for r in parent if r['mode']=='midnight'];globex=[r for r in parent if r['mode']=='globex_open']
    require(len(midnight)==counts['midnight_rows'] and len(midnight)+len(globex)==len(parent),'Original two-mode population required')
    require(len({(r['mode'],r['session']) for r in parent})==len(parent) and {r['session'] for r in midnight}=={r['session'] for r in globex},'Matched unique parent sessions required')
    keys=[(r['session'],stamp(r['cutoff'],r['session']).tz_convert('UTC').isoformat()) for r in midnight]
    require(keys==sorted(keys) and len(set(keys))==len(keys),'Ordered unique parent midnight keys required')
    require(sum(s<'2019-01-01' for s,_ in keys)==counts['training_midnights']
            and sum('2019-01-01'<=s<='2024-12-31' for s,_ in keys)==counts['validation_rows'],'Fixed training/validation population required')
    join_keys=[(j['session'],stamp(j['cutoff'],j['session']).tz_convert('UTC').isoformat()) for j in joins]
    require(join_keys==keys,'Certified join/parent keys differ')
    by_session={j['session']:j for j in joins};checks=[]
    for old,new in zip(parent,features):
        mode=old['mode'];cut=stamp(old['cutoff'],old['session'],mode=='midnight')
        require(not (set(old)&PROVENANCE) and not (set(old['features'])&set(COLUMNS)),'Original parent already contains Fed fields')
        require(set(new)==set(old)|PROVENANCE,'Unexpected/missing output fields')
        for name,value in old.items():
            if name not in ('features','feature_source_latest'):require(equal(value,new[name]),'Legacy field/order changed: '+name)
        require(set(new['features'])==set(old['features'])|set(COLUMNS),'Exactly three new features required')
        for name,value in old['features'].items():require(equal(value,new['features'][name]),'Legacy feature changed: '+name)
        original_latest=old.get('feature_source_latest')
        if original_latest is not None:
            original_latest=stamp(original_latest,midnight=False);require(original_latest<=cut,'Future legacy source')
        if mode=='globex_open':
            values=dict(zip(COLUMNS,[0.,None,None]));metadata={k:None for k in PROVENANCE}
            metadata.update(fed_policy_global_audit_passed=True,fed_policy_evidence_event_ids=[])
            require(equal(new.get('feature_source_latest'),old.get('feature_source_latest')),'Globex source lineage changed')
        else:
            values,metadata,exact_upper=expected_context(versions,cut);join=by_session[old['session']]
            mapping={'fed_policy_active_event_id':'active_id','fed_policy_active_announcement_date':'announcement_date',
             'fed_policy_active_version_event_date':'active_version_event_date','fed_policy_last_change_date':'change_date',
             'fed_policy_evidence_latest_event_date':'evidence_latest_event_date'}
            require(all(metadata[a]==join[b] for a,b in mapping.items()),'Independent selected source/date differs from certified join')
            require(Fraction(join['upper_pct'])==exact_upper,'Certified exact raw upper differs')
            require(values[COLUMNS[2]]==join['age'],'Certified actual-change age differs')
            for field in ('available_at','active_target_available_at'):
                require(pd.Timestamp(metadata['fed_policy_'+field])==pd.Timestamp(join[field]),'Certified evidence availability differs')
            available=pd.Timestamp(metadata['fed_policy_available_at'])
            if original_latest is not None and original_latest>=available:available=original_latest
            require(available<=cut and new['feature_source_latest']==available.isoformat(),'ALL-evidence/legacy latest timestamp differs')
        require(all(equal(new['features'][k],v) for k,v in values.items()),'Fed feature values differ')
        require(all(equal(new[k],v) for k,v in metadata.items()),'Fed provenance differs')
        require(new['fed_policy_global_audit_passed'] is True,'Output approval metadata must be literal True')
        checks.append({'session':old['session'],'mode':mode,'values_and_provenance_matched':True,
                       'active_id':metadata['fed_policy_active_event_id'],'evidence_ids':metadata['fed_policy_evidence_event_ids']})
    return {'rows':len(parent),'midnight_rows':len(midnight),'globex_rows':len(globex),
            'training_midnights':counts['training_midnights'],'validation_rows':counts['validation_rows'],
            'all_legacy_fields_and_cutoffs_preserved':True,'private_checks':checks}


def preflight(root,name,digest):
    require(valid_sha(digest),'Explicit audit binding SHA required')
    raw=path(root,name).read_bytes();require(sha(raw)==digest,'Audit binding SHA differs')
    b=json.loads(raw)
    require(b.get('schema')=='FED_POLICY_CONTEXT_FEATURE_AUDIT_BINDINGS_V54'
            and isinstance(b.get('freeze_commit'),str) and re.fullmatch('[0-9a-f]{40}',b['freeze_commit']),'New reviewed audit/code freeze required')
    roles=b.get('inputs',{});require(set(roles)==set(PATHS),'Complete audit role inventory required')
    for role,expected in PATHS.items():require(roles[role].get('path')==expected and valid_sha(roles[role].get('sha256')),'Unbound audit role: '+role)
    require(roles['parent_input']['sha256']==PARENT_SHA,'Original parent SHA required')
    code=b.get('frozen_code_hashes',{});require(REQUIRED_CODE<=set(code),'Independent auditor/code freeze incomplete')
    for filename,d in code.items():
        require(filename.startswith(('src/','scripts/','tests/','docs/','configs/')) and valid_sha(d),'Invalid code binding')
        raw=path(root,filename).read_bytes();require(sha(raw)==d,'Audit/source code drift')
        require(raw==subprocess.check_output(['git','show',b['freeze_commit']+':'+filename],cwd=root),'Audit/source Git bytes differ')
    # First source JSON is external approval. No parent, ledger, or feature
    # bytes have been read or decoded before BOTH literal booleans pass.
    qa=load_bound(root,roles['global_verification'])
    gate(qa.get('global_audit_passed'),qa.get('conditional_r1_documentary_review_passed'))
    require(qa.get('schema')=='FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54' and qa.get('evidence_level')==LEVEL
            and isinstance(qa.get('source_audit_freeze'),str) and re.fullmatch('[0-9a-f]{40}',qa['source_audit_freeze'])
            and all(qa.get('counts',{}).get(k)==v for k,v in {'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551}.items()),'External conditional source certificate identity differs')
    cfg=load_bound(root,{'path':CONFIG,'sha256':code[CONFIG]})
    require(cfg.get('implementation_only') is False and cfg.get('external_verification')==roles['global_verification']
            and cfg.get('new_columns')==COLUMNS and cfg.get('promote_to_production') is False,'Unadmitted feature lifecycle config')
    approved=qa.get('input_hashes',{});require(isinstance(approved,dict) and bool(approved),'External exact source bindings absent')
    for role in ('parent_input','private_ledger','ledger_proof','required_midnights'):
        require(approved.get(roles[role]['path'])==roles[role]['sha256'],'Externally unapproved input role')
    for filename,d in approved.items():require(valid_sha(d) and sha(path(root,filename).read_bytes())==d,'External source input drift')
    for item in roles.values():require(sha(path(root,item['path']).read_bytes())==item['sha256'],'Audit artifact drift')
    proof=load_bound(root,roles['ledger_proof'])
    require(proof.get('schema')=='FED_SOURCE_INDEPENDENT_PROOF_V54' and proof.get('readiness') is False
            and proof.get('global_audit_passed') is False and proof.get('errors')==[] and proof.get('candidate_versions')==77
            and proof.get('joins_reconstructed')==2065 and proof.get('private_sha256')==roles['private_ledger']['sha256']
            and proof.get('freeze_commit')==qa['source_audit_freeze'],'Exact immutable candidate proof required')
    require(all(approved.get(k)==v for k,v in proof['input_hashes'].items()),'Candidate proof dependency unapproved')
    graph=load_bound(root,roles['required_midnights'])
    require(graph.get('source_sha256',{}).get(PATHS['parent_input'])==PARENT_SHA and len(graph.get('rows',[]))==2065,'Original required midnight graph binding')
    pm=load_bound(root,roles['parent_manifest']);require(pm.get('output_sha256')==PARENT_SHA,'Original parent manifest binding')
    manifest=load_bound(root,roles['feature_manifest'])
    require(manifest.get('schema')=='FED_POLICY_CONTEXT_FEATURES_V54' and manifest.get('global_audit_passed') is True
            and manifest.get('source_phase_a_freeze')==b['freeze_commit'] and manifest.get('evidence_level')==LEVEL
            and manifest.get('new_columns')==COLUMNS,'Feature manifest identity differs')
    require(manifest.get('input')==PATHS['parent_input'] and manifest.get('input_sha256')==PARENT_SHA
            and manifest.get('output')==PATHS['features'] and manifest.get('output_sha256')==roles['features']['sha256']
            and manifest.get('feature_groups')==PATHS['feature_groups'] and manifest.get('feature_groups_sha256')==roles['feature_groups']['sha256'],'Feature/parent output bindings differ')
    require(manifest.get('global_verification')==PATHS['global_verification']
            and manifest.get('global_verification_sha256')==roles['global_verification']['sha256']
            and manifest.get('approved_artifact_sha256')==approved and manifest.get('code_files_sha256')==code,'Feature source/code approval bindings differ')
    source_roles={k:roles[k] for k in ('parent_input','parent_manifest','parent_groups','private_ledger','ledger_proof','required_midnights','global_verification')}
    require(manifest.get('frozen_inputs')==source_roles,'Feature frozen input set differs')
    for k,v in {'rows':4130,'midnight_rows':2065,'globex_rows':2065,'validation_rows':1551,'fits':0,'scores':0}.items():require(manifest.get(k)==v,'Feature manifest count differs: '+k)
    pf={'path':manifest['preflight'],'sha256':manifest['preflight_sha256']}
    require(pf['path'].startswith('data/manifests/') and valid_sha(pf['sha256']),'Frozen build preflight binding required')
    original_preflight=load_bound(root,pf)
    require(original_preflight.get('freeze_commit')==b['freeze_commit'] and original_preflight.get('inputs')==source_roles
            and original_preflight.get('frozen_code_hashes')==code,'Feature build preflight differs')
    return b,qa


def write_once(root,name,value):
    target=path(root,name);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n')


def main(argv=None):
    cli=argparse.ArgumentParser();cli.add_argument('--bindings',required=True);cli.add_argument('--bindings-sha256',required=True)
    args=cli.parse_args(argv);b,qa=preflight(ROOT,args.bindings,args.bindings_sha256)
    private='data/processed/fed_policy_context_independent_audit_v54.json'
    public='results/FED_POLICY_CONTEXT_V54_INDEPENDENT_AUDIT.json'
    require(not path(ROOT,private).exists() and not path(ROOT,public).exists(),'Preserve existing feature audit outputs')
    # First real parent/ledger/feature payload decoding occurs only here.
    records=None;errors=[]
    try:
        parent=load_bound(ROOT,b['inputs']['parent_input']);ledger=load_bound(ROOT,b['inputs']['private_ledger'])
        features=load_bound(ROOT,b['inputs']['features'])
        records=audit_features(parent,features,ledger,global_audit_passed=qa['global_audit_passed'],
                               conditional_r1_documentary_review_passed=qa['conditional_r1_documentary_review_passed'])
        old_groups=load_bound(ROOT,b['inputs']['parent_groups']);new_groups=load_bound(ROOT,b['inputs']['feature_groups'])
        require('fed_policy_context' not in old_groups and new_groups=={**old_groups,'fed_policy_context':COLUMNS},'Legacy feature groups changed')
        preflight(ROOT,args.bindings,args.bindings_sha256)
    except Exception as exc:errors.append({'error':type(exc).__name__+': '+str(exc)})
    write_once(ROOT,private,{'schema':'FED_POLICY_CONTEXT_PRIVATE_AUDIT_V54','bindings':args.bindings,
                           'bindings_sha256':args.bindings_sha256,'checks':records,'errors':errors})
    counts={k:v for k,v in (records or {}).items() if k!='private_checks'}
    summary={'schema':'FED_POLICY_CONTEXT_INDEPENDENT_AUDIT_V54','freeze_commit':b['freeze_commit'],
             'audit_passed':not errors,'counts':counts,'errors':errors,'private_audit_sha256':sha(path(ROOT,private).read_bytes()),
             'global_verification_sha256':b['inputs']['global_verification']['sha256'],'evidence_level':LEVEL,
             'historical_publisher_bytes_certified':False,'visual_verification':'PENDING','fits':0,'scores':0,'production_allowed':False}
    write_once(ROOT,public,summary)
    print(json.dumps({'audit_passed':summary['audit_passed'],'errors':len(errors),'rows':counts.get('rows')}))
    if errors:raise SystemExit(1)


if __name__=='__main__':main()
