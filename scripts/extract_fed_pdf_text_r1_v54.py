"""Separately frozen text-only documentary comparison; never source self-approval."""
import argparse
from datetime import date, datetime
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import fed_policy_pdf_v54 as parser
from src.data.fed_policy_v54 import admissible_at

PDF_FREEZE = '67b897106f0b1b88d0c4cc2cf20ee251119e5645'
PROTOCOL = 'docs/FED_POLICY_PDF_TEXT_R1_EXTRACTION_PROTOCOL.md'
SCRIPT = 'scripts/extract_fed_pdf_text_r1_v54.py'
TESTS = 'tests/test_extract_fed_pdf_text_r1_v54.py'
FORMAT = 'data/manifests/fed_policy_version_pdf_format_review_v54.json'
HTML_PRIVATE = 'data/processed/fed_primary_candidates_2016_2024_v54r1_comparator_R2.json'
HTML_PUBLIC = 'data/manifests/fed_primary_extraction_2016_2024_v54r1_comparator_R2.json'
PRIVATE = 'data/processed/fed_pdf_text_r1_candidates_v54.json'
PUBLIC = 'data/manifests/fed_pdf_text_r1_extraction_v54.json'
BINDINGS = {
    'src/data/fed_policy_pdf_v54.py': '391bd588b7f923f87f6e3306229714f37bd6a8ab2baa072bb21c8b274718ea86',
    'src/data/fed_policy_v54.py': 'b44252bf90756875decd6503dbfe24ba2df2e0b8aa1a6ed99994def7b52d502c',
    FORMAT: '239c225c2085500e5e04a700af05e33f61418ee2bcedc18bbd45669db55f52c9',
    HTML_PRIVATE: '5076bdd46d90a7002c6d33c29400dabeb624ea7b6ed9ca923396883bcc6a5c18',
    HTML_PUBLIC: '339749798c9431c919ff9282e10f9c1504212dc213f6e75c9a847ee439928730',
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def load(path):
    return json.loads((ROOT/path).read_bytes())


def git_bytes(freeze, path):
    return subprocess.check_output(['git', 'show', freeze+':'+path], cwd=ROOT)


def preflight(freeze):
    if not isinstance(freeze, str) or re.fullmatch('[0-9a-f]{40}', freeze) is None:
        raise ValueError('New reviewed full protocol freeze required')
    if freeze == PDF_FREEZE:
        raise ValueError('R0 freeze cannot authorize text-only R1')
    for path in (PROTOCOL, SCRIPT, TESTS, 'docs/FED_POLICY_PDF_TEXT_ONLY_METHOD_REVIEW_V54.md'):
        if (ROOT/path).read_bytes() != git_bytes(freeze, path):
            raise ValueError('New protocol freeze mismatch: '+path)
    for path, digest in BINDINGS.items():
        if sha((ROOT/path).read_bytes()) != digest:
            raise ValueError('Bound input hash mismatch: '+path)
    for path in ('src/data/fed_policy_pdf_v54.py', 'src/data/fed_policy_v54.py',
                 'docs/FED_POLICY_PDF_EXTRACTION_V54_PROTOCOL.md'):
        if (ROOT/path).read_bytes() != git_bytes(PDF_FREEZE, path):
            raise ValueError('Original PDF/source freeze changed: '+path)
    if any((ROOT/p).exists() for p in (PRIVATE, PUBLIC)):
        raise FileExistsError('Preserve previous text-only attempt outputs')
    manifest = load(FORMAT)
    docs = manifest['supplemental_primary_documents']
    if len(docs) != 2 or {r['url'] for r in docs} != set(parser.OBSERVED):
        raise ValueError('Exactly two observed supplemental PDFs required')
    # Validate all identities and ALL raw wrapper hashes before decoding bodies.
    cases = {r['announcement_date']: r for r in manifest['html_update_cases']}
    if set(cases) != {'2018-01-31', '2019-10-11'}:
        raise ValueError('Exactly two preserved HTML-update cases required')
    for doc in docs:
        parser.statement_date(doc['url'], parser.OBSERVED)
        if sha((ROOT/doc['capture']).read_bytes()) != doc['wrapper_sha256']:
            raise ValueError('PDF wrapper hash mismatch')
    for case in cases.values():
        if sha((ROOT/case['capture_file']).read_bytes()) != case['wrapper_sha256']:
            raise ValueError('HTML wrapper hash mismatch')
    return docs, cases


def exact_pair(parsed):
    # Stored default=str rational values, never float coercion or text repair.
    result = tuple(Fraction(parsed[k]) for k in ('target_lower_pct', 'target_upper_pct'))
    if not 0 <= result[0] < result[1]:
        raise ValueError('Invalid exact rational target pair')
    return result


def serial(value):
    return json.loads(json.dumps(value, default=str))


def immutable(path, value):
    path = ROOT/path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, indent=2)+'\n')


