"""Invented source documents only; no real CPI source/value payload is opened."""
from copy import deepcopy
from datetime import date
from decimal import Decimal
import hashlib
import json

import pytest

from scripts.build_cpi_version_ledger_v51 import verify_preflight, build_proofs, REQUIRED_CODE, ROLES
from src.data.cpi_version_ledger_v51 import (
    build_ledger, card_rate, document_from_result, independent_nsa, jec_rate,
    prove_exception, sha,
)


def snapshot(url, value='7.6', correction='January 19, 2021'):
    v = Decimal(value)
    direction = 'decreased' if v.is_signed() else 'increased'
    lines = ['Synthetic dated source', f'(NOTE: This news release was reissued {correction}, correcting tables.)',
             'Table A. Percent changes in CPI for All Urban Consumers (CPI-U): U.S. city average',
             'Not seasonally adjusted CPI measures',
             f'The Consumer Price Index for All Urban Consumers (CPI-U) {direction} {abs(v)} percent',
             'over the last 12 months to an index level of 999.999 (1982-84=100).',
             'The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W) increased 9.9 percent.']
    return f'Synthetic source ({url})\n'+'\n'.join(f'L{i}: {x}' for i, x in enumerate(lines))


def card(day='2021-01-13', month='2020-12', rate='7.5'):
    dt = date.fromisoformat(day); m = date.fromisoformat(month+'-01')
    lines = {0: 'CONSUMER PRICE INDEX', 1: m.strftime('%B %Y'),
             3: f'For release: {dt.strftime("%A, %B")} {dt.day}, {dt.year}',
             5: 'All urban consumers Wage earners & clerical workers',
             10: f'{m.strftime("%b")} {str(m.year-1)[2:]} to',
             11: f'{m.strftime("%b")} {str(m.year)[2:]}', 18: 'U.S. City Average1',
             19: f'All items (1982-84=100) 999.999 {rate} 8.8 888.888 6.6 5.5'}
    return 'Synthetic card (https://www.bls.gov/synthetic.pdf)\n'+'\n'.join(
        f'L{i}@P0: {lines.get(i, "")}' for i in range(20))


def fixture():
    candidates = []; snapshots = {}; classes = {}; proofs = {}
    for filename, day, month, later, value, original in [
        ('01132021', '2021-01-13', '2020-12', '2021-01-19', '7.6', '7.5'),
        ('02102021', '2021-02-10', '2021-01', '2021-02-11', '-2.3', '-2.4'),
    ]:
        url = f'https://www.bls.gov/news.release/archives/cpi_{filename}.htm'
        dd = date.fromisoformat(later)
        raw = snapshot(url, value, dd.strftime('%B')+f' {dd.day}, {dd.year}')
        snapshots[url] = raw
        candidates.append({'url': url, 'status': 'parsed_pending_global_audit', 'parsed': {
            'initial_release_date': day, 'reference_month': month, 'headline_yoy_pct': value,
            'snapshot_string_sha256': sha(raw), 'correction_literal_present': True}})
        classes[url] = {'required': True, 'route': 'card_later_reissue', 'correction_day': later}
        proofs[day] = {'source': 'https://www.bls.gov/synthetic.pdf',
                       'snapshot': card(day, month, original)}
    url = 'https://www.bls.gov/news.release/archives/cpi_01202016.htm'
    raw = snapshot(url); snapshots[url] = raw
    candidates.append({'url': url, 'status': 'parsed_pending_global_audit', 'parsed': {
        'initial_release_date': '2016-01-20', 'reference_month': '2015-12', 'headline_yoy_pct': '1.1',
        'snapshot_string_sha256': sha(raw), 'correction_literal_present': False}})
    classes[url] = {'required': False, 'route': 'outside_required'}
    catalogue = [{'locator': str(i), 'classification': 'required_national_release_exception',
                  'official_scope_text_numeric_rates_redacted': 'Synthetic correction note'} for i in range(2)]
    cutoffs = [{'session': day, 'cutoff': day+'T00:00:00-05:00', 'initial_release_date': release}
               for day, release in [('2021-01-14','2021-01-13'), ('2021-01-20','2021-01-13'),
                                    ('2021-02-11','2021-02-10'), ('2021-02-12','2021-02-10')]]
    return [candidates, snapshots, classes, catalogue, cutoffs, proofs]


