"""CPI v51 R1 parser and causal version mechanics; no I/O or collection entrypoint.

Prepared against synthetic fixtures only. Parsing does not certify source readiness.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
import hashlib
import re
from typing import Callable, Mapping, Sequence
from zoneinfo import ZoneInfo

from scripts.collect_cpi_release_metadata_v51 import release_date

NY = ZoneInfo("America/New_York")
MONTHS = ("January February March April May June July August September October November December").split()
MONTH_PATTERN = "(?:" + "|".join(MONTHS) + ")"


def admissible_at(event_date: date) -> datetime:
    """Next civil calendar midnight, including weekends and DST transitions."""
    return datetime.combine(event_date + timedelta(days=1), time.min, NY)


def parse_snapshot(snapshot: str, url: str) -> dict:
    """Parse one rendered tool STRING; never fetch, certify, or infer historical bytes."""
    day = release_date(url)  # Validate budget before inspecting snapshot payload.
    if not isinstance(snapshot, str):
        raise ValueError("Expected decoded public web tool result string")
    if not snapshot.splitlines() or f"({url})" not in snapshot.splitlines()[0]:
        raise ValueError("Snapshot absolute source URL mismatch")
    lines = [(int(m.group(1)), m.group(2)) for m in
             re.finditer(r"^L(\d+): ?(.*)$", snapshot, re.MULTILINE)]
    if not lines or lines[0][0] != 0 or len({n for n, _ in lines}) != len(lines):
        raise ValueError("Missing or duplicate rendered line locators")
    if any(b[0] != a[0] + 1 for a, b in zip(lines, lines[1:])):
        raise ValueError("Noncontiguous rendered excerpt")
    text = "\n".join(s for _, s in lines)
    start_literal = "Transmission of material in this release is embargoed until"
    def flexible(literal):
        return re.escape(literal).replace(r"\ ", r"\s+")

    starts = list(re.finditer(flexible(start_literal), text))
    if len(starts) != 1:
        raise ValueError("Missing or ambiguous embargo header")
    start = starts[0].start()
    opening_literal = "The Consumer Price Index for All Urban Consumers (CPI-U)"
    opening_match = re.search(flexible(opening_literal), text[start:])
    if opening_match is None:
        raise ValueError("Missing national CPI-U opening narrative")
    opening = start + opening_match.start()
    preamble = text[:opening]  # Complete contiguous prefix, including pre-embargo notices.
    title_pattern = r"CONSUMER\s+PRICE\s+INDEX\s*[\u2013\u2014\u2212\-]"
    header = re.split(title_pattern, text[start:opening], maxsplit=1, flags=re.I)[0]
    header = re.sub(r"\s+", " ", header)
    clocks = re.findall(r"\b(\d{1,2}):(\d{2})\s*a\.m\.\s*\((ET|EST|EDT)\)", header)
    dates = re.findall(r"\b(" + MONTH_PATTERN + r"\s+\d{1,2},\s+\d{4})", header)
    identifiers = re.findall(r"\bUSDL-\d{2}-\d{4}\b", header)
    if len(clocks) != 1 or len(dates) != 1 or len(identifiers) != 1:
        raise ValueError("Incomplete or ambiguous printed header")
    printed = datetime.strptime(dates[0], "%B %d, %Y").date()
    if printed != day:
        raise ValueError("Printed release date differs from URL")
    hour, minute, zone = clocks[0]
    if (int(hour), int(minute)) != (8, 30):
        raise ValueError("Unexpected printed CPI release clock")
    if zone in ("EST", "EDT") and datetime.combine(day, time(8, 30), NY).tzname() != zone:
        raise ValueError("Printed timezone contradicts NY civil date")
    titles = re.findall(title_pattern + r"\s*(" + MONTH_PATTERN + r")\s+(\d{4})", preamble, re.I)
    if len(titles) != 1:
        raise ValueError("Missing or ambiguous reference title")
    month_name, year = titles[0]
    month = date(int(year), next(i for i, m in enumerate(MONTHS, 1) if m.lower() == month_name.lower()), 1)
    if month >= day.replace(day=1):
        raise ValueError("Reference month is not before actual release month")
    # Opening paragraph only: exclude later core, CPI-W, chained, tables or repeats.
    tail = text[opening:]
    raw_paragraph = re.split(r"\n\s*\n", tail, maxsplit=1)[0]
    paragraph = re.sub(r"\s+", " ", raw_paragraph)
    annual_pattern = (
        r"Over the last 12 months,\s*the all[ -]items index\s+"
        r"(increased|rose|decreased|declined|fell)\s+([+-]?\d+\.\d)\s+percent\s+before seasonal adjustment\.")
    annual = re.findall(annual_pattern, paragraph, re.I)
    if len(annual) != 1:
        raise ValueError("Missing or ambiguous opening all-items 12-month NSA target")
    direction, literal = annual[0]
    magnitude = Decimal(literal)
    if magnitude < 0:
        raise ValueError("Signed magnitude conflicts with direction grammar")
    rate = -magnitude if direction.lower() in ("decreased", "declined", "fell") else magnitude
    # Decimal unary minus drops a zero sign; preserve a declared declining zero.
    if magnitude.is_zero() and direction.lower() in ("decreased", "declined", "fell"):
        rate = Decimal("-0.0")
    notice = preamble[preamble.find("(NOTE:"):] if "(NOTE:" in preamble else ""
    correction = bool(re.search(r"reissued|re-issued|correct", preamble, re.I))
    def span_lines(begin, end):
        found, offset = [], 0
        for n, s in lines:
            if offset < end and offset + len(s) > begin:
                found.append(n)
            offset += len(s) + 1
        return found

    semantic_target = re.search(annual_pattern, paragraph, re.I)
    raw_target = re.search(flexible(semantic_target.group(0)), raw_paragraph, re.I)
    title_match = re.search(title_pattern, text, re.I)
    locators = {
        "embargo": span_lines(starts[0].start(), starts[0].end()),
        "title": span_lines(title_match.start(), title_match.end()),
        "opening": span_lines(opening, start + opening_match.end()),
        "target": span_lines(opening + raw_target.start(), opening + raw_target.end()),
    }
    return {
        "url": url, "initial_release_date": day, "reference_month": month.isoformat()[:7],
        "printed_release_date": printed, "printed_time": f"{int(hour):02d}:{minute}",
        "printed_timezone": zone, "usdl": identifiers[0],
        "initial_event_admissible_at_if_proven": admissible_at(day),
        "headline_yoy_pct": rate, "correction_notice": notice,
        "header_and_notice_preamble": preamble,
        "correction_literal_present": correction,
        "snapshot_string_sha256": hashlib.sha256(snapshot.encode("utf-8")).hexdigest(),
        "hash_identity": "decoded tool result string UTF-8; NOT publisher HTML or wrapper-file bytes",
        "line_locators": locators, "readiness": False,
        "version_event_date": None,
        "version_admissible_at": None,
        "reason": "Independent global daily-version audit required; current text is not backdated.",
    }


@dataclass(frozen=True)
class ReleaseEvent:
    reference_month: str
    initial_release_date: date
    event_date: date
    payload: Callable[[], Decimal]
    order_within_day: int | None = None
    terminal_day_proven: bool = False


def resolve_headline(events: Sequence[ReleaseEvent], cutoff: datetime, *,
                     global_audit_passed: bool = False) -> Mapping:
    """Resolve metadata first. Unknown global evidence aborts the entire candidate."""
    if not global_audit_passed:
        raise ValueError("Global ALL-midnight source audit pending")
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise ValueError("Timezone-aware cutoff required")
    local = cutoff.astimezone(NY)
    if local.time() != time.min:
        raise ValueError("Midnight NY cutoff required")
    # No payload access before causal filtering.
    eligible = [e for e in events if admissible_at(e.event_date) <= local]
    if not eligible:
        raise ValueError("No admissible source event")
    resolved = {}
    for month in {e.reference_month for e in eligible}:
        group = [e for e in eligible if e.reference_month == month]
        if not re.fullmatch(r"\d{4}-\d{2}", month):
            raise ValueError("Invalid canonical reference month")
        try:
            reference = datetime.strptime(month, "%Y-%m").date()
        except ValueError as exc:
            raise ValueError("Invalid reference month") from exc
        if len({e.initial_release_date for e in group}) != 1:
            raise ValueError("Inconsistent initial release date")
        if any(e.initial_release_date > e.event_date or reference >= e.initial_release_date.replace(day=1) for e in group):
            raise ValueError("Invalid event chronology")
        newest_day = max(e.event_date for e in group)
        latest = [e for e in group if e.event_date == newest_day]
        if len(latest) > 1:
            orders = [e.order_within_day for e in latest]
            if any(n is None for n in orders) or len(set(orders)) != len(orders):
                raise ValueError("Ambiguous same-day version order")
            chosen = max(latest, key=lambda e: e.order_within_day)
        else:
            chosen = latest[0]
        if not chosen.terminal_day_proven:
            raise ValueError("Terminal daily version not positively proven")
        resolved[month] = chosen
    chosen = resolved[max(resolved)]
    value = chosen.payload()
    if not isinstance(value, Decimal) or not value.is_finite():
        raise ValueError("Finite Decimal target required")
    return {"reference_month": chosen.reference_month, "headline_yoy_pct": value,
            "initial_release_date": chosen.initial_release_date,
            "version_event_date": chosen.event_date,
            "available_at": admissible_at(chosen.event_date),
            "source_age_days": (local.date() - chosen.initial_release_date).days}

