"""Combine observed statement metadata; no body fetch or numerical rate parsing."""
from collections import Counter
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]


def primary_metadata(url, day, observed):
    actual = date.fromisoformat(day)
    if not date(2016, 1, 1) <= actual <= date(2024, 12, 31):
        raise ValueError('Announcement outside source budget')
    parsed, original = urlsplit(url), urlsplit(observed)
    if parsed.scheme != 'https' or parsed.netloc != 'www.federalreserve.gov':
        raise ValueError('Official statement source required')
    match = re.fullmatch(r'/newsevents/pressreleases/monetary(\d{8})a\.htm', parsed.path)
    if match is None:
        raise ValueError('Main statement HTML candidate required; no implementation a1 fallback')
    if datetime.strptime(match.group(1), '%Y%m%d').date() != actual:
        raise ValueError('Observed release date and URL disagree')
    if (original.scheme, original.netloc, original.path) != (parsed.scheme, parsed.netloc, parsed.path):
        raise ValueError('Canonical path must come from the observed URL, not a synthesized date')
    canonical = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, '', ''))
    return dict(announcement_date=day, primary_candidate_url=canonical,
                observed_request_url=observed, query_free_identity_derived=observed != canonical,
                source_kind='main_statement_HTML_candidate_body_unverified',
                body_fetched=False, printed_release_date_verified=False,
                target_scope='unknown_pending_frozen_body_review', readiness=False)


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    paths = ['data/manifests/fed_statement_url_inventory_2016_2019_v54.json',
             'data/manifests/fed_statement_url_inventory_2020_2024_v54.json']
    parents = [json.loads((ROOT/p).read_text(encoding='utf-8')) for p in paths]
    rows = []
    checked_captures = 0
    for path, parent in zip(paths, parents):
        for capture in parent['captures']:
            filename = capture.get('path', capture.get('file'))
            expected = capture.get('wrapper_sha256', capture.get('wrapper_file_sha256'))
            assert filename and expected and digest(filename) == expected
            wrapper = json.loads((ROOT/filename).read_bytes())
            string_hash = capture.get('tool_string_sha256', capture.get('decoded_tool_string_sha256'))
            if string_hash is not None:
                result = wrapper['result']
                assert isinstance(result, str)
                assert hashlib.sha256(result.encode('utf-8')).hexdigest() == string_hash
            checked_captures += 1
        for index, row in enumerate(parent['rows']):
            if 'announcement_date' in row:
                normalized = primary_metadata(row['url'], row['announcement_date'], row['url'])
            else:
                normalized = primary_metadata(row['statement_url'], row['actual_release_date_metadata'],
                                              row['observed_statement_url'])
            rows.append({**normalized, 'source_inventory': path, 'source_record_index': index})
    rows.sort(key=lambda r:r['announcement_date'])
    assert len(rows) == sum(len(p['rows']) for p in parents)
    assert len({r['announcement_date'] for r in rows}) == len(rows)
    assert len({r['primary_candidate_url'] for r in rows}) == len(rows)
    contract = 'docs/FED_POLICY_PIT_SOURCE_CONTRACT_V54.md'
    result = dict(schema='FED_STATEMENT_METADATA_COMBINED_V54',
        source_contract=contract, source_contract_sha256=digest(contract),
        source_inventories=[dict(path=p, sha256=digest(p)) for p in paths],
        metadata_count_observed=len(rows), observed_by_year=dict(Counter(r['announcement_date'][:4] for r in rows)),
        rows=rows, capture_wrappers_checked=checked_captures,
        announcement_bodies_fetched=0, numerical_rates_extracted=0,
        readiness=False, global_audit_passed=False,
        limitations=['Observed metadata and source-family paths do not certify actual target scope or printed body dates.',
                    'Query-free identity derives only from an observed official path; query-bearing observations are retained.',
                    'Implementation a1 resources are companions, never fallback primary statements.',
                    'All ancillary statement scope and applicable correction evidence remain pending in the parent inventories.',
                    'Complete rendered index coverage is not a historical-byte or original-receipt certificate.'])
    output = ROOT/'data/manifests/fed_statement_url_inventory_2016_2024_v54.json'
    assert not output.exists(), 'Preserve earlier inventories rather than overwrite'
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'observed_primary_candidates':len(rows),'captures_checked':checked_captures,
                      'ready':False,'numerical_rates_extracted':0}))


if __name__ == '__main__':
    main()
