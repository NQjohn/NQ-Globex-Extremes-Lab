"""Synthetic-only fixtures: never load public captures or macro observations."""
from datetime import date, datetime
from decimal import Decimal
import re
import pytest

from src.data.cpi_headline_v51 import NY, ReleaseEvent, admissible_at, parse_snapshot, resolve_headline

URL = "https://www.bls.gov/news.release/archives/cpi_02132024.htm"


def fixture(target="increased 2.7", extra="", notice=""):
    prose = ("The Consumer Price Index for All Urban Consumers (CPI-U) increased 9.9 percent "
             "in January on a seasonally adjusted basis. Over the last 12 months, "
             f"the all items index {target} percent before seasonal adjustment." + extra)
    rows = [
        "Transmission of material in this release is embargoed until",
        "8:30 a.m. (ET) Tuesday, February 13, 2024 USDL-24-9999",
        "CONSUMER PRICE INDEX - JANUARY 2024", notice, prose, "",
        "All items less food and energy increased 8.8 percent.",
        "The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W) rose 7.7 percent.",
        "The Chained Consumer Price Index (C-CPI-U) rose 6.6 percent.",
    ]
    return f"Synthetic ({URL})\n" + "\n".join(f"L{i}: {s}" for i, s in enumerate(rows))


def event(month, initial, day=None, value="2.7", order=None, proven=True, payload=None):
    initial = date.fromisoformat(initial)
    return ReleaseEvent(month, initial, date.fromisoformat(day) if day else initial,
                        payload or (lambda: Decimal(value)), order, proven)


def cut(day):
    return datetime.combine(date.fromisoformat(day), datetime.min.time(), NY)


def test_national_opening_only_and_provenance():
    result = parse_snapshot(fixture(), URL)
    assert result["headline_yoy_pct"] == Decimal("2.7")
    assert result["reference_month"] == "2024-01"
    assert result["readiness"] is False
    assert result["version_admissible_at"] is None
    assert len(result["snapshot_string_sha256"]) == 64
    assert result["line_locators"]["target"] == [4]


@pytest.mark.parametrize("literal,want", [("declined 0.4", "-0.4"), ("decreased 0.0", "-0.0"), ("rose 0.0", "0.0")])
def test_signed_raw_percentage(literal, want):
    result = parse_snapshot(fixture(literal), URL)["headline_yoy_pct"]
    assert str(result) == want


def test_correction_note_not_a_positive_audit():
    result = parse_snapshot(fixture(notice="(NOTE: Reissued February 14, 2024, correcting tables.)"), URL)
    assert result["correction_literal_present"]
    assert result["readiness"] is False
    assert result["version_event_date"] is None


@pytest.mark.parametrize("change", [
    lambda s: s.replace("February 13, 2024", "February 12, 2024"),
    lambda s: s.replace("USDL-24-9999", ""),
    lambda s: s.replace("8:30 a.m.", "9:30 a.m."),
    lambda s: s.replace("before seasonal adjustment", "after seasonal adjustment"),
    lambda s: s.replace("all items index", "all items less food and energy index"),
    lambda s: s.replace("All Urban Consumers (CPI-U)", "Urban Wage Earners (CPI-W)"),
    lambda s: s.replace("L4:", "L8:"),
])
def test_strict_rejections(change):
    with pytest.raises(ValueError):
        parse_snapshot(change(fixture()), URL)


def test_ambiguous_annual_target_aborts():
    extra = " Over the last 12 months, the all items index rose 1.1 percent before seasonal adjustment."
    with pytest.raises(ValueError):
        parse_snapshot(fixture(extra=extra), URL)


def test_january_2025_url_rejected_before_snapshot_access():
    class Poison:
        def splitlines(self):
            raise AssertionError("future body accessed")
    with pytest.raises(ValueError, match="budget"):
        parse_snapshot(Poison(), "https://www.bls.gov/news.release/archives/cpi_01152025.htm")


@pytest.mark.parametrize("day,expected,hours", [
    ("2024-03-10", "2024-03-11T00:00:00-04:00", 23),
    ("2024-11-03", "2024-11-04T00:00:00-05:00", 25),
])
def test_civil_midnight_dst(day, expected, hours):
    result = admissible_at(date.fromisoformat(day))
    assert result.isoformat() == expected
    start = cut(day)
    assert (result.timestamp() - start.timestamp()) / 3600 == hours


