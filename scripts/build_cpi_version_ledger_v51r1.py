"""Offline version-ledger candidate; explicit frozen preflight required before payload I/O.

No real run is authorized until root freezes code/protocol/preflight. No fetching.
"""
import argparse
import hashlib
import json
from pathlib import Path

from src.data.cpi_version_ledger_v51r1 import build_ledger, document_from_result, release_date

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_PREFLIGHT_SHA256 = 'a649e99aab1fd55079beaaca7ffe6d94d1d42acb8067fc212f60724eb1631488'
ROLES = {'candidates', 'capture_manifest', 'classifications', 'catalogue_review',
         'midnights', 'positive_corroboration_manifest'}
REQUIRED_CODE = {'src/data/cpi_version_ledger_v51r1.py',
                 'scripts/build_cpi_version_ledger_v51r1.py',
                 'tests/test_cpi_version_ledger_v51r1.py',
                 'docs/CPI_GLOBAL_VERSION_LEDGER_V51R1_PROTOCOL.md',
                 'results/CPI_LEDGER_FROZEN_PREFLIGHT_V51.json',
                 'tests/test_cpi_version_ledger_v51.py',
                 'src/data/cpi_version_ledger_v51.py', 'scripts/build_cpi_version_ledger_v51.py',
                 'docs/CPI_GLOBAL_VERSION_LEDGER_V51_PROTOCOL.md',
                 'src/data/cpi_headline_v51.py', 'src/data/cpi_headline_v51r3.py',
                 'docs/CPI_HEADLINE_EXTRACTION_V51R3_PROTOCOL.md',
                 'docs/CPI_HEADLINE_PIT_SOURCE_CONTRACT_V51.md'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inside(root, path):
    value = (root / path).resolve()
    if not value.is_relative_to(root.resolve()):
        raise ValueError('Artifact outside workspace')
    return value


def verify_preflight(root, path, expected_sha):
    """No candidate/source payload is decoded before a complete frozen hash check."""
    raw = inside(root, path).read_bytes()
    if sha(raw) != expected_sha:
        raise ValueError('Frozen preflight hash mismatch')
    p = json.loads(raw)
    if p.get('schema') != 'CPI_LEDGER_FROZEN_PREFLIGHT_V51R1' or not p.get('freeze_commit'):
        raise ValueError('Frozen preflight schema/commit required')
    if set(p['inputs']) != ROLES or not p.get('frozen_code_hashes'):
        raise ValueError('Complete frozen input/code inventory required')
    if not REQUIRED_CODE.issubset(p['frozen_code_hashes']):
        raise ValueError('Ledger/parser/protocol code freeze incomplete')
    if any(Path(value).name != 'cpi_version_ledger_v51r1.json' for value in p['outputs'].values()):
        raise ValueError('Separately named v51r1 ledger outputs required')
    if p['frozen_code_hashes'].get('results/CPI_LEDGER_FROZEN_PREFLIGHT_V51.json') != ORIGINAL_PREFLIGHT_SHA256:
        raise ValueError('Original failed preflight provenance changed')
    for name, expected in p['frozen_code_hashes'].items():
        if sha(inside(root, name).read_bytes()) != expected:
            raise ValueError('Frozen code drift: '+name)
    # Hash ALL primary input artifacts before any numeric JSON decoding.
    for item in p['inputs'].values():
        if sha(inside(root, item['path']).read_bytes()) != item['sha256']:
            raise ValueError('Frozen input drift: '+item['path'])
    return p


def build_proofs(classification, positive_manifest, combined, snapshots, transport):
    """Official corroborations, plus only the same national corrected-quote source."""
    proofs = {}
    transport_by_url = {row['url']: row for row in transport}
    for day, item in classification['proof_sources'].items():
        url = item['url']
        if url in snapshots:
            release = classification['releases'].get(url, {})
            if (release.get('route') != 'corrected_quote' or release.get('required') is not True
                    or release_date(url).isoformat() != day):
                raise ValueError('National proof source allowed only for its corrected-quote event')
            proof = {'source': url, 'snapshot': snapshots[url],
                     'transport': transport_by_url[url]}
        else:
            if url not in positive_manifest['documents']:
                raise ValueError('Positive proof URL outside frozen corroboration inventory')
            matching = [result for result in combined if '('+url+')' in result]
            if len(matching) != 1:
                raise ValueError('Proof document missing or repeated')
            proof = {'source': url, 'snapshot': document_from_result(matching[0], url)}
        proofs[day] = proof
    return proofs


def build_from_preflight(root, preflight_path, expected_sha):
    p = verify_preflight(root, preflight_path, expected_sha)
    def load(role):
        return json.loads(inside(root, p['inputs'][role]['path']).read_text(encoding='utf-8'))
    capture_manifest = load('capture_manifest')
    snapshots = {}
    transport = []
    # Verify every raw capture transport pair before candidate parsing/decoding.
    for row in capture_manifest['records']:
        raw = inside(root, row['capture_file']).read_bytes()
        if sha(raw) != row['wrapper_file_sha256']:
            raise ValueError('Raw wrapper drift')
        envelope = json.loads(raw)
        result = envelope['result']
        if envelope['url'] != row['url'] or sha(result.encode('utf-8')) != row['snapshot_string_sha256']:
            raise ValueError('Raw rendered-string drift')
        if row['url'] in snapshots:
            raise ValueError('Duplicate raw URL')
        snapshots[row['url']] = result
        transport.append({'url': row['url'], 'wrapper_sha256': sha(raw),
                          'decoded_string_sha256': sha(result.encode('utf-8'))})
    positive_manifest = load('positive_corroboration_manifest')
    combined = []
    for item in positive_manifest['captures']:
        raw = inside(root, item['path']).read_bytes()
        if sha(raw) != item['wrapper_sha256']:
            raise ValueError('Positive evidence wrapper drift')
        result = json.loads(raw)['result']
        if sha(result.encode('utf-8')) != item['decoded_string_sha256']:
            raise ValueError('Positive evidence string drift')
        combined.append(result)
    classification = load('classifications')
    proofs = build_proofs(classification, positive_manifest, combined, snapshots, transport)
    candidates = load('candidates')
    ledger, manifest = build_ledger(candidates['records'], snapshots,
        classification['releases'], load('catalogue_review')['catalogue_reconciliation'],
        load('midnights')['rows'], proofs)
    manifest['preflight_sha256'] = expected_sha
    manifest['freeze_commit'] = p['freeze_commit']
    manifest['source_transport_hashes'] = transport
    manifest['frozen_inputs'] = p['inputs']
    manifest['frozen_code_hashes'] = p['frozen_code_hashes']
    # No output overwrite, no readiness promotion. Independent QA is a later step.
    private = inside(root, p['outputs']['private_ledger'])
    public = inside(root, p['outputs']['public_manifest'])
    if not private.is_relative_to((root/'data/processed').resolve()) or not public.is_relative_to((root/'data/manifests').resolve()):
        raise ValueError('Private ledger/public metadata destinations required')
    if private.exists() or public.exists():
        raise ValueError('Immutable ledger output already exists')
    # Recheck primary hashes after computation, before persisting any output.
    verify_preflight(root, preflight_path, expected_sha)
    for row in capture_manifest['records']:
        if sha(inside(root, row['capture_file']).read_bytes()) != row['wrapper_file_sha256']:
            raise ValueError('Source changed during ledger build')
    for item in positive_manifest['captures']:
        if sha(inside(root, item['path']).read_bytes()) != item['wrapper_sha256']:
            raise ValueError('Corroboration changed during ledger build')
    private.parent.mkdir(parents=True, exist_ok=True)
    public.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(ledger, indent=2)+'\n').encode('utf-8')
    manifest['private_ledger_sha256'] = sha(raw)
    private.write_bytes(raw)
    public.write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', action='store_true', help='Build only AFTER root source/code freeze')
    parser.add_argument('--preflight', required=True)
    parser.add_argument('--frozen-preflight-sha256', required=True)
    args = parser.parse_args(argv)
    if not args.build:
        parser.error('--build explicitly required; preparation does not authorize real payload use')
    manifest = build_from_preflight(ROOT, args.preflight, args.frozen_preflight_sha256)
    print(json.dumps({'counts': manifest['counts'], 'readiness': False,
                      'global_audit_passed': False, 'independent_qa_required': True}))


if __name__ == '__main__':
    main()
