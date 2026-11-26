"""Independent CPI feature audit; no production builder/helper/resolver imports."""
from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo('America/New_York')
FM = 'data/manifests/cpi_context_features_v51.json'
DESTINATION = 'results/CPI_CONTEXT_V51_FEATURE_VERIFICATION.json'
EVIDENCE = 'conditional_R1_historical_dated_content_assumption'
COLUMNS = ('cpi_available', 'cpi_initial_release_age_days', 'cpi_headline_yoy_pct')
PROVENANCE = {'cpi_global_audit_passed', 'cpi_available_at', 'cpi_initial_release_date',
              'cpi_version_event_date', 'cpi_reference_month'}
COUNTS = {'parent_rows': 4130, 'midnight_rows': 2065, 'validation_rows': 1551,
          'events': 99, 'references': 97}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def path_in(root, name):
    value = (Path(root)/name).resolve()
    if not value.is_relative_to(Path(root).resolve()):
        raise ValueError('Source path outside workspace')
    return value


def checked_json(root, name, expected):
    raw = path_in(root, name).read_bytes()
    if sha(raw) != expected:
        raise ValueError('Artifact hash mismatch: '+name)
    return json.loads(raw)


def boundary(day):
    return datetime.combine(day+timedelta(days=1), time.min, NY)


def independent_events(rows, source_records):
    """Validate all metadata without touching ANY headline payload field."""
    events = []; ids = set(); initials = {}
    source = {r['url']: r for r in source_records}
    if len(source) != len(source_records):
        raise ValueError('Duplicate source URL metadata')
    for row in rows:
        month = row['reference_month']; initial = date.fromisoformat(row['initial_release_date'])
        event_day = date.fromisoformat(row['event_date'])
        if not re.fullmatch(r'\d{4}-\d{2}', month):
            raise ValueError('Canonical reference month required')
        ref = date.fromisoformat(month+'-01')
        if ref >= initial.replace(day=1) or not date(2016,1,1) <= initial <= date(2024,12,31) or event_day < initial:
            raise ValueError('Invalid event/reference chronology')
        identifier = month+'@'+event_day.isoformat()
        if row['event_id'] != identifier or identifier in ids:
            raise ValueError('Event ID/reference/date mismatch or duplicate')
        ids.add(identifier)
        if row.get('terminal_day_proven') is not True:
            raise ValueError('Missing terminal-day proof')
        if datetime.fromisoformat(row['available_at']) != boundary(event_day):
            raise ValueError('Event boundary is not next NY civil midnight')
        url = row['source_url']
        match = re.fullmatch(r'https://www\.bls\.gov/news\.release/archives/cpi_(\d{2})(\d{2})(\d{4})\.htm', url)
        if match is None:
            raise ValueError('Canonical national archive URL required')
        mm, dd, yyyy = map(int, match.groups())
        if date(yyyy, mm, dd) != initial:
            raise ValueError('Source URL initial-release date mismatch')
        src = source.get(url)
        if src is None or src.get('reference_month') != month:
            raise ValueError('Source metadata/reference month mismatch')
        if src.get('snapshot_string_sha256') != row['snapshot_string_sha256']:
            raise ValueError('Event/source snapshot binding mismatch')
        if src.get('printed_release_date') != initial.isoformat():
            raise ValueError('Source printed date mismatch')
        if month in initials and initials[month] != (initial, url):
            raise ValueError('One initial release/source per reference month required')
        initials[month] = (initial, url)
        events.append((month, event_day, initial, row))
    by_initial = sorted((initial, month) for month, (initial, _) in initials.items())
    if [m for _, m in by_initial] != sorted(initials):
        raise ValueError('Reference chronology regresses')
    return events


