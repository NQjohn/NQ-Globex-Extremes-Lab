"""Synthetic layout fixtures only; no capture or real macro candidate is opened."""
from decimal import Decimal
import hashlib
import re
import pytest
from src.data import cpi_headline_v51 as old
from src.data import cpi_headline_v51r1 as new

URL = "https://www.bls.gov/news.release/archives/cpi_02132024.htm"


def snapshot(separator="-", note_before="", note_after="", between="", annual="increased 2.7"):
    rows = [
        note_before,
        "Transmission of material in this release is embargoed until",
        "8:30 a.m. (ET) Tuesday, February 13, 2024 USDL-24-9999",
        "",
        between,
        "Technical information: synthetic@example.test",
        "",
        f"CONSUMER PRICE INDEX {separator} JANUARY 2024",
        note_after,
        "",
        "The Consumer Price Index for All Urban Consumers (CPI-U) increased 9.9 percent "
        "in January on a seasonally adjusted basis. Over the last 12 months, "
        f"the all items index {annual} percent before seasonal adjustment.",
        "",
        "All items less food and energy increased 8.8 percent.",
    ]
    return f"Synthetic ({URL})\n" + "\n".join(f"L{i}: {line}" for i, line in enumerate(rows))


def test_clean_semantic_fields_identical_to_frozen_parser():
    fixture = snapshot()
    before, after = old.parse_snapshot(fixture, URL), new.parse_snapshot(fixture, URL)
    assert {key: after[key] for key in before} == before
    assert after["layout_warning"] is None


@pytest.mark.parametrize("separator", ["-", "\u2013", "\u2014", "\u2212", "\ufffd"])
def test_title_separator_preserved_without_repair(separator):
    fixture = snapshot(separator)
    result = new.parse_snapshot(fixture, URL)
    assert result["headline_yoy_pct"] == Decimal("2.7")
    assert result["title_separator"] == separator
    assert result["title_separator_codepoints"] == [f"U+{ord(separator):04X}"]
    assert bool(result["layout_warning"]) == (separator == "\ufffd")
    assert result["snapshot_string_sha256"] == hashlib.sha256(fixture.encode()).hexdigest()
    assert result["readiness"] is False


def test_old_rejection_retained_as_expected_layout_evidence():
    with pytest.raises(ValueError):
        old.parse_snapshot(snapshot("\ufffd"), URL)
    assert new.parse_snapshot(snapshot("\ufffd"), URL)["readiness"] is False


@pytest.mark.parametrize("placement", ["note_before", "note_after", "between"])
def test_correction_dates_outside_embargo_block_do_not_become_header_dates(placement):
    note = "(NOTE: Reissued February 14, 2024; corrected again February 15, 2024.)"
    result = new.parse_snapshot(snapshot("\ufffd", **{placement: note}), URL)
    assert result["printed_release_date"].isoformat() == "2024-02-13"
    assert note in result["header_and_notice_preamble"]
    assert result["correction_literal_present"] is True
    assert result["readiness"] is False


@pytest.mark.parametrize("old_text,new_text", [
    ("2.7 percent before", "2.\ufffd percent before"),
    ("increased 2.7 percent before", "increa\ufffdsed 2.7 percent before"),
    ("JANUARY 2024", "JANU\ufffdARY 2024"),
    ("JANUARY 2024", "JANUARY 202\ufffd"),
    ("February 13, 2024", "February 1\ufffd, 2024"),
    ("8:30 a.m.", "8:\ufffd0 a.m."),
    ("USDL-24-9999", "USDL-24-999\ufffd"),
    ("All Urban Consumers (CPI-U)", "All Urban Consu\ufffdmers (CPI-U)"),
    ("CONSUMER PRICE INDEX", "CONSUMER PR\ufffdCE INDEX"),
    ("the all items index increased 2.7", "the all items less food and energy index increased 2.7"),
    ("before seasonal adjustment", "after seasonal adjustment"),
])
def test_semantic_field_corruption_is_not_repaired(old_text, new_text):
    with pytest.raises(ValueError):
        new.parse_snapshot(snapshot("\ufffd").replace(old_text, new_text), URL)


@pytest.mark.parametrize("separator", ["\ufffd\ufffd", "?", "\ufffdx", ""])
def test_only_one_allowed_nonsemantic_separator_token(separator):
    with pytest.raises(ValueError):
        new.parse_snapshot(snapshot(separator), URL)


def test_missing_embargo_block_boundary_rejected():
    fixture = re.sub(r"^(L\d+:)\s*$", r"\1 no blank", snapshot(), flags=re.MULTILINE)
    with pytest.raises(ValueError):
        new.parse_snapshot(fixture, URL)


def test_multiple_dates_inside_embargo_block_rejected():
    fixture = snapshot().replace("USDL-24-9999", "USDL-24-9999 February 14, 2024")
    with pytest.raises(ValueError, match="header"):
        new.parse_snapshot(fixture, URL)


def test_causal_mechanics_imported_by_identity():
    assert new.ReleaseEvent is old.ReleaseEvent
    assert new.admissible_at is old.admissible_at
    assert new.resolve_headline is old.resolve_headline


def test_budget_guard_precedes_payload():
    with pytest.raises(ValueError, match="budget"):
        new.parse_snapshot(object(), "https://www.bls.gov/news.release/archives/cpi_01152025.htm")

