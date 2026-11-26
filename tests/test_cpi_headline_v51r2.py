"""Invented source-format fixtures only; never load real CPI snapshots."""
from decimal import Decimal
import hashlib
import pytest
from src.data import cpi_headline_v51r1 as old
from src.data import cpi_headline_v51r2 as new

URL = "https://www.bls.gov/news.release/archives/cpi_02132024.htm"
OPEN = "The Consumer Price Index for All Urban Consumers (CPI-U)"


def fixture(*, short=False, semicolon=False, rate="2.7", action="increased",
            corroboration=None, contact_id=False, before="", after="", extra=""):
    identifier = "USDL-24-9999"
    end = "." if short else (" before seasonal adjustment;" if semicolon else " before seasonal adjustment.")
    prose = (f"{OPEN} increased 9.9 percent in January on a seasonally adjusted basis. "
             f"Over the last 12 months, the all items index {action} {rate} percent{end}")
    if semicolon:
        prose += " This was the largest increase since a 8.8-percent increase in a past period."
    prose += extra
    rows = [before, "Transmission of material in this release is embargoed until",
            "8:30 a.m. (ET) February 13, 2024" + ("" if contact_id else " " + identifier),
            "", "Technical information: synthetic@example.test",
            "Media Contact: synthetic@example.test" + (" " + identifier if contact_id else ""),
            "", "CONSUMER PRICE INDEX - JANUARY 2024", after, "", prose, "",
            "All items less food and energy increased 7.7 percent.", ""]
    if corroboration is not None:
        rows += ["Not seasonally adjusted CPI measures", "", corroboration, "",
                 "The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W) increased 6.6 percent."]
    return render(rows)


def render(rows):
    rows = [line for row in rows for line in row.split("\n")]
    return f"Synthetic ({URL})\n" + "\n".join(f"L{i}: {s}" for i, s in enumerate(rows))


def nsa(rate="2.7", action="increased"):
    return f"{OPEN} {action} {rate} percent over the last 12 months to an index level of 123.4. For the month, the index rose 5.5 percent prior to seasonal adjustment."


@pytest.mark.parametrize("i", range(98))
def test_clean_semantic_parity_on_98_invented_fixtures(i):
    raw = fixture(rate=f"{Decimal(i) / 10:.1f}")
    before, after = old.parse_snapshot(raw, URL), new.parse_snapshot(raw, URL)
    assert {k: after[k] for k in before if k != "parser_revision"} == {k:v for k,v in before.items() if k != "parser_revision"}
    assert after["parser_revision"] == "v51r2"


def test_semicolon_clause_with_historical_numbers_and_core_confounds():
    raw = fixture(semicolon=True, extra=" All items less food and energy rose 7.7 percent. Monthly SA change was 9.9 percent.")
    result = new.parse_snapshot(raw, URL)
    assert result["headline_yoy_pct"] == Decimal("2.7")
    assert result["identity_route"] == "opening_explicit_NSA"
    assert result["corroboration_line_locators"] == []
    assert result["snapshot_string_sha256"] == hashlib.sha256(raw.encode()).hexdigest()


@pytest.mark.parametrize("literal", [" before seasonal adjustment:", " before seasonal adjustment,",
                                     " before seasonal adjustment;word", " after seasonal adjustment."])
def test_unsafe_clause_delimiters_rejected(literal):
    raw = fixture().replace(" before seasonal adjustment.", literal)
    with pytest.raises(ValueError):
        new.parse_snapshot(raw, URL)


@pytest.mark.parametrize("rate,action", [("2.7","increased"), ("0.4","fell"), ("0.0","decreased"), ("0.0","rose")])
def test_short_opening_requires_exact_signed_same_capture_nsa(rate, action):
    result = new.parse_snapshot(fixture(short=True, rate=rate, action=action, corroboration=nsa(rate,action)), URL)
    assert result["identity_route"] == "short_opening_same_capture_NSA_corroborated"
    assert result["corroboration_line_locators"]
    assert result["readiness"] is False


@pytest.mark.parametrize("corroboration", [
    None, nsa("3.1"), nsa().replace("(CPI-U)", "(CPI-W)"),
    nsa().replace("All Urban Consumers", "Urban Wage Earners"),
    nsa().replace("over the last 12 months", "over the last month"),
    nsa().replace("increased 2.7 percent over", "increased 2.7 percent on a seasonally adjusted basis over"),
    nsa().replace("increased 2.7", "all items less food and energy increased 2.7"),
    nsa()+ " "+nsa(), nsa().replace("2.7", "2.\ufffd"),
])
def test_short_missing_mismatch_core_SA_CPIW_or_ambiguous_nsa_rejected(corroboration):
    with pytest.raises(ValueError):
        new.parse_snapshot(fixture(short=True, corroboration=corroboration), URL)