def test_global_pending_prevents_any_payload_read():
    def poison():
        raise AssertionError("payload read")
    with pytest.raises(ValueError, match="Global"):
        resolve_headline([event("2024-01", "2024-02-13", payload=poison)], cut("2024-02-14"))


def test_future_payload_poison_filtered_before_read():
    def poison():
        raise AssertionError("future payload read")
    events = [event("2024-01", "2024-02-13"),
              event("2024-02", "2024-03-12", payload=poison)]
    result = resolve_headline(events, cut("2024-03-12"), global_audit_passed=True)
    assert result["reference_month"] == "2024-01"


def test_late_older_month_correction_never_displaces_newer_month():
    events = [event("2024-01", "2024-02-13"),
              event("2024-02", "2024-03-12", value="3.2"),
              event("2024-01", "2024-02-13", "2024-03-14", value="9.9")]
    result = resolve_headline(events, cut("2024-03-15"), global_audit_passed=True)
    assert result["headline_yoy_pct"] == Decimal("3.2")
    assert result["source_age_days"] == 3


def test_reissue_preserves_initial_age():
    events = [event("2024-01", "2024-02-13"),
              event("2024-01", "2024-02-13", "2024-02-20", value="2.8")]
    result = resolve_headline(events, cut("2024-02-21"), global_audit_passed=True)
    assert result["source_age_days"] == 8


def test_same_day_order_and_terminal_proof_required():
    initial = event("2024-01", "2024-02-13", order=0)
    correction = event("2024-01", "2024-02-13", value="2.8")
    with pytest.raises(ValueError, match="order"):
        resolve_headline([initial, correction], cut("2024-02-14"), global_audit_passed=True)
    correction = event("2024-01", "2024-02-13", value="2.8", order=1)
    assert resolve_headline([initial, correction], cut("2024-02-14"), global_audit_passed=True)["headline_yoy_pct"] == Decimal("2.8")
    with pytest.raises(ValueError, match="Terminal"):
        resolve_headline([event("2024-01", "2024-02-13", proven=False)], cut("2024-02-14"), global_audit_passed=True)


def reline(snapshot, *, every_word=False, prepend=None, first=0):
    rows = [m.group(1) for m in re.finditer(r"^L\d+: ?(.*)$", snapshot, re.MULTILINE)]
    if prepend is not None:
        rows.insert(0, prepend)
    if every_word:
        rows = [word for row in rows for word in (row.split() if row else [""])]
    return snapshot.splitlines()[0] + "\n" + "\n".join(f"L{i}: {s}" for i, s in enumerate(rows, first))


def test_every_word_linewrap_preserves_semantics_and_raw_locators():
    wrapped = reline(fixture(), every_word=True)
    result = parse_snapshot(wrapped, URL)
    assert result["headline_yoy_pct"] == Decimal("2.7")
    assert len(result["line_locators"]["opening"]) > 1
    assert len(result["line_locators"]["target"]) > 1
    assert result["snapshot_string_sha256"] != parse_snapshot(fixture(), URL)["snapshot_string_sha256"]


@pytest.mark.parametrize("replacement", ["after seasonal adjustment", "before seasonal adjustment for core items"])
def test_wrapped_monthly_or_core_confounds_rejected(replacement):
    altered = fixture().replace("before seasonal adjustment", replacement)
    with pytest.raises(ValueError, match="target"):
        parse_snapshot(reline(altered, every_word=True), URL)


def test_notice_before_embargo_is_preserved_and_pending():
    note = "(NOTE: Reissued February 14, 2024, correcting tables.)"
    result = parse_snapshot(reline(fixture(), prepend=note), URL)
    assert result["correction_literal_present"] is True
    assert note in result["correction_notice"]
    assert note in result["header_and_notice_preamble"]
    assert result["readiness"] is False


def test_prefix_starting_after_l0_is_not_complete():
    with pytest.raises(ValueError, match="locators"):
        parse_snapshot(reline(fixture(), first=1), URL)


def test_never_repairs_numeric_or_letter_breaks():
    for altered in [fixture().replace("2.7", "2. 7"), fixture().replace("increased 2.7", "increa sed 2.7")]:
        with pytest.raises(ValueError, match="target"):
            parse_snapshot(altered, URL)