def build(args):
    return build_ledger(*args, expected_counts=(3, 2, 2, 4))


def test_all_midnight_join_preserves_intermediate_versions_and_age():
    args = fixture(); before = deepcopy(args)
    private, public = build(args)
    assert args == before
    assert public['counts']['events'] == 4
    assert public['readiness'] is False and public['global_audit_passed'] is False
    assert public['independent_qa_required'] is True
    assert [x['event_id'] for x in private['midnight_joins']] == [
        '2020-12@2021-01-13', '2020-12@2021-01-19', '2021-01@2021-02-10', '2021-01@2021-02-11']
    assert [x['source_age_days'] for x in private['midnight_joins']] == [1, 7, 1, 2]
    assert [e['headline_yoy_pct'] for e in private['events']] == ['7.5', '7.6', '-2.4', '-2.3']
    assert 'headline_yoy_pct' not in json.dumps(public)
    assert all('headline_yoy_pct' not in j for j in private['midnight_joins'])


def test_wrapped_later_reissue_date_uses_content_not_rendered_line_prefixes():
    args = fixture(); url = args[0][0]['url']
    raw = args[1][url].replace('January 19, 2021, correcting tables.)',
                               'January\nL99: 19, 2021, correcting tables.)')
    args[1][url] = raw
    args[0][0]['parsed']['snapshot_string_sha256'] = sha(raw)
    private, _ = build(args)
    assert private['events'][1]['event_date'] == '2021-01-19'


@pytest.mark.parametrize('mutation,match', [
    (lambda a: a[0].pop(), 'ALL initial'),
    (lambda a: a[2].pop(next(iter(a[2]))), 'ALL initial'),
    (lambda a: a[3][0].update(classification='unknown'), 'Unknown catalogue'),
    (lambda a: a[4].pop(), 'ALL unique'),
    (lambda a: a[5].pop('2021-01-13'), 'Positive exceptional'),
    (lambda a: a[0][1]['parsed'].update(reference_month='2020-12'), 'unique chronological'),
    (lambda a: a[2][next(iter(a[2]))].update(correction_day='2021-01-18'), 'Unexpected later'),
    (lambda a: a[4][1].update(initial_release_date='2021-02-10'), 'fixed initial'),
])
def test_unknown_or_missing_required_evidence_blocks_whole_build(mutation, match):
    args = fixture(); mutation(args)
    with pytest.raises(ValueError, match=match):
        build(args)


def test_independent_nsa_crosscheck_rejects_wrong_population_value_and_missing_header():
    raw = snapshot('https://www.bls.gov/synthetic.htm')
    independent_nsa(raw, Decimal('7.6'), '2020-12')
    for changed in [raw.replace('(CPI-U) increased', '(CPI-W) increased'),
                    raw.replace('7.6 percent', '7.7 percent'),
                    raw.replace('U.S. city average', 'South Region'),
                    raw.replace('over the last 12 months', 'over the last month')]:
        with pytest.raises(ValueError):
            independent_nsa(changed, Decimal('7.6'), '2020-12')


def test_card_columns_date_and_interval_are_not_interchangeable():
    raw = card()
    assert card_rate(raw, '2021-01-13', '2020-12') == Decimal('7.5')
    for changed in [raw.replace('U.S. City Average1', 'South1'),
                    raw.replace('Dec 19 to', 'Nov 19 to'), raw.replace('January 13', 'January 14'),
                    raw.replace('999.999 7.5 8.8', '999.999 7.5')]:
        with pytest.raises(ValueError):
            card_rate(changed, '2021-01-13', '2020-12')