def extract(freeze):
    docs, cases = preflight(freeze)
    html_private, html_public = load(HTML_PRIVATE), load(HTML_PUBLIC)
    if len(html_private['records']) != 75 or html_public['parsed'] != 75 or html_public['failed'] != 0:
        raise ValueError('Frozen complete75 HTML extraction required')
    candidates = {r['url']: r['parsed'] for r in html_private['records'] if r['status'] == 'parsed'}
    source_rows = {r['url']: r for r in html_public['records']}
    private, public = [], []
    for doc in docs:
        url = doc['url']; day = parser.statement_date(url, parser.OBSERVED)
        case = cases[day.isoformat()]
        entry = {'url': url, 'announcement_date': day.isoformat(), 'capture_file': doc['capture'],
                 'wrapper_sha256': doc['wrapper_sha256'], 'decoded_string_sha256': doc['decoded_string_sha256'],
                 'readiness': False, 'visual_verification': 'PENDING', 'independent_field_review': 'PENDING'}
        try:
            if sha((ROOT/'src/data/fed_policy_pdf_v54.py').read_bytes()) != BINDINGS['src/data/fed_policy_pdf_v54.py']:
                raise ValueError('Frozen parser changed before PDF parse')
            wrapper = load(doc['capture']); text = wrapper['result']
            if wrapper['url'] != url or sha(text.encode()) != doc['decoded_string_sha256']:
                raise ValueError('PDF decoded identity mismatch')
            html_wrapper = load(case['capture_file'])
            if html_wrapper['url'] != case['url'] or sha(html_wrapper['result'].encode()) != case['decoded_string_sha256']:
                raise ValueError('HTML decoded identity mismatch')
            source = source_rows[case['url']]
            if any(source[k] != case[k] for k in ('wrapper_sha256', 'decoded_string_sha256')):
                raise ValueError('HTML public provenance mismatch')
            parsed = parser.parse_snapshot(text, url, observed_urls=parser.OBSERVED)
            prior = candidates[case['url']]
            if prior['initial_announcement_date'] != day.isoformat() or prior['url'] != case['url']:
                raise ValueError('HTML private announcement identity mismatch')
            agreement = exact_pair(parsed) == exact_pair(prior)
            if not agreement:
                raise ValueError('Exact BOTH-bound PDF/HTML pair disagreement')
            update = date.fromisoformat(case['last_update_date'])
            provenance = {
                'initial_pdf_candidate': {'source_url': url, 'event_date': day.isoformat(),
                    'admissible_at': admissible_at(day).isoformat(), 'evidence': 'conditional dated primary text'},
                'later_html_update_candidate': {'source_url': case['url'], 'event_date': update.isoformat(),
                    'admissible_at': admissible_at(update).isoformat(), 'explanation': 'unknown; not asserted target correction'},
                'directive_effective_date': serial(parsed['directive_effective_date']),
                'policy_events_constructed': False,
            }
            private.append({'url': url, 'status': 'pair_agrees_pending_independent_proof',
                            'parsed_pdf': serial(parsed), 'html_url': case['url'], 'provenance': provenance})
            entry.update(status='pair_agrees_pending_independent_proof', both_bound_pair_agreement=True,
                source_kind=parsed['source_kind'], route=parsed['route'], route_locators=parsed['route_locators'],
                printed_header_locators=parsed['printed_header_locators'], rendered_page_spans=parsed['rendered_page_spans'],
                pages=parsed['pages_observed'], lines=parsed['lines_observed'], provenance=provenance,
                html_wrapper_sha256=case['wrapper_sha256'], html_decoded_string_sha256=case['decoded_string_sha256'])
        except Exception as exc:
            error = type(exc).__name__+': '+str(exc)
            entry.update(status='failed', error=error)
            private.append({'url': url, 'status': 'failed', 'error': error})
        public.append(entry)
    common = {'freeze_commit': freeze, 'pdf_r0_freeze': PDF_FREEZE, 'input_hashes': BINDINGS,
              'evidence_level': 'conditional dated-primary-text documentary support',
              'visual_verification': 'PENDING', 'layout_certificate': False, 'historical_bytes_certificate': False,
              'readiness': False, 'global_audit_passed': False, 'policy_events_built': 0,
              'features_built': False, 'fits': 0, 'scores': 0}
    immutable(PRIVATE, dict(schema='FED_PDF_TEXT_R1_CANDIDATES_V54', **common, records=private))
    immutable(PUBLIC, dict(schema='FED_PDF_TEXT_R1_EXTRACTION_V54', **common, records=public,
        private_sha256=sha((ROOT/PRIVATE).read_bytes()), script_sha256=sha((ROOT/SCRIPT).read_bytes()),
        attempted=len(public), agreed=sum(r.get('both_bound_pair_agreement') is True for r in public),
        failed=sum(r['status'] == 'failed' for r in public),
        limitations=['No layout/publisher-byte/receipt certificate.', 'HTML updates unexplained; no absence claim.',
                     'Independent field identity, applicable correction review and ALL2065 joins remain pending.']))
    print(json.dumps({'attempted': len(public), 'agreed': sum(r.get('both_bound_pair_agreement') is True for r in public),
                      'failed': sum(r['status'] == 'failed' for r in public), 'readiness': False}))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--freeze', required=True)
    cli.add_argument('--extract', action='store_true')
    args = cli.parse_args()
    if not args.extract:
        raise ValueError('Explicit separately authorized --extract required')
    extract(args.freeze)
