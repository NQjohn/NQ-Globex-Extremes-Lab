"""Prepare/build CPI context only after frozen external ALL-midnight source QA.

No fetching, release parsing, fitting or scoring. The CLI requires an exact
preflight-file SHA; a readiness=False private candidate is never self-approved.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.cpi_headline_v51 import NY, ReleaseEvent, admissible_at
from src.features.cpi_context_v51 import COLUMNS, augment_rows

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'data/processed/market_math_examples_v8.json'
PARENT = 'data/manifests/market_math_features_v8.json'
PARENT_GROUPS = 'configs/market_math_feature_groups_v8.json'
LEDGER = 'data/processed/cpi_version_ledger_v51r1.json'
LEDGER_PROOF = 'data/manifests/cpi_version_ledger_v51r1.json'
GLOBAL_QA = 'results/CPI_VERSION_LEDGER_V51_GLOBAL_VERIFICATION.json'
MIDNIGHTS = 'data/manifests/cpi_required_midnights_v51.json'
OUTPUT = 'data/processed/cpi_context_examples_v51.json'
GROUPS = 'configs/cpi_context_feature_groups_v51.json'
MANIFEST = 'data/manifests/cpi_context_features_v51.json'
PROTOCOL = 'docs/CPI_CONTEXT_BUILD_V51_PROTOCOL.md'
EVIDENCE = 'conditional_R1_historical_dated_content_assumption'
ROLES = {'parent_input': INPUT, 'parent_manifest': PARENT, 'parent_groups': PARENT_GROUPS,
         'private_ledger': LEDGER, 'ledger_proof': LEDGER_PROOF,
         'global_verification': GLOBAL_QA, 'required_midnights': MIDNIGHTS}
OUTPUTS = {'examples': OUTPUT, 'groups': GROUPS, 'manifest': MANIFEST}
EXPECTED_COUNTS = {'parent_rows': 4130, 'midnight_rows': 2065, 'validation_rows': 1551,
                   'events': 99, 'selected_initial_releases': 97}
REQUIRED_CODE = {
    'scripts/build_cpi_context_v51.py', 'tests/test_cpi_context_builder_v51.py', PROTOCOL,
    'src/features/cpi_context_v51.py', 'src/models/cpi_context_v51.py',
    'tests/test_cpi_context_v51.py', 'configs/midnight_cpi_context_v51.json',
    'docs/MIDNIGHT_CPI_CONTEXT_V51_PROTOCOL.md', 'src/data/cpi_headline_v51.py',
    'scripts/collect_cpi_release_metadata_v51.py', 'src/models/smooth_rectangle_v12.py',
    'src/models/extension_distributions.py', 'src/models/indicator_research.py',
}
PROVENANCE = {'cpi_global_audit_passed', 'cpi_available_at', 'cpi_initial_release_date',
              'cpi_version_event_date', 'cpi_reference_month'}
PROOF_INPUT_ROLES = {'candidates', 'capture_manifest', 'classifications', 'catalogue_review',
                     'midnights', 'positive_corroboration_manifest'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inside(root, name):
    path = Path(name)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Relative workspace artifact required')
    resolved = (Path(root) / path).resolve()
    if not resolved.is_relative_to(Path(root).resolve()):
        raise ValueError('Artifact outside workspace')
    return resolved


def canonical_path(name):
    return Path(name).as_posix()


def valid_sha(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def verified_json(root, item):
    """Decode the SAME raw buffer whose frozen hash was just checked."""
    raw = inside(root, item['path']).read_bytes()
    if sha(raw) != item['sha256']:
        raise ValueError('Frozen input drift before JSON decode: ' + item['path'])
    return json.loads(raw)


def verify_preflight(root, path, expected_sha):
    """Verify raw identities and external gate BEFORE private ledger JSON decode."""
    if not valid_sha(expected_sha):
        raise ValueError('Explicit frozen preflight SHA256 required')
    raw = inside(root, path).read_bytes()
    if sha(raw) != expected_sha:
        raise ValueError('Frozen preflight hash mismatch')
    preflight = json.loads(raw)
    if preflight.get('schema') != 'CPI_CONTEXT_BUILD_FROZEN_PREFLIGHT_V51':
        raise ValueError('CPI context preflight schema required')
    if not re.fullmatch(r'[0-9a-f]{40}', preflight.get('freeze_commit', '')):
        raise ValueError('Explicit code/protocol freeze commit required')
    if preflight.get('expected_counts') != EXPECTED_COUNTS or preflight.get('outputs') != OUTPUTS:
        raise ValueError('Full midnight cohort and fixed output paths required')
    inputs = preflight.get('inputs', {})
    if set(inputs) != set(ROLES):
        raise ValueError('Complete source/proof/parent inventory required')
    for role, name in ROLES.items():
        if inputs[role].get('path') != name or not valid_sha(inputs[role].get('sha256')):
            raise ValueError('Unexpected frozen input role: ' + role)
    code = preflight.get('frozen_code_hashes', {})
    if not REQUIRED_CODE.issubset(code):
        raise ValueError('Builder/helper/model/protocol freeze incomplete')
    for name, expected in code.items():
        if not canonical_path(name).startswith(('src/', 'scripts/', 'tests/', 'docs/', 'configs/')):
            raise ValueError('Source payload cannot appear in code inventory')
        if not valid_sha(expected) or sha(inside(root, name).read_bytes()) != expected:
            raise ValueError('Frozen code drift: ' + name)
    # Only the public approval is decoded first. A false/1/string gate must not
    # even hash the private ledger or decode any private candidate JSON.
    qa_item = inputs['global_verification']
    qa_raw = inside(root, qa_item['path']).read_bytes()
    if sha(qa_raw) != qa_item['sha256']:
        raise ValueError('Global verification artifact hash mismatch')
    qa = json.loads(qa_raw)
    if qa.get('schema') != 'CPI_VERSION_LEDGER_GLOBAL_VERIFICATION_V51' or qa.get('global_audit_passed') is not True:
        raise ValueError('External global ALL-midnight CPI source audit pending')
    if qa.get('evidence_level') != EVIDENCE:
        raise ValueError('Declared R1 documentary evidence level required')
    if qa.get('counts') != {'initial_captures': 108, 'selected_initial_releases': 97,
                            'events': 99, 'midnight_joins': 2065}:
        raise ValueError('External proof must cover ALL required versions and midnights')
    approved = qa.get('approved_artifact_sha256', {})
    if not isinstance(approved, dict) or not approved:
        raise ValueError('External approved artifact bindings required')
    # Check every declared primary input by bytes before loading public proof or
    # private values. Parent groups/manifest are code-preflight bound, even when
    # external source QA did not independently approve feature-group metadata.
    for item in inputs.values():
        if sha(inside(root, item['path']).read_bytes()) != item['sha256']:
            raise ValueError('Frozen input drift: ' + item['path'])
    for role in ['private_ledger', 'ledger_proof', 'parent_input', 'required_midnights']:
        item = inputs[role]
        if approved.get(item['path']) != item['sha256']:
            raise ValueError('External QA does not approve exact input: ' + role)
    for name, expected in approved.items():
        if not valid_sha(expected) or sha(inside(root, name).read_bytes()) != expected:
            raise ValueError('Approved source proof drift: ' + name)
    proof = verified_json(root, inputs['ledger_proof'])
    if proof.get('schema') != 'CPI_VERSION_LEDGER_PROOF_V51' or proof.get('evidence_level') != EVIDENCE:
        raise ValueError('Frozen ledger proof identity required')
    if proof.get('global_audit_passed') is not False or proof.get('readiness') is not False:
        raise ValueError('Candidate proof must remain unpromoted; external approval is separate')
    if proof.get('private_ledger_sha256') != inputs['private_ledger']['sha256']:
        raise ValueError('Ledger proof/private bytes binding mismatch')
    if proof.get('counts') != {'initial_captures': 108, 'selected_initial_releases': 97,
                              'events': 99, 'catalogue_classifications': 99, 'midnight_joins': 2065}:
        raise ValueError('Complete ledger proof counts required')
    frozen_inputs = proof.get('frozen_inputs', {})
    if set(frozen_inputs) != PROOF_INPUT_ROLES:
        raise ValueError('Ledger input proof bindings required')
    for item in frozen_inputs.values():
        if approved.get(item['path']) != item['sha256']:
            raise ValueError('Unapproved ledger proof input: ' + item['path'])
    if frozen_inputs['midnights'] != inputs['required_midnights']:
        raise ValueError('Ledger proof uses different required-midnight metadata')
    keys = verified_json(root, inputs['required_midnights'])
    if (keys.get('schema') != 'CPI_REQUIRED_MIDNIGHT_KEYS_V51'
            or keys.get('source_sha256', {}).get(INPUT) != inputs['parent_input']['sha256']
            or len(keys.get('rows', [])) != EXPECTED_COUNTS['midnight_rows']):
        raise ValueError('Required-midnight metadata must bind the original parent input')
    parent = verified_json(root, inputs['parent_manifest'])
    if parent.get('output_sha256') != inputs['parent_input']['sha256']:
        raise ValueError('Original v8 parent manifest/input mismatch')
    # The private candidate readiness remains false; only independent external QA
    # permits the next stage. Never mutate/promote the ledger or proof in place.
    return preflight, qa


def lazy_events(event_rows, *, global_audit_passed=False, consumed=None):
    """Read event metadata now; decode a signed Decimal ONLY in chosen callback."""
    if global_audit_passed is not True:
        raise ValueError('External global CPI source audit pending')
    events, ids = [], set()
    for row in event_rows:
        initial, day = date.fromisoformat(row['initial_release_date']), date.fromisoformat(row['event_date'])
        reference = row['reference_month']
        if not re.fullmatch(r'\d{4}-\d{2}', reference) or date.fromisoformat(reference + '-01') >= initial.replace(day=1):
            raise ValueError('Canonical preceding reference month required')
        if not date(2016, 1, 1) <= initial <= date(2024, 12, 31) or day < initial:
            raise ValueError('Invalid initial release or correction chronology')
        identifier = row['event_id']
        if identifier != reference + '@' + day.isoformat() or identifier in ids:
            raise ValueError('Unique version event identity required')
        ids.add(identifier)
        if row.get('terminal_day_proven') is not True:
            raise ValueError('Every ledger terminal day must be proven')
        available = datetime.fromisoformat(row['available_at'])
        if available.tzinfo is None or available != admissible_at(day):
            raise ValueError('Next NY civil midnight event boundary required')
        order = row.get('order_within_day')
        if order is not None and type(order) is not int:
            raise ValueError('Documented integer event order required')
        def payload(record=row, event_id=identifier):
            literal = record['headline_yoy_pct']
            if not isinstance(literal, str) or not re.fullmatch(r'[+-]?\d+\.\d', literal):
                raise ValueError('Raw signed one-decimal string required')
            value = Decimal(literal)
            if not value.is_finite():
                raise ValueError('Finite Decimal target required')
            if consumed is not None:
                consumed.add(event_id)
            return value
        events.append(ReleaseEvent(reference, initial, day, payload,
                                   order_within_day=order, terminal_day_proven=True))
    return events


def reconstruct(parent_rows, ledger, *, global_audit_passed=False, expected_counts=None):
    """Pure injected reconstruction; custom counts are for synthetic tests only."""
    if global_audit_passed is not True:
        raise ValueError('External global CPI source audit pending')
    counts = EXPECTED_COUNTS if expected_counts is None else expected_counts
    if ledger.get('schema') != 'CPI_VERSION_LEDGER_PRIVATE_V51' or ledger.get('readiness') is not False:
        raise ValueError('Immutable unpromoted private ledger required')
    if len(parent_rows) != counts['parent_rows']:
        raise ValueError('Complete original parent cohort required')
    if any(row['session'] >= '2025-01-01' or row['mode'] not in ('midnight', 'globex_open') for row in parent_rows):
        raise ValueError('Original pre2025 two-mode parent required')
    midnight = [row for row in parent_rows if row['mode'] == 'midnight']
    if len(midnight) != counts['midnight_rows'] or len({row['session'] for row in midnight}) != len(midnight):
        raise ValueError('ALL unique midnight rows required')
    cuts = [datetime.fromisoformat(str(row['cutoff'])) for row in midnight]
    if any(c.tzinfo is None or c.astimezone(NY).time().isoformat() != '00:00:00'
           or row['session'] != c.astimezone(NY).date().isoformat()
           for row, c in zip(midnight, cuts)):
        raise ValueError('Midnight NY session/cutoff mismatch')
    if cuts != sorted(cuts) or len(set(cuts)) != len(cuts):
        raise ValueError('Strict chronological midnight cohort required')
    if sum('2019-01-01' <= row['session'] <= '2024-12-31' for row in midnight) != counts['validation_rows']:
        raise ValueError('ALL validation sessions must remain')
    if any(PROVENANCE.intersection(row) or set(COLUMNS).intersection(row['features']) for row in midnight):
        raise ValueError('CPI augmentation would overwrite legacy data')
    joins = ledger['midnight_joins']
    if len(joins) != len(midnight) or [(r['session'], datetime.fromisoformat(r['cutoff'])) for r in joins] != list(zip([r['session'] for r in midnight], cuts)):
        raise ValueError('Ledger must approve exact ordered parent midnight keys')
    raw_events = ledger['events']
    if len(raw_events) != counts['events'] or len({r['initial_release_date'] for r in raw_events}) != counts['selected_initial_releases']:
        raise ValueError('Complete frozen version-event cohort required')
    consumed = set()
    events = lazy_events(raw_events, global_audit_passed=True, consumed=consumed)
    output = augment_rows(midnight, events, global_audit_passed=True)
    by_year = {}
    for old, new, join in zip(midnight, output, joins):
        for key, value in old.items():
            if key == 'features':
                if any(new[key][k] != v for k, v in value.items()):
                    raise ValueError('Legacy feature changed')
            elif new[key] != value:
                raise ValueError('Legacy field changed')
        if new['cpi_available_at'] is None:
            raise ValueError('Approved required ledger cannot silently yield absence')
        event_id = new['cpi_reference_month'] + '@' + new['cpi_version_event_date']
        if (event_id != join['event_id'] or new['cpi_reference_month'] != join['reference_month']
                or new['cpi_initial_release_date'] != join['initial_release_date']
                or datetime.fromisoformat(new['cpi_available_at']) != datetime.fromisoformat(join['available_at'])
                or new['features'][COLUMNS[1]] != join['source_age_days']):
            raise ValueError('Resolved version differs from independently approved midnight join')
        year = old['session'][:4]
        count = by_year.setdefault(year, {'midnight_rows': 0, 'cpi_available': 0})
        count['midnight_rows'] += 1
        count['cpi_available'] += int(new['features'][COLUMNS[0]] == 1.)
    return output, {'rows': len(output), 'validation_rows': counts['validation_rows'],
                    'globex_open_rows_omitted': len(parent_rows) - len(output),
                    'availability_by_year': by_year, 'distinct_payload_events_called': len(consumed),
                    'legacy_fields_features_and_order_preserved': True,
                    'exact_approved_midnight_joins_reproduced': True}


def immutable_write(root, name, value):
    path = inside(root, name)
    raw = (json.dumps(value, indent=2, allow_nan=False) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    return sha(raw)


def build_from_preflight(root, path, expected_sha):
    p, qa = verify_preflight(root, path, expected_sha)
    if any(inside(root, name).exists() for name in OUTPUTS.values()):
        raise FileExistsError('Immutable CPI feature output already exists')
    def load(role):
        return verified_json(root, p['inputs'][role])
    # First private numeric-ledger JSON decoding occurs only after ALL above gates.
    ledger = load('private_ledger')
    output, audit = reconstruct(load('parent_input'), ledger, global_audit_passed=True)
    groups = load('parent_groups')
    if 'cpi_context' in groups:
        raise ValueError('Existing CPI feature group cannot be overwritten')
    groups['cpi_context'] = COLUMNS
    verify_preflight(root, path, expected_sha)  # No input changed during computation.
    output_sha = immutable_write(root, OUTPUT, output)
    groups_sha = immutable_write(root, GROUPS, groups)
    manifest = {'schema': 'CPI_CONTEXT_FEATURES_V51', 'source_phase_a_freeze': p['freeze_commit'],
                'preflight': canonical_path(path), 'preflight_sha256': expected_sha,
                'global_verification': GLOBAL_QA, 'global_verification_sha256': p['inputs']['global_verification']['sha256'],
                'global_audit_passed': True, 'evidence_level': EVIDENCE,
                'private_ledger_candidate_readiness': False, 'private_ledger_unchanged': True,
                'input': INPUT, 'input_sha256': p['inputs']['parent_input']['sha256'],
                'parent_feature_manifest': PARENT, 'parent_manifest_sha256': p['inputs']['parent_manifest']['sha256'],
                'parent_feature_groups': PARENT_GROUPS, 'parent_feature_groups_sha256': p['inputs']['parent_groups']['sha256'],
                'output': OUTPUT, 'output_sha256': output_sha,
                'feature_groups': GROUPS, 'feature_groups_sha256': groups_sha,
                'new_columns': COLUMNS, 'frozen_inputs': p['inputs'],
                'approved_artifact_sha256': qa['approved_artifact_sha256'],
                'code_files_sha256': p['frozen_code_hashes'], **audit,
                'source_availability_mask_created': False, 'proven_absence_substitution_used': False,
                'numeric_values_in_manifest': False, 'predictive_metrics_calculated': False,
                'fits': 0, 'scores': 0, 'holdout_price_rows_read': 0,
                'historical_receipts_certified': False, 'publisher_historical_bytes_certified': False,
                'final_test_opened': False, 'production_allowed': False,
                'limitations': ['External approval is conditional R1 documentary evidence, not forensic historical bytes.',
                                'Candidate ledger and original parent remain unchanged; unknown versions abort the whole build.',
                                'Quality/values later assess numeric age and level jointly; no rate-only attribution.',
                                'All1551validation sessions remain; calendar/ATR/vintage/receipt limits are inherited.']}
    immutable_write(root, MANIFEST, manifest)
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preflight', required=True)
    parser.add_argument('--frozen-preflight-sha256', required=True)
    args = parser.parse_args(argv)
    if not args.build:
        parser.error('--build explicitly required after root freeze and global proof')
    report = build_from_preflight(ROOT, args.preflight, args.frozen_preflight_sha256)
    print(json.dumps({key: report[key] for key in ['rows', 'validation_rows', 'availability_by_year',
                      'global_audit_passed', 'predictive_metrics_calculated']}))


if __name__ == '__main__':
    main()