def test_jec_original_text_and_corrected_quote_proofs():
    jec = 'Synthetic (https://www.jec.senate.gov/synthetic)\nL0: June 12, 2024\nL1: * Headline\u00a0CPI-U inflation decreased 0.8% m/m and increased 8.7% y/y.'
    assert jec_rate(jec, '2024-06-12') == Decimal('8.7')
    with pytest.raises(ValueError):
        jec_rate(jec.replace('CPI-U', 'CPI-W'), '2024-06-12')
    note = 'L0@P0: February 10, 2022\nL1@P0: Data found elsewhere including the\nL2@P0: text version of the news release are correct as originally published.'
    assert prove_exception('original_text', note, '2022-02-10', '2022-01', Decimal('8.8'), '') == Decimal('8.8')
    with pytest.raises(ValueError):
        prove_exception('original_text', note.replace('correct as originally published', 'corrected'), '2022-02-10', '2022-01', Decimal('8.8'), '')
    quote = 'L0: (NOTE: This news release was reissued on December 10, 2021 correcting the following sentence: "The all items index rose 8.6 percent for the 12 months ending November, the largest increase." The original sentence referenced October.)'
    assert prove_exception('corrected_quote', '', '2021-12-10', '2021-11', Decimal('8.6'), quote) == Decimal('8.6')


def test_combined_envelope_split_and_preflight_poison(tmp_path):
    result = 'One (https://www.bls.gov/one.pdf)\nL0@P0: invented\nTwo (https://www.bls.gov/two.pdf)\nL0@P0: another'
    first = document_from_result(result, 'https://www.bls.gov/one.pdf')
    assert 'another' not in first and 'invented' in first
    with pytest.raises(ValueError):
        document_from_result(result+result, 'https://www.bls.gov/one.pdf')
    # A pending/mismatched freeze fails before a path to a numeric payload can be read.
    path = tmp_path/'preflight.json'
    raw = json.dumps({'schema': 'CPI_LEDGER_FROZEN_PREFLIGHT_V51',
                      'inputs': {'candidates': {'path': 'POISON_MUST_NOT_OPEN'}}}).encode()
    path.write_bytes(raw)
    with pytest.raises(ValueError, match='preflight hash'):
        verify_preflight(tmp_path, 'preflight.json', '0'*64)
    with pytest.raises(ValueError, match='schema/commit'):
        verify_preflight(tmp_path, 'preflight.json', hashlib.sha256(raw).hexdigest())


def test_cli_national_corrected_quote_source_is_bound_and_other_routes_rejected():
    url = 'https://www.bls.gov/news.release/archives/cpi_12102021.htm'
    source = snapshot(url)
    classification = {'proof_sources': {'2021-12-10': {'url': url}},
                      'releases': {url: {'route': 'corrected_quote', 'required': True}}}
    transport = [{'url': url, 'wrapper_sha256': 'a'*64, 'decoded_string_sha256': sha(source)}]
    proofs = build_proofs(classification, {'documents': []}, [], {url: source}, transport)
    assert proofs['2021-12-10']['snapshot'] == source
    assert proofs['2021-12-10']['transport'] == transport[0]
    classification['releases'][url]['route'] = 'ordinary'
    with pytest.raises(ValueError, match='only for its corrected-quote'):
        build_proofs(classification, {'documents': []}, [], {url: source}, transport)


def test_cli_requires_r3_code_and_protocol_freeze_before_input_access(tmp_path):
    assert 'src/data/cpi_headline_v51r3.py' in REQUIRED_CODE
    assert 'docs/CPI_HEADLINE_EXTRACTION_V51R3_PROTOCOL.md' in REQUIRED_CODE
    assert 'src/data/cpi_headline_v51r2.py' not in REQUIRED_CODE
    payload = {'schema': 'CPI_LEDGER_FROZEN_PREFLIGHT_V51', 'freeze_commit': 'synthetic',
               'inputs': {role: {'path': 'POISON_DO_NOT_READ', 'sha256': '0'*64} for role in ROLES},
               'frozen_code_hashes': {name: '0'*64 for name in REQUIRED_CODE
                                      if name != 'src/data/cpi_headline_v51r3.py'}}
    raw = json.dumps(payload).encode(); (tmp_path/'preflight.json').write_bytes(raw)
    with pytest.raises(ValueError, match='code freeze incomplete'):
        verify_preflight(tmp_path, 'preflight.json', hashlib.sha256(raw).hexdigest())