def test_negative_zero_sign_mismatch_is_not_equal():
    with pytest.raises(ValueError, match="disagree"):
        new.parse_snapshot(fixture(short=True, rate="0.0", action="decreased", corroboration=nsa("0.0","rose")), URL)


def test_duplicate_nsa_headings_rejected():
    raw = fixture(short=True, corroboration=nsa()).replace("Not seasonally adjusted CPI measures",
           "Not seasonally adjusted CPI measures Not seasonally adjusted CPI measures")
    with pytest.raises(ValueError, match="subsection"):
        new.parse_snapshot(raw, URL)


def test_separate_duplicate_nsa_paragraph_rejected():
    raw = fixture(short=True, corroboration=nsa() + "\n\n" + nsa("3.1"))
    with pytest.raises(ValueError, match="Ambiguous"):
        new.parse_snapshot(raw, URL)


def test_second_annual_clause_inside_nsa_paragraph_rejected():
    raw = fixture(short=True, corroboration=nsa() + " Another index rose 3.1 percent over the last 12 months.")
    with pytest.raises(ValueError, match="Ambiguous"):
        new.parse_snapshot(raw, URL)


@pytest.mark.parametrize("before,after", [
    ("2.7 percent before", "2.\ufffd percent before"),
    ("increased 2.7", "increa\ufffdsed 2.7"),
    ("JANUARY 2024", "JANU\ufffdARY 2024"),
    ("February 13, 2024", "February 1\ufffd, 2024"),
    ("All Urban Consumers (CPI-U)", "All Urban Consumers (CPI-W)"),
    ("the all items index", "the all items less food and energy index"),
])
def test_semantic_corruption_or_core_substitution_rejected(before, after):
    with pytest.raises(ValueError):
        new.parse_snapshot(fixture().replace(before, after), URL)


def test_missing_opening_never_falls_back_to_nsa_subsection():
    raw = fixture(short=True, corroboration=nsa()).replace("Over the last 12 months, the all items index increased 2.7 percent.", "")
    with pytest.raises(ValueError, match="target"):
        new.parse_snapshot(raw, URL)


def test_conflicting_opening_targets_rejected():
    extra = " Over the last 12 months, the all items index rose 3.1 percent before seasonal adjustment."
    with pytest.raises(ValueError):
        new.parse_snapshot(fixture(semicolon=True, extra=extra), URL)


def test_usdl_may_be_in_bounded_contact_block_but_dates_stay_embargo_only():
    raw = fixture(contact_id=True)
    result = new.parse_snapshot(raw, URL)
    assert result["usdl"] == "USDL-24-9999"
    assert result["usdl_source"] == "bounded_contact_block"
    assert result["usdl_line_locators"] == [5]


@pytest.mark.parametrize("change", [
    lambda s:s.replace("Media Contact:", "Random line:"),
    lambda s:s.replace("Technical information: synthetic@example.test", "Technical information: USDL-24-8888"),
    lambda s:s.replace("Media Contact: synthetic@example.test", "(NOTE: reissued February 14, 2024) Media Contact:"),
    lambda s:s.replace("February 13, 2024", "").replace("Media Contact:", "Media Contact: February 13, 2024"),
    lambda s:s.replace("USDL-24-9999", "USDL-24-999\ufffd"),
])
def test_unbounded_missing_or_ambiguous_contact_identifier_rejected(change):
    with pytest.raises(ValueError):
        new.parse_snapshot(change(fixture(contact_id=True)), URL)


def test_correction_dates_do_not_enter_header_or_change_readiness():
    raw = fixture(before="(NOTE: reissued February 14, 2024.)",
                  after="(NOTE: corrected again February 15, 2024.)")
    result = new.parse_snapshot(raw, URL)
    assert result["printed_release_date"].isoformat() == "2024-02-13"
    assert result["readiness"] is False
    assert result["version_admissible_at"] is None


def test_causal_mechanics_and_snapshot_guard_unchanged():
    assert new.ReleaseEvent is old.ReleaseEvent
    assert new.resolve_headline is old.resolve_headline
    assert new.admissible_at is old.admissible_at
    with pytest.raises(ValueError, match="budget"):
        new.parse_snapshot(object(), "https://www.bls.gov/news.release/archives/cpi_01152025.htm")