def independent_resolve(events, cutoff):
    """Filter dates first, resolve within month, then newest month; lazy target."""
    if cutoff.tzinfo is None or cutoff.astimezone(NY).time() != time.min:
        raise ValueError('Aware NY midnight required')
    if cutoff.astimezone(NY).year >= 2025:
        raise ValueError('Final reserve is closed')
    per_month = {}
    for month, event_day, initial, row in events:
        if boundary(event_day) > cutoff:
            continue
        if month not in per_month or event_day > per_month[month][1]:
            per_month[month] = (month, event_day, initial, row)
    if not per_month:
        raise ValueError('Required midnight has no proven source')
    month, event_day, initial, selected = per_month[max(per_month)]
    # The only numeric ledger read in the independent reconstruction.
    raw = selected['headline_yoy_pct']
    raw = raw() if callable(raw) else raw  # Synthetic poison fixtures only.
    if not isinstance(raw, str) or not re.fullmatch(r'[+-]?\d+\.\d', raw):
        raise ValueError('Selected signed one-decimal payload required')
    rate = Decimal(raw)
    return {'event_id': selected['event_id'], 'reference_month': month,
            'initial_release_date': initial.isoformat(), 'version_event_date': event_day.isoformat(),
            'available_at': boundary(event_day).isoformat(),
            'source_age_days': (cutoff.astimezone(NY).date()-initial).days,
            'headline_yoy_pct': float(rate), 'source_url': selected['source_url']}


def audit_rows(parent, output, ledger, source_records, *, global_audit_passed=False, counts=None):
    """Injected synthetic interface; real source_audit fixes production counts."""
    if global_audit_passed is not True:
        raise ValueError('External global source proof missing')
    counts = COUNTS if counts is None else counts
    if ledger.get('schema') != 'CPI_VERSION_LEDGER_PRIVATE_V51' or ledger.get('readiness') is not False:
        raise ValueError('Immutable candidate ledger identity required')
    if len(parent) != counts['parent_rows']:
        raise ValueError('Full parent cohort required')
    if any(r['session'] >= '2025-01-01' or r['mode'] not in ('midnight','globex_open') for r in parent):
        raise ValueError('Pre2025 original two-mode parent required')
    originals = [r for r in parent if r['mode'] == 'midnight']
    if len(originals) != counts['midnight_rows'] or len(output) != len(originals):
        raise ValueError('ALL original midnight subset required')
    if len({r['session'] for r in originals}) != len(originals):
        raise ValueError('Duplicate midnight session')
    if len(ledger['events']) != counts['events']:
        raise ValueError('Frozen event count changed')
    events = independent_events(ledger['events'], source_records)
    if len({e[0] for e in events}) != counts['references']:
        raise ValueError('Frozen selected reference count changed')
    if len(ledger['midnight_joins']) != len(originals):
        raise ValueError('ALL ledger joins required')
    validation = []; consumed = set(); previous = None
    for old, new, join in zip(originals, output, ledger['midnight_joins']):
        cut = datetime.fromisoformat(old['cutoff']); local = cut.astimezone(NY)
        if cut.tzinfo is None or local.time() != time.min or local.date().isoformat() != old['session']:
            raise ValueError('Parent session/cutoff mismatch')
        if previous is not None and cut <= previous:
            raise ValueError('Strict midnight order required')
        previous = cut
        if set(COLUMNS).intersection(old['features']) or PROVENANCE.intersection(old):
            raise ValueError('Parent already has CPI fields')
        if set(new) != set(old)|PROVENANCE or set(new['features']) != set(old['features'])|set(COLUMNS):
            raise ValueError('Exactly three predictors and declared provenance required')
        legacy = {k:v for k,v in new.items() if k not in PROVENANCE}
        legacy['features'] = {k:v for k,v in new['features'].items() if k not in COLUMNS}
        if canonical(legacy) != canonical(old):
            raise ValueError('Legacy field, feature, type or row order changed')
        chosen = independent_resolve(events, cut); consumed.add(chosen['event_id'])
        for key in ('event_id','reference_month','initial_release_date','available_at','source_age_days'):
            if join.get(key) != chosen[key]:
                raise ValueError('Independent event selection differs from approved join: '+key)
        if join['session'] != old['session'] or datetime.fromisoformat(join['cutoff']) != cut:
            raise ValueError('Ledger join key mismatch')
        features = [1., float(chosen['source_age_days']), chosen['headline_yoy_pct']]
        if canonical([new['features'][k] for k in COLUMNS]) != canonical(features):
            raise ValueError('Independent three-feature reconstruction mismatch')
        for key, value in {'cpi_global_audit_passed':True,
                           'cpi_available_at':chosen['available_at'],
                           'cpi_initial_release_date':chosen['initial_release_date'],
                           'cpi_version_event_date':chosen['version_event_date'],
                           'cpi_reference_month':chosen['reference_month']}.items():
            if type(new.get(key)) is not type(value) or new[key] != value:
                raise ValueError('CPI provenance mismatch: '+key)
        if '2019-01-01' <= old['session'] <= '2024-12-31':
            validation.append(new)
    if len(validation) != counts['validation_rows']:
        raise ValueError('Exact eligible validation subset changed')
    return {'rows_reconstructed':len(output), 'validation_rows':len(validation),
            'events_checked':len(events), 'reference_months_checked':counts['references'],
            'distinct_selected_events':len(consumed), 'legacy_exact':True,
            'all_three_features_and_provenance_exact':True}, validation


