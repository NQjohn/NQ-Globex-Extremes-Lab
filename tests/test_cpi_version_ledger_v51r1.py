"""Synthetic-only repair tests; frozen original ledger remains unchanged."""
import ast
import json
from decimal import Decimal
from pathlib import Path

import pytest

from src.data.cpi_version_ledger_v51r1 import build_ledger, jec_rate
from scripts.build_cpi_version_ledger_v51r1 import REQUIRED_CODE, ORIGINAL_PREFLIGHT_SHA256, verify_preflight, ROLES
from tests.test_cpi_version_ledger_v51 import fixture


def jec(*bullets):
    return ('Synthetic government statement (https://www.jec.senate.gov/synthetic)\n'
            'L0: #### June 12, 2024\n' + '\n'.join(f'L{i}: {s}' for i, s in enumerate(bullets, 1)))


HEADLINE = '* Headline\u00a0CPI-U inflation increased 0.8% m/m and 8.7% y/y.'


def test_cumulative_headline_does_not_duplicate_monthly_annual_target():
    cumulative = '* Headline CPI-U inflation has increased 88.8%.'
    assert jec_rate(jec(HEADLINE, cumulative), '2024-06-12') == Decimal('8.7')
    assert jec_rate(jec(cumulative, HEADLINE), '2024-06-12') == Decimal('8.7')


@pytest.mark.parametrize('bullets', [
    [HEADLINE, HEADLINE],
    [HEADLINE, HEADLINE.replace('8.7% y/y', '8.6% y/y')],
    [HEADLINE.replace('CPI-U', 'CPI-W')],
    [HEADLINE.replace('Headline', 'Core')],
    [HEADLINE.replace('Headline', 'Headline core')],
    [HEADLINE.replace('0.8% m/m and ', '')],
    ['* Headline CPI-U inflation has increased 88.8% cumulatively.'],
])
def test_ambiguous_or_wrong_target_bullets_fail_closed(bullets):
    with pytest.raises(ValueError, match='headline CPI-U identity'):
        jec_rate(jec(*bullets), '2024-06-12')


def test_wrong_publication_day_fails_and_valid_decrease_preserves_sign():
    with pytest.raises(ValueError, match='printed day'):
        jec_rate(jec(HEADLINE), '2024-07-11')
    line = '* Headline CPI-U inflation decreased 0.8% m/m and decreased 8.7% y/y.'
    assert jec_rate(jec(line), '2024-06-12') == Decimal('-8.7')


def test_original_causal_ledger_synthetic_fixture_still_passes():
    private, public = build_ledger(*fixture(), expected_counts=(3, 2, 2, 4))
    assert len(private['events']) == 4
    assert [x['source_age_days'] for x in private['midnight_joins']] == [1, 7, 1, 2]
    assert public['readiness'] is False and public['global_audit_passed'] is False


def test_revision_changes_only_jec_function_and_cli_preserves_original_provenance():
    root = Path(__file__).resolve().parents[1]
    old = ast.parse((root/'src/data/cpi_version_ledger_v51.py').read_text(encoding='utf-8'))
    new = ast.parse((root/'src/data/cpi_version_ledger_v51r1.py').read_text(encoding='utf-8'))
    assert len(old.body) == len(new.body)
    for a, b in zip(old.body, new.body):
        if isinstance(a, ast.FunctionDef) and a.name == 'jec_rate':
            assert ast.dump(a) != ast.dump(b)
        else:
            assert ast.dump(a) == ast.dump(b)
    assert 'src/data/cpi_version_ledger_v51.py' in REQUIRED_CODE
    assert 'src/data/cpi_version_ledger_v51r1.py' in REQUIRED_CODE
    assert 'results/CPI_LEDGER_FROZEN_PREFLIGHT_V51.json' in REQUIRED_CODE
    assert 'docs/CPI_GLOBAL_VERSION_LEDGER_V51R1_PROTOCOL.md' in REQUIRED_CODE
    assert ORIGINAL_PREFLIGHT_SHA256 == 'a649e99aab1fd55079beaaca7ffe6d94d1d42acb8067fc212f60724eb1631488'


def test_revision_preflight_rejects_original_output_names_before_source_io(tmp_path):
    import hashlib
    payload = {'schema': 'CPI_LEDGER_FROZEN_PREFLIGHT_V51R1', 'freeze_commit': 'synthetic',
               'inputs': {role: {'path': 'POISON_DO_NOT_READ', 'sha256': '0'*64} for role in ROLES},
               'frozen_code_hashes': {name: '0'*64 for name in REQUIRED_CODE},
               'outputs': {'private_ledger': 'data/processed/cpi_version_ledger_v51.json',
                           'public_manifest': 'data/manifests/cpi_version_ledger_v51.json'}}
    raw = json.dumps(payload).encode(); (tmp_path/'preflight.json').write_bytes(raw)
    with pytest.raises(ValueError, match='Separately named'):
        verify_preflight(tmp_path, 'preflight.json', hashlib.sha256(raw).hexdigest())
