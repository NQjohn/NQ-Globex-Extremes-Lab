"""Synthetic-only population-boundary fixtures; no real snapshot is loaded."""
from decimal import Decimal
import hashlib
import pytest
from src.data import cpi_headline_v51r2 as old
from src.data import cpi_headline_v51r3 as new
from test_cpi_headline_v51r2 import URL, OPEN, fixture, nsa

CPIW = "The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W)"
CHAINED = "The Chained Consumer Price Index for All Urban Consumers (C-CPI-U)"


def shared(population=CPIW, later_rate="9.9"):
    # Deliberately no blank between CPI-U and the other population.
    return fixture(short=True, corroboration=nsa() + "\n" + population +
                   f" increased {later_rate} percent over the last 12 months to an index level of 456.7.")


@pytest.mark.parametrize("population", [CPIW, CHAINED])
@pytest.mark.parametrize("other_rate", ["9.9", "1.1", "not-a-number"])
def test_shared_blank_uses_only_explicit_CPIU_token(population, other_rate):
    raw = shared(population, other_rate)
    result = new.parse_snapshot(raw, URL)
    assert result["headline_yoy_pct"] == Decimal("2.7")
    assert result["identity_route"] == "short_opening_same_capture_NSA_corroborated"
    assert result["corroboration_line_locators"]
    assert result["snapshot_string_sha256"] == hashlib.sha256(raw.encode()).hexdigest()
    assert result["readiness"] is False
    assert result["version_event_date"] is None


def test_old_shared_blank_rejection_preserved_as_expected_evidence():
    with pytest.raises(ValueError, match="Ambiguous"):
        old.parse_snapshot(shared(), URL)
    assert new.parse_snapshot(shared(), URL)["readiness"] is False


@pytest.mark.parametrize("i", range(98))
def test_invented_clean_semantic_parity(i):
    raw = fixture(rate=f"{Decimal(i)/10:.1f}")
    before, after = old.parse_snapshot(raw, URL), new.parse_snapshot(raw, URL)
    assert {k:after[k] for k in before if k != "parser_revision"} == {k:v for k,v in before.items() if k != "parser_revision"}


@pytest.mark.parametrize("options", [
    {"short":True,"corroboration":nsa()},
    {"semicolon":True},
    {"contact_id":True},
    {"short":True,"rate":"0.0","action":"decreased","corroboration":nsa("0.0","decreased")},
    {"before":"(NOTE: Reissued February 14, 2024.)","after":"(NOTE: corrected February 15, 2024.)"},
])
def test_existing_positive_layout_routes_identical_except_revision(options):
    raw = fixture(**options)
    before, after = old.parse_snapshot(raw, URL), new.parse_snapshot(raw, URL)
    assert {k:after[k] for k in before if k != "parser_revision"} == {k:v for k,v in before.items() if k != "parser_revision"}


@pytest.mark.parametrize("separator", ["-", "\u2013", "\u2014", "\u2212", "\ufffd"])
def test_existing_title_glyph_semantics_unchanged(separator):
    raw = fixture().replace("INDEX -", "INDEX " + separator)
    before, after = old.parse_snapshot(raw, URL), new.parse_snapshot(raw, URL)
    assert {k:after[k] for k in before if k != "parser_revision"} == {k:v for k,v in before.items() if k != "parser_revision"}


def test_explicit_population_boundary_can_wrap_between_words():
    raw = shared("\n".join(CPIW.split()))
    assert new.parse_snapshot(raw, URL)["headline_yoy_pct"] == Decimal("2.7")


@pytest.mark.parametrize("middle", [
    nsa("3.1"), "\n" + nsa("3.1"),  # Same paragraph and separate duplicate CPI-U.
    "Another index rose 3.1 percent over the last 12 months.",
])
def test_real_ambiguous_CPIU_or_annual_clause_remains_rejected(middle):
    raw = fixture(short=True, corroboration=nsa() + "\n" + middle + "\n" + CPIW +
                  " increased 9.9 percent over the last 12 months to an index level of 456.7.")
    with pytest.raises(ValueError, match="Ambiguous"):
        new.parse_snapshot(raw, URL)


@pytest.mark.parametrize("identity", [
    CPIW.replace("(CPI-W)", "(CPI-\ufffd)"),
    CPIW.replace("Wage", "Wa\ufffdge"),
    CPIW.replace("Clerical Workers", "Clerical Worke rs"),
    CHAINED.replace("(C-CPI-U)", "(C-CPI-\ufffd)"),
    "The Consumer Price Index for All Urban Consumers (CPI-U) core",
])
def test_corrupted_or_wrong_population_boundary_does_not_trim_ambiguity(identity):
    with pytest.raises(ValueError):
        new.parse_snapshot(shared(identity), URL)


@pytest.mark.parametrize("replace_before,replace_after", [
    ("increased 2.7 percent over", "all items less food and energy increased 2.7 percent over"),
    ("percent over the last 12 months", "percent on a seasonally adjusted basis over the last 12 months"),
    ("2.7 percent over", "3.1 percent over"),
    ("2.7 percent over", "2.\ufffd percent over"),
])
def test_core_SA_mismatch_and_corruption_not_rescued_by_population_boundary(replace_before,replace_after):
    raw = shared().replace(replace_before, replace_after, 1)
    with pytest.raises(ValueError):
        new.parse_snapshot(raw, URL)


def test_existing_blank_still_ends_CPIU_region_first():
    raw = fixture(short=True, corroboration=nsa() + "\n\nAnother unrelated statistic is 8.8 percent.")
    assert new.parse_snapshot(raw, URL)["headline_yoy_pct"] == Decimal("2.7")


def test_frozen_causal_mechanics_imported_by_identity():
    assert new.ReleaseEvent is old.ReleaseEvent
    assert new.admissible_at is old.admissible_at
    assert new.resolve_headline is old.resolve_headline

