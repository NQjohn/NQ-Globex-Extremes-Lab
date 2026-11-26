"""Future EXP061 audit; imports never read data or fit a forest.

Independent masks and causal queries; shared original forest/Scott renderer.
Actual replay requires explicit final binding and root authorization.
"""
import argparse
from copy import deepcopy
from datetime import date,datetime
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import pickle
import platform
import re
import subprocess
import sys

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
CONFIG='configs/midnight_fed_policy_context_v54.json'
EXP='EXP-20261126-061'
PHASE_A='d7cdf486e477345978585e4b3f7bc5cec08f8d46'
FIELDS=['fed_policy_available','fed_policy_target_upper_pct','fed_policy_change_age_days']
METHODS=('fed_baseline','fed_blank','fed_quality','fed_values')
CAPS=('W1','W2')
GROUPS=['base','market','external','path','liquidity','deviations','fed_policy_context']
MASS_TOL=1e-12
PROTOCOL='docs/FED_POLICY_PREDICTION_AUDIT_V54_PROTOCOL.md'
REQUIRED_CODE={'scripts/audit_fed_policy_predictions_v54.py','tests/test_audit_fed_policy_predictions_v54.py',
 PROTOCOL,'src/models/fed_policy_context_v54.py','tests/test_fed_policy_context_model_v54.py',
 'src/models/smooth_rectangle_v12.py','src/models/extension_distributions.py',
 'experiments/run_extensions_v7.py','scripts/verify_midnight_target30_v9.py','src/cli.py',
 'scripts/audit_fed_policy_context_v54.py','scripts/run_fed_policy_context_v54.py'}