def _source_check(root, fm):
    if fm.get('schema') != 'CPI_CONTEXT_FEATURES_V51' or fm.get('global_audit_passed') is not True or fm.get('evidence_level') != EVIDENCE:
        raise ValueError('Approved conditional documentary feature manifest required')
    inputs = fm['frozen_inputs']; qa_item = inputs['global_verification']
    qa = checked_json(root, qa_item['path'], qa_item['sha256'])
    if qa.get('global_audit_passed') is not True or qa.get('evidence_level') != EVIDENCE:
        raise ValueError('External global proof missing')
    if qa.get('counts') != {'initial_captures':108,'selected_initial_releases':97,'events':99,'midnight_joins':2065}:
        raise ValueError('Global proof counts differ')
    # Public proof admission precedes private ledger/market JSON access.
    if qa['approved_artifact_sha256'] != fm['approved_artifact_sha256']:
        raise ValueError('Approved raw source bindings changed')
    bindings = dict(qa['approved_artifact_sha256'])
    for name,digest in fm['code_files_sha256'].items():
        if name in bindings and bindings[name] != digest:
            raise ValueError('Approved/code hash conflict')
        bindings[name] = digest
    for item in inputs.values():
        if item['path'] in bindings and bindings[item['path']] != item['sha256']:
            raise ValueError('Conflicting frozen artifact binding')
        bindings[item['path']] = item['sha256']
    for name, digest in bindings.items():
        if sha(path_in(root,name).read_bytes()) != digest:
            raise ValueError('Frozen input/code/raw source proof drift: '+name)
    preflight = checked_json(root,fm['preflight'],fm['preflight_sha256'])
    if (preflight.get('schema') != 'CPI_CONTEXT_BUILD_FROZEN_PREFLIGHT_V51'
            or preflight.get('freeze_commit') != fm['source_phase_a_freeze']
            or preflight.get('inputs') != inputs
            or preflight.get('frozen_code_hashes') != fm['code_files_sha256']):
        raise ValueError('Feature manifest differs from frozen build preflight')
    for role, field, hashfield in [('parent_input','input','input_sha256'),
                                  ('parent_manifest','parent_feature_manifest','parent_manifest_sha256'),
                                  ('parent_groups','parent_feature_groups','parent_feature_groups_sha256')]:
        if inputs[role] != {'path':fm[field],'sha256':fm[hashfield]}:
            raise ValueError('Feature parent lineage field contradiction')
    proof = checked_json(root, inputs['ledger_proof']['path'], inputs['ledger_proof']['sha256'])
    if proof.get('private_ledger_sha256') != inputs['private_ledger']['sha256'] or proof.get('readiness') is not False:
        raise ValueError('Immutable ledger proof/private binding mismatch')
    for item in proof['frozen_inputs'].values():
        if qa['approved_artifact_sha256'].get(item['path']) != item['sha256']:
            raise ValueError('Ledger source input not independently approved')
    for name,digest in proof['frozen_code_hashes'].items():
        if sha(path_in(root,name).read_bytes()) != digest:
            raise ValueError('Frozen ledger code drift')
    capture_item = proof['frozen_inputs']['capture_manifest']
    source_records = checked_json(root,capture_item['path'],capture_item['sha256'])['records']
    if len(source_records) != 108:
        raise ValueError('ALL108 source metadata records required')
    for r in source_records:
        raw = path_in(root,r['capture_file']).read_bytes()
        if sha(raw) != r['wrapper_file_sha256']:
            raise ValueError('Raw capture transport drift')
        envelope = json.loads(raw)
        if envelope['url'] != r['url'] or sha(envelope['result'].encode('utf-8')) != r['snapshot_string_sha256']:
            raise ValueError('Decoded raw source proof binding drift')
    parent = checked_json(root,inputs['parent_input']['path'],inputs['parent_input']['sha256'])
    ledger = checked_json(root,inputs['private_ledger']['path'],inputs['private_ledger']['sha256'])
    output = checked_json(root,fm['output'],fm['output_sha256'])
    audit, eligible = audit_rows(parent,output,ledger,source_records,global_audit_passed=True)
    parent_groups = checked_json(root,inputs['parent_groups']['path'],inputs['parent_groups']['sha256'])
    groups = checked_json(root,fm['feature_groups'],fm['feature_groups_sha256'])
    if groups != {**parent_groups,'cpi_context':list(COLUMNS)} or 'cpi_context' in parent_groups:
        raise ValueError('Feature groups or legacy group mapping changed')
    for name,digest in bindings.items():
        if sha(path_in(root,name).read_bytes()) != digest:
            raise ValueError('Source changed during independent audit')
    return audit,eligible


