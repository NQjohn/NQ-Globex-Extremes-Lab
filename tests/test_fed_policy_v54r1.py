"""Invented statements only; no real captures or numerical rates read."""
import importlib.util
from pathlib import Path

import pytest

from src.data import fed_policy_v54 as original
from src.data import fed_policy_v54r1 as revised

spec = importlib.util.spec_from_file_location('synthetic_v54', Path(__file__).with_name('test_fed_policy_v54.py'))
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)


def parse(body):
    return revised.parse_snapshot(fixtures.fixture(body), fixtures.URL, observed_urls={fixtures.URL})


def test_only_grammar_changes_and_shared_causal_helpers_are_identical():
    source = Path('src/data/fed_policy_v54.py').read_text(encoding='utf-8')
    expected = source[source.index('def parse_snapshot('):source.index('@dataclass')].strip()
    expected = expected.replace('(raise|lower|maintain)', '(raise|lower|maintain|keep)')
    actual = Path('src/data/fed_policy_v54r1.py').read_text(encoding='utf-8')
    assert actual[actual.index('def parse_snapshot('):].strip() == expected
    for name in ('PolicyEvent', 'resolve_policy', 'admissible_at', 'statement_date', 'rate_fraction', 'pair'):
        assert getattr(revised, name) is getattr(original, name)


@pytest.mark.parametrize('actor', ['the Committee', 'the Federal Open Market Committee'])
@pytest.mark.parametrize('today', ['', ' today'])
def test_keep_operative_clause(actor, today):
    clause = f'{actor} decided{today} to keep the target range for the federal funds rate at 7-1/3 to 8 percent.'
    result = parse([clause])
    assert result['target_upper_pct'] == 8
    assert result['readiness'] is False
    with pytest.raises(ValueError):
        original.parse_snapshot(fixtures.fixture([clause]), fixtures.URL, observed_urls={fixtures.URL})


@pytest.mark.parametrize('body', [
    ['Voting against the action were Members. The Committee decided to keep the target range for the federal funds rate at 7 to 8 percent.'],
    ['> "The Committee decided to keep the target range for the federal funds rate at 7 to 8 percent."'],
    ['The Committee expects to keep the target range for the federal funds rate at 7 to 8 percent.'],
    ['The Committee decided to keep the target range for the discount rate at 7 to 8 percent.'],
])
def test_keep_does_not_relax_target_or_operative_identity(body):
    with pytest.raises(ValueError):
        parse(body)


def test_old_supported_output_is_exactly_unchanged():
    text = fixtures.fixture()
    assert revised.parse_snapshot(text, fixtures.URL, observed_urls={fixtures.URL}) == original.parse_snapshot(text, fixtures.URL, observed_urls={fixtures.URL})