class AuditFailure(ValueError):pass
def require(ok,message):
    if not ok:raise AuditFailure(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def path(root,name):
    item=Path(name);require(not item.is_absolute() and '..' not in item.parts,'Relative workspace path required')
    target=(Path(root)/item).resolve();require(target.is_relative_to(Path(root).resolve()),'Workspace boundary')
    return target
def opaque_sha(root,name):
    with path(root,name).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def load_bound(root,item):
    raw=path(root,item['path']).read_bytes();require(sha(raw)==item['sha256'],'Hash differs before decode')
    return json.loads(raw)
def stamp(value):
    ts=pd.Timestamp(value);require(not pd.isna(ts) and ts.tzinfo is not None,'Aware nonmissing time required')
    return ts


def current_metadata(row):
    cut=stamp(row['cutoff']);local=cut.tz_convert('America/New_York')
    require(row['mode']=='midnight' and row['session']==local.date().isoformat() and local.year<2025
        and not any((local.hour,local.minute,local.second,local.microsecond,local.nanosecond)),'Research NY midnight required')
    require(row.get('fed_policy_global_audit_passed') is True,'Global source admission missing')
    available=stamp(row['fed_policy_available_at']);active=stamp(row['fed_policy_active_target_available_at'])
    latest=stamp(row['feature_source_latest'])
    require(active<=available<=latest<=cut,'Future/incomplete ALL-evidence lineage')
    values=[row['features'].get(k) for k in FIELDS]
    require(values[0]==1 and type(values[0]) in (int,float)
        and all(type(v) in (int,float) and math.isfinite(v) for v in values[1:])
        and values[1]>0 and values[2]>=1 and values[2]==int(values[2]),'Unknown Fed source values')
    changed=date.fromisoformat(row['fed_policy_last_change_date'])
    require(values[2]==(local.date()-changed).days,'Own-cutoff change age differs')
    return cut


def independent_mask(row,method,columns,*,current=False):
    require(method in METHODS,'Unknown fixed method')
    selected=[k for k in columns if k not in FIELDS] if method=='fed_baseline' else list(columns)
    features={k:row['features'].get(k) for k in selected}
    if method=='fed_blank':features.update(dict(zip(FIELDS,[0.,0.,0.])))
    elif method=='fed_quality':features[FIELDS[1]]=features[FIELDS[2]]=0.
    if current:
        # No current truth/quality fields are copied or serialized.
        output={k:row[k] for k in ('session','cutoff','mode','anchor','atr','observed','feature_source_latest')}
    else:output=dict(row)
    output['features']=features
    return output,selected


def safe(value):
    if isinstance(value,dict):return {k:safe(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [safe(v) for v in value]
    if isinstance(value,np.ndarray):return safe(value.tolist())
    if isinstance(value,np.generic):return safe(value.item())
    if isinstance(value,(datetime,date)):return value.isoformat()
    return value


def same(a,b,key=None):
    if key in ('training_latest_end','model_fit_cutoff'):
        return a is None and b is None or a is not None and b is not None and stamp(a)==stamp(b)
    return safe(a)==safe(b)


def compare_forecast(saved,expected,method):
    for key in ('hod_zone','lod_zone','width_cap','state_probabilities'):
        require(same(saved.get(key),expected[key]),'Exact forecast differs: '+key)
    actual=saved.get('predictive_rectangle_mass');wanted=expected['predictive_rectangle_mass']
    require(actual is not None and math.isfinite(actual) and math.isfinite(wanted)
            and abs(actual-wanted)<=MASS_TOL,'Absolute1e-12 mass parity failed')
    for key,value in expected['metadata'].items():
        require(same(saved.get(key),value,key),'Scott/support/lineage differs: '+key)
    if method is not None:
        extra={'fed_policy_context_mode':method.removeprefix('fed_'),
          'fed_policy_evidence_level':'conditional_R1_dated_documentary',
          'fed_policy_visual_verification':'PENDING','fed_policy_historical_receipts_certified':False,
          'control_mass_abs_tolerance':MASS_TOL}
        require(all(same(saved.get(k),v) for k,v in extra.items()),'Added Fed metadata differs')
    for zone in (saved['hod_zone'],saved['lod_zone']):
        require(all(float(v)*4==round(float(v)*4) for v in zone)
                and 0<=zone[1]-zone[0]<=saved['width_cap'],'Quarter tick/cap violation')
    return abs(actual-wanted)


DERIVED={'features','feature_set','model_family','feature_groups','width_model','hod_zone','lod_zone',
 'reason','state_probabilities','state_climatology','true_extension_state','training_samples',
 'training_latest_end','model_fit_cutoff','calibration_samples','fallback','width_cap','predictive_rectangle_mass'}


def persisted_identity(saved,source,method,cap,*,reference=False):
    """Post-reconstruction only: copied truths/quality never enter queries."""
    for key,value in source.items():
        if key in DERIVED:continue
        require(key in saved,'Missing inherited journal field: '+key)
        actual=saved[key]
        timed=(key in ('cutoff','end','feature_source_latest')
               or isinstance(value,(datetime,pd.Timestamp))
               or isinstance(value,str) and re.match(r'^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}',value))
        if timed and value is not None:
            require(actual is not None and stamp(actual)==stamp(value),'Persisted timestamp differs: '+key)
        else:require(same(actual,value),'Inherited journal field differs: '+key)
    family='smooth_scott' if reference else method
    feature_set='smooth_scott__deviations' if reference else method+'__fed_policy_context'
    selected_groups=GROUPS[:-1] if reference else GROUPS
    require(saved.get('model_family')==family and saved.get('feature_set')==feature_set
        and saved.get('feature_groups')==selected_groups,'Persisted method/feature role differs')
    if 'width_model' in saved:require(saved['width_model']==cap,'Persisted cap differs from canonical journal path')
    # Derived target state is attached by the historical runner only AFTER its
    # prediction call. Reconstruct it here, never in the forecast query.
    if source.get('hod') is None or source.get('lod') is None or source.get('observed') is None:
        state=None
    else:
        h,l=source['observed'];atr=source['atr']
        state=int((source['hod']-h)/atr>1e-9)+2*int((l-source['lod'])/atr>1e-9)
    require('true_extension_state' in saved and saved['true_extension_state']==state,'Postprediction target state differs')


def latent_signature(columns,payload):
    y,w,prob,meta=payload
    result={'columns':list(columns),'source_meta':safe(meta)}
    for name,value in (('y',y),('w',w),('prob',prob)):
        array=np.ascontiguousarray(np.asarray(value,dtype='<f8'))
        require(np.all(np.isfinite(array)),'Nonfinite support payload')
        result[name]={'dtype':'<f8','shape':list(array.shape),'sha256':sha(array.tobytes(order='C'))}
    encoded=json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    return result,sha(encoded)


def support_records(raw,method):
    result={}
    for line in raw.splitlines():
        item=json.loads(line)
        require(set(item)=={'schema','method','session','cutoff','latent','latent_sha256'}
            and item['schema']=='FED_POLICY_SUPPORT_V54' and item['method']==method,'Support record schema differs')
        encoded=json.dumps(item['latent'],sort_keys=True,separators=(',',':'),allow_nan=False).encode()
        require(sha(encoded)==item['latent_sha256'],'Support canonical signature differs')
        key=(item['session'],stamp(item['cutoff']).tz_convert('UTC').isoformat())
        require(key not in result,'Duplicate support publication')
        result[key]=item
    return result


def load_support_bound(root,item,method):
    raw=path(root,item['path']).read_bytes()
    require(sha(raw)==item['sha256'],'Support file differs before decode')
    return support_records(raw.decode('utf-8'),method)


class Snapshot:
    def __init__(self,payload):self.payload=payload
    def samples(self,*unused):return deepcopy(self.payload)


def replay(data,groups,journals,references,supports,source_factory,renderer_factory,*,expected_sessions=1551,
           expected_monthly=288,expected_nonmissing=None,expected_unknown=None,parent_data=None):
    examples=[row for row in data if row['mode']=='midnight']
    require(all(examples[i]['cutoff']<examples[i+1]['cutoff'] for i in range(len(examples)-1)),'Chronological source rows required')
    evaluation=[r for r in examples if '2019-01-01'<=r['session']<='2024-12-31']
    dates={r['session'] for r in evaluation}
    require(len(evaluation)==len(dates)==expected_sessions,'ALL-session population differs')
    require(set(journals)=={(m,c) for m in METHODS for c in CAPS} and set(references)==set(CAPS),'Complete journal set required')
    for rows in [*journals.values(),*references.values()]:
        require(len(rows)==expected_sessions and {r['session'] for r in rows}==dates,'Exact ALL-session journal keys differ')
    lookups={role:{r['session']:r for r in rows} for role,rows in journals.items()}
    old={cap:{r['session']:r for r in rows} for cap,rows in references.items()}
    columns=[k for g in GROUPS for k in groups[g]]
    require(groups['fed_policy_context']==FIELDS and all(columns.count(k)==1 for k in FIELDS),'Exactly appended3 Fed columns required')
    evidence=[];comparisons=0;baseline_checks=0;monthly=0;max_mass=0.;errors=[];nonmissing=0
    for method in METHODS:
        selected=[k for k in columns if k not in FIELDS] if method=='fed_baseline' else columns
        source=source_factory(selected);seen=set()
        for index,row in enumerate(examples):
            if row['session'] not in dates:continue
            try:
                cut=current_metadata(row)
                history=[h for h in examples[:index] if h['training_valid'] and stamp(h['end'])<=cut][-504:]
                ready=row['valid'] and len(history)>=60
                if not ready:
                    for cap in CAPS:
                        require(lookups[(method,cap)][row['session']].get('hod_zone') is None
                            and lookups[(method,cap)][row['session']].get('lod_zone') is None,'Missing forecast differs')
                        comparisons+=1
                        if method=='fed_baseline':
                            require(old[cap][row['session']].get('hod_zone') is None
                                and old[cap][row['session']].get('lod_zone') is None,'Old022 missingness differs')
                            baseline_checks+=1
                    continue
                require(60<=len(history)<=504,'Fixed support window violated')
                masked=[]
                for h in history:
                    own=stamp(h['cutoff']);end=stamp(h['end'])
                    require(own<cut and own<end<=cut,'Historical label not closed')
                    current_metadata(h)
                    masked.append(independent_mask(h,method,columns)[0])
                query,_=independent_mask(row,method,columns,current=True)
                previous=source.month
                payload=source.samples(masked,query)
                y,w,prob,meta=payload
                require(stamp(meta['training_latest_end'])<=cut and
                    (meta['model_fit_cutoff'] is None or stamp(meta['training_latest_end'])<=stamp(meta['model_fit_cutoff'])<=cut),
                    'Fresh source lineage is future')
                if len(history)>=180 and source.month!=previous:monthly+=1
                key=(row['session'],cut.tz_convert('UTC').isoformat());seen.add(key)
                latent,digest=latent_signature(selected,payload)
                require(key in supports[method] and supports[method][key]['latent_sha256']==digest
                    and supports[method][key]['latent']==latent,'Exact producer support/weights/prob/lineage differs')
                renderer=renderer_factory(selected);renderer.model=Snapshot(payload)
                evidence.append({'session':row['session'],'method':method,'support_count':len(w),
                    'support_weights_prob_meta_sha256':sha(pickle.dumps(payload,protocol=5)),
                    'model_fit_cutoff':safe(meta['model_fit_cutoff'])})
                for cap in CAPS:
                    prediction=renderer.forecast(masked,query,cap)
                    max_mass=max(max_mass,compare_forecast(lookups[(method,cap)][row['session']],prediction,method))
                    comparisons+=1;nonmissing+=1
                    if method=='fed_baseline':
                        max_mass=max(max_mass,compare_forecast(old[cap][row['session']],prediction,None));baseline_checks+=1
            except Exception as exc:errors.append({'session':row['session'],'method':method,'error':type(exc).__name__+': '+str(exc)})
        if set(supports[method])!=seen:errors.append({'method':method,'error':'Exact support publication set differs'})
    if monthly!=expected_monthly:errors.append({'error':'Expected monthly reconstructions differ'})
    if comparisons!=expected_sessions*8 or baseline_checks!=expected_sessions*2:
        errors.append({'error':'Incomplete ALL-session prediction comparisons'})
    if expected_nonmissing is not None and nonmissing!=expected_nonmissing:
        errors.append({'error':'Fixed nonmissing forecast count differs'})
    # Current outcomes are inspected only AFTER ALL reconstruction calls, for
    # denominator/label integrity; they never enter current source queries.
    unknown={};source_rows={r['session']:r for r in evaluation}
    for role,rows in journals.items():
        name=':'.join(role);unknown[name]=0
        for row in rows:
            original=source_rows[row['session']]
            if not same(row.get('hod'),original.get('hod')) or not same(row.get('lod'),original.get('lod')):
                errors.append({'journal':name,'session':row['session'],'error':'Postprediction target identity differs'})
            unknown[name]+=int(row.get('hod') is None or row.get('lod') is None)
        if expected_unknown is not None and unknown[name]!=expected_unknown:
            errors.append({'journal':name,'error':'Fixed unknown-target count differs'})
    reference_unknown={}
    # Production always supplies the separately hash-bound original parent.
    # Small injected fixtures may derive their unchanged legacy parent fields.
    parent_source={r['session']:r for r in (parent_data if parent_data is not None else data) if r['mode']=='midnight'}
    for cap,rows in references.items():
        reference_unknown[cap]=0
        for row in rows:
            original=source_rows[row['session']]
            if not same(row.get('hod'),original.get('hod')) or not same(row.get('lod'),original.get('lod')):
                errors.append({'reference':cap,'session':row['session'],'error':'Old022 target identity differs'})
            reference_unknown[cap]+=int(row.get('hod') is None or row.get('lod') is None)
        if expected_unknown is not None and reference_unknown[cap]!=expected_unknown:
            errors.append({'reference':cap,'error':'Old022 unknown-target count differs'})
    # Run complete persisted identity comparisons AFTER every replay call.
    for (method,cap),rows in journals.items():
        for saved in rows:
            try:persisted_identity(saved,source_rows[saved['session']],method,cap)
            except Exception as exc:errors.append({'journal':method+':'+cap,'session':saved['session'],'error':str(exc)})
    for cap,rows in references.items():
        for saved in rows:
            try:
                source=parent_source[saved['session']]
                if parent_data is None:source={k:v for k,v in source.items() if not k.startswith('fed_policy_')}
                persisted_identity(saved,source,None,cap,reference=True)
            except Exception as exc:errors.append({'reference':cap,'session':saved['session'],'error':str(exc)})
    return {'audit_passed':not errors,'errors':errors,'comparisons':comparisons,'baseline_reference_rows':baseline_checks,
            'nonmissing_forecasts':nonmissing,'missing_forecast_rows':expected_sessions*8-nonmissing,
            'unknown_targets_by_journal':unknown,'reference_unknown_targets':reference_unknown,
            'support_records_per_method':{m:len(supports[m]) for m in METHODS},'monthly_reconstructions':monthly,
            'max_absolute_mass_difference':max_mass,'private_reconstruction':evidence}


def paths():
    result={'parent':'data/processed/market_math_examples_v8.json','parent_manifest':'data/manifests/market_math_features_v8.json',
      'parent_groups':'configs/market_math_feature_groups_v8.json','features':'data/processed/fed_policy_context_examples_v54.json',
      'manifest':'data/manifests/fed_policy_context_features_v54.json','groups':'configs/fed_policy_context_feature_groups_v54.json',
      'source_qa':'results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json',
      'feature_audit':'results/FED_POLICY_CONTEXT_V54_INDEPENDENT_AUDIT.json',
      'feature_audit_bindings':'data/manifests/fed_policy_context_feature_audit_bindings_v54.json',
      'private_feature_audit':'data/processed/fed_policy_context_independent_audit_v54.json',
      'reference_manifest':'data/manifests/EXP-20261125-022.json'}
    for method in METHODS:result[method+'_support']=f'data/processed/{EXP}_{method}_support.jsonl'
    for cap in CAPS:
        result['reference_'+cap]=f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{cap}_journal.json'
        for method in METHODS:result[method+'_'+cap]=f'data/processed/{EXP}_midnight_{method}__fed_policy_context_{cap}_journal.json'
    return result


def preflight(root,binding_name,binding_sha):
    require(re.fullmatch('[0-9a-f]{64}',binding_sha or ''),'Explicit audit-binding SHA required')
    b=load_bound(root,{'path':binding_name,'sha256':binding_sha})
    require(b.get('schema')=='FED_POLICY_PREDICTION_AUDIT_BINDINGS_V54' and re.fullmatch('[0-9a-f]{40}',b.get('final_freeze','')),'Final frozen binding required')
    require(b['config']['path']==CONFIG,'Exact final061 config required')
    config=load_bound(root,b['config'])
    require(path(root,CONFIG).read_bytes()==subprocess.check_output(['git','show',b['final_freeze']+':'+CONFIG],cwd=root),'Config freeze differs')
    require(config['implementation_only'] is False and config['global_source_audit_passed'] is True,'Implementation-only/unapproved fit blocked')
    require(config['experiment_id']==EXP and config['evaluation_start']=='2019-01-01' and config['evaluation_end']=='2024-12-31'
        and config['holdout_start']=='2025-01-01' and config['width_models']==list(CAPS) and config['train_window']==504
        and config['min_train']==60 and config['methods_by_mode']=={'midnight':list(METHODS)}
        and config['feature_sets']=={'fed_policy_context':GROUPS} and config['feature_columns']==FIELDS
        and config['control_predictive_mass_abs_tolerance']==MASS_TOL and config['promote_to_production'] is False,'Fixed experiment specification differs')
    require(config['expected_all_eligible_sessions']==1551 and config['primary_comparison']=='fed_values minus fed_quality'
        and config['control_zones_ticks_caps_support_weights_exact'] is True,'Frozen primary/control contract differs')
    factories={m:{'module':'src.models.fed_policy_context_v54','class':'FedPolicyContextRectangle',
                  'kwargs':{'kind':m.removeprefix('fed_')}} for m in METHODS}
    require(config['model_factories']==factories,'Fixed model factory differs')
    require(config['source_phase_a_freeze']==PHASE_A and config['python_version']==platform.python_version(),'Freeze/runtime differs')
    require(set(config['package_versions'])=={'numpy','scipy','scikit-learn','pandas','threadpoolctl'}
        and all(importlib.metadata.version(k)==v for k,v in config['package_versions'].items()),'Frozen dependencies differ')
    code=config['frozen_code_hashes'];require(REQUIRED_CODE<=set(code) and CONFIG not in code,'Code bindings incomplete/circular')
    require(b['frozen_code_hashes']==code,'Binding/config code set differs')
    for filename,digest in code.items():
        require(opaque_sha(root,filename)==digest and path(root,filename).read_bytes()==subprocess.check_output(['git','show',b['final_freeze']+':'+filename],cwd=root),'Final code freeze differs')
    expected=paths();roles=b['inputs'];require(set(roles)==set(expected),'Complete exact artifact roles required')
    require(all(roles[k]['path']==p for k,p in expected.items()),'Artifact role path changed')
    qa=load_bound(root,roles['source_qa']);fa=load_bound(root,roles['feature_audit'])
    require(qa['schema']=='FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54' and qa['global_audit_passed'] is True
        and qa['conditional_r1_documentary_review_passed'] is True,'External source approval absent')
    require(fa['schema']=='FED_POLICY_CONTEXT_INDEPENDENT_AUDIT_V54' and fa['audit_passed'] is True and fa['errors']==[]
        and fa['freeze_commit']==PHASE_A and fa['global_verification_sha256']==roles['source_qa']['sha256']
        and fa['counts']['rows']==4130 and fa['counts']['midnight_rows']==2065 and fa['counts']['training_midnights']==514
        and fa['counts']['validation_rows']==1551,'Independent feature approval absent')
    require(qa['evidence_level']==fa['evidence_level']=='conditional dated-primary-text documentary support','Source evidence grade changed')
    manifest=load_bound(root,roles['manifest']);phase_code=manifest['code_files_sha256']
    require(len(phase_code)==16 and all(code.get(k)==v for k,v in phase_code.items()),'All16 PhaseA sources must remain unchanged')
    require(code['scripts/audit_fed_policy_context_v54.py']=='c00ec6169d1bc54657a985405b14d106953fa10f09665b5e491c0432ca55adbc',
            'Frozen PhaseA auditor changed')
    for key,role in [('external_verification','source_qa'),('feature_audit','feature_audit'),('feature_audit_bindings','feature_audit_bindings')]:
        require(config[key]==roles[role],'Config approval binding differs')
    for key,role in [('feature_input_sha256','features'),('feature_manifest_sha256','manifest'),('feature_groups_sha256','groups'),('reference_manifest_sha256','reference_manifest')]:
        require(config[key]==roles[role]['sha256'],'Frozen input pin differs')
    require(config['feature_input']==expected['features'] and config['feature_manifest']==expected['manifest']
        and config['feature_groups_file']==expected['groups'],'Declared model data path changed')
    require(config['reference_manifest']==expected['reference_manifest'] and
        all(config['reference_journal_sha256'][expected['reference_'+c]]==roles['reference_'+c]['sha256'] for c in CAPS),'Pre-frozen022 references differ')
    reference_manifest=load_bound(root,roles['reference_manifest'])
    for cap in CAPS:
        item=roles['reference_'+cap]
        matches=[r for r in reference_manifest['journals'] if r['file'].replace('\\','/')==item['path']]
        require(len(matches)==1 and matches[0]['sha256']==item['sha256'],
                'Selected022 Scott reference is not uniquely bound by public manifest')
    for item in roles.values():require(opaque_sha(root,item['path'])==item['sha256'],'Artifact bytes changed before payload decode')
    require(roles['private_feature_audit']['sha256']==fa['private_audit_sha256'],'Private feature audit binding differs')
    from scripts.audit_fed_policy_context_v54 import preflight as feature_preflight
    feature_preflight(root,roles['feature_audit_bindings']['path'],roles['feature_audit_bindings']['sha256'])
    return config,roles,b


def main(argv=None):
    cli=argparse.ArgumentParser();cli.add_argument('--bindings',required=True);cli.add_argument('--bindings-sha256',required=True)
    args=cli.parse_args(argv);cfg,roles,b=preflight(ROOT,args.bindings,args.bindings_sha256)
    public='results/FED_POLICY_PREDICTIONS_V54_INDEPENDENT_AUDIT.json';private='data/processed/fed_policy_prediction_audit_v54.json'
    require(not path(ROOT,public).exists() and not path(ROOT,private).exists(),'Preserve previous audit attempt')
    # First market-feature/journal payload decode and any fit occur below.
    data=load_bound(ROOT,roles['features']);groups=load_bound(ROOT,roles['groups'])
    parent=load_bound(ROOT,roles['parent'])
    require(len(data)==4130 and sum(r['mode']=='midnight' for r in data)==2065,'Frozen feature population differs')
    for row in data:
        require(row['session']<'2025-01-01','Final reserve remains closed')
        for field in ('cutoff','end','feature_source_latest'):
            if row.get(field) is not None:row[field]=stamp(row[field])
    require(len(parent)==4130 and sum(r['mode']=='midnight' for r in parent)==2065,'Original parent population differs')
    for row in parent:
        require(row['session']<'2025-01-01','Original parent final reserve remains closed')
        for field in ('cutoff','end','feature_source_latest'):
            if row.get(field) is not None:row[field]=stamp(row[field])
    journals={(m,c):load_bound(ROOT,roles[m+'_'+c]) for m in METHODS for c in CAPS}
    references={c:load_bound(ROOT,roles['reference_'+c]) for c in CAPS}
    supports={m:load_support_bound(ROOT,roles[m+'_support'],m) for m in METHODS}
    from src.models.extension_distributions import MonthlyDistribution
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    with threadpool_limits(limits=1):
        try:
            result=replay(data,groups,journals,references,supports,
              lambda columns:MonthlyDistribution(columns,'leaf_forest',manage_threads=False),lambda columns:SmoothRectangle(columns,'scott'),
              expected_nonmissing=12360,expected_unknown=23,parent_data=parent)
        except Exception as exc:
            result={'audit_passed':False,'errors':[{'global':type(exc).__name__+': '+str(exc)}],
                    'comparisons':0,'baseline_reference_rows':0,'monthly_reconstructions':0,
                    'max_absolute_mass_difference':None,'private_reconstruction':[],
                    'nonmissing_forecasts':0,'missing_forecast_rows':12408,'unknown_targets_by_journal':{}}
    details=result.pop('private_reconstruction')
    with path(ROOT,private).open('x',encoding='utf-8',newline='\n') as stream:json.dump(safe(details),stream,indent=2);stream.write('\n')
    report=dict(schema='FED_POLICY_PREDICTIONS_V54_INDEPENDENT_AUDIT',**result,final_freeze=b['final_freeze'],
        source_phase_a_freeze=PHASE_A,all_eligible_sessions=1551,expected_journals=8,
        private_audit_sha256=opaque_sha(ROOT,private),binding_sha256=args.bindings_sha256,
        auditor_sha256=sha(Path(__file__).read_bytes()),mass_abs_tolerance=MASS_TOL,
        shared_forest_and_original_renderer=True,forensic_source_certificate=False)
    with path(ROOT,public).open('x',encoding='utf-8',newline='\n') as stream:json.dump(report,stream,indent=2);stream.write('\n')
    print(json.dumps({'audit_passed':report['audit_passed'],'comparisons':report['comparisons']}))
    if not report['audit_passed']:raise SystemExit(1)


if __name__=='__main__':main()