def verify_feature_lineage(manifest, fm, root=ROOT):
    """Replay-audit compatibility: return feature manifest and exact1551 rows."""
    if manifest is not None:
        if manifest.get('feature_input',fm['output']) != fm['output'] or manifest.get('feature_input_sha256',fm['output_sha256']) != fm['output_sha256']:
            raise ValueError('Forecast input does not match frozen feature lineage')
    _, eligible = _source_check(root,fm)
    return fm,eligible


def source_audit(*, root=ROOT, feature_manifest=None, source_freeze=None):
    """Actual source/cache I/O only when root explicitly authorizes this call."""
    fm_path = FM if feature_manifest is None else feature_manifest
    if not isinstance(fm_path,str):
        raise ValueError('Feature manifest path required for raw hash binding')
    fm_raw = path_in(root,fm_path).read_bytes(); fm = json.loads(fm_raw)
    if source_freeze is not None and source_freeze != fm['source_phase_a_freeze']:
        raise ValueError('Requested source freeze mismatch')
    audit,_ = _source_check(root,fm)
    report = {'schema':'CPI_CONTEXT_FEATURE_VERIFICATION_V51','status':'PASS',**audit,
        'feature_input_sha256':fm['output_sha256'],'feature_manifest_sha256':sha(fm_raw),
        'source_phase_a_freeze':fm['source_phase_a_freeze'],
        'global_proof_evidence_level':EVIDENCE,'source_audit_script_sha256':sha(Path(__file__).read_bytes()),
        'audit_script_sha256':sha(Path(__file__).read_bytes()),
        'scores_read':False,'forecasts_replayed':0,'fits':0,'scores':0,
        'historical_receipts_certified':False,'publisher_historical_bytes_certified':False,
        'production_allowed':False,'final_test_opened':False}
    destination = path_in(root,DESTINATION)
    raw = (json.dumps(report,indent=2)+'\n').encode('utf-8')
    if destination.exists():
        if destination.read_bytes() != raw:
            raise ValueError('Immutable feature verification output already differs')
    else:
        destination.parent.mkdir(parents=True,exist_ok=True)
        with destination.open('xb') as stream:
            stream.write(raw)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only',action='store_true')
    parser.add_argument('--source-freeze',required=True)
    args=parser.parse_args(argv)
    if not args.source_only:
        parser.error('--source-only explicitly required; no scoring supported')
    print(json.dumps(source_audit(source_freeze=args.source_freeze)))


if __name__ == '__main__':
    main()
