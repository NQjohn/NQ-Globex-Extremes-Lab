"""v51r3 population-boundary layout revision; synthetic-only until frozen."""
from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal
import hashlib
import re

# Frozen R1 source/causal mechanics remain unchanged.
from src.data.cpi_headline_v51 import (
    NY, MONTHS, MONTH_PATTERN, ReleaseEvent, admissible_at, release_date, resolve_headline,
)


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
    title_pattern = r"CONSUMER\s+PRICE\s+INDEX\s*([\u2013\u2014\u2212\-\uFFFD])"
    header_parts = re.split(r"\n\s*\n", text[start:opening], maxsplit=1)
    if len(header_parts) != 2:
        raise ValueError("Missing blank terminator for embargo block")
    header = header_parts[0]
    header = re.sub(r"\s+", " ", header)
    clocks = re.findall(r"\b(\d{1,2}):(\d{2})\s*a\.m\.\s*\((ET|EST|EDT)\)", header)
    dates = re.findall(r"\b(" + MONTH_PATTERN + r"\s+\d{1,2},\s+\d{4})", header)
    id_pattern = r"\bUSDL-\d{2}-\d{4}\b"
    header_ids = re.findall(id_pattern, header)
    title_boundary = re.search(title_pattern, text[start:opening], re.I)
    if title_boundary is None:
        raise ValueError("Missing reference title boundary")
    contact_region = text[start:opening][len(header_parts[0]):title_boundary.start()]
    contact_ids = re.findall(id_pattern, contact_region)
    identifiers = header_ids + contact_ids
    usdl_source = "embargo_block" if header_ids else "bounded_contact_block"
    if contact_ids:
        if re.search(r"NOTE:|reissued|re-issued|correct", contact_region, re.I):
            raise ValueError("Identifier contact block contains correction notes")
        contact_lines = [s for s in contact_region.splitlines() if re.search(id_pattern, s)]
        if any(not re.match(r"\s*(?:Technical information|Media [Cc]ontact):", s) for s in contact_lines):
            raise ValueError("Identifier outside labeled contact metadata")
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
    separator, month_name, year = titles[0]
    month = date(int(year), next(i for i, m in enumerate(MONTHS, 1) if m.lower() == month_name.lower()), 1)
    if month >= day.replace(day=1):
        raise ValueError("Reference month is not before actual release month")
    # Opening paragraph only: exclude later core, CPI-W, chained, tables or repeats.
    tail = text[opening:]
    raw_paragraph = re.split(r"\n\s*\n", tail, maxsplit=1)[0]
    paragraph = re.sub(r"\s+", " ", raw_paragraph)
    annual_pattern = (
        r"Over the last 12 months,\s*the all[ -]items index\s+"
        r"(increased|rose|decreased|declined|fell)\s+([+-]?\d+\.\d)\s+percent"
        r"(\s+before seasonal adjustment)?([.;])(?=\s|$)")
    annual = list(re.finditer(annual_pattern, paragraph, re.I))
    annual_markers = re.findall(r"Over the last 12 months,\s*the all[ -]items index\b", paragraph, re.I)
    if len(annual) != 1 or len(annual_markers) != 1:
        raise ValueError("Missing or ambiguous opening all-items 12-month NSA target")
    semantic_target = annual[0]
    direction, literal, explicit_nsa, delimiter = semantic_target.groups()

    def signed_decimal(action, token):
        magnitude = Decimal(token)
        if magnitude < 0:
            raise ValueError("Signed magnitude conflicts with direction grammar")
        decreasing = action.lower() in ("decreased", "declined", "fell")
        if decreasing and magnitude.is_zero():
            return Decimal("-0.0")
        return -magnitude if decreasing else magnitude

    rate = signed_decimal(direction, literal)
    identity_route = "opening_explicit_NSA"
    raw_corroboration_span = None
    if not explicit_nsa:
        if delimiter != ".":
            raise ValueError("Short annual clause requires period terminator")
        identity_route = "short_opening_same_capture_NSA_corroborated"
        headings = list(re.finditer(flexible("Not seasonally adjusted CPI measures"), text))
        if len(headings) != 1:
            raise ValueError("Missing or ambiguous explicit NSA subsection")
        if headings[0].start() <= opening + len(raw_paragraph):
            raise ValueError("NSA corroboration must follow the opening paragraph")
        after_heading = text[headings[0].end():]
        nsa_start = headings[0].end() + len(after_heading) - len(after_heading.lstrip())
        # A rendered blank can be absent between population narratives.
        # Only complete explicit next-population identities delimit CPI-U.
        other_population = re.search(
            flexible("The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W)") + "|" +
            flexible("The Chained Consumer Price Index for All Urban Consumers (C-CPI-U)"), text[nsa_start:])
        subsection_end = nsa_start + other_population.start() if other_population else len(text)
        raw_nsa = re.split(r"\n\s*\n", text[nsa_start:subsection_end], maxsplit=1)[0]
        nsa = re.sub(r"\s+", " ", raw_nsa)
        corroboration_pattern = (
            r"^The Consumer Price Index for All Urban Consumers \(CPI-U\)\s+"
            r"(increased|rose|decreased|declined|fell)\s+([+-]?\d+\.\d)\s+percent\s+"
            r"over the last 12 months to an index level of\s+")
        corroboration = re.search(corroboration_pattern, nsa, re.I)
        if corroboration is None:
            raise ValueError("Missing exact national CPI-U annual NSA corroboration")
        if len(re.findall(r"percent\s+over the last 12 months\b", nsa, re.I)) != 1:
            raise ValueError("Ambiguous annual NSA corroboration clauses")
        if len(re.findall(flexible(opening_literal), text[nsa_start:subsection_end])) != 1:
            raise ValueError("Ambiguous national CPI-U NSA paragraph")
        corroborated = signed_decimal(*corroboration.groups())
        if rate != corroborated or rate.is_signed() != corroborated.is_signed():
            raise ValueError("Opening and explicit NSA annual tokens disagree")
        raw_corrob = re.search(flexible(corroboration.group(0).rstrip()), raw_nsa, re.I)
        raw_corroboration_span = (nsa_start + raw_corrob.start(), nsa_start + raw_corrob.end())
    notice = preamble[preamble.find("(NOTE:"):] if "(NOTE:" in preamble else ""
    correction = bool(re.search(r"reissued|re-issued|correct", preamble, re.I))
    def span_lines(begin, end):
        found, offset = [], 0
        for n, s in lines:
            if offset < end and offset + len(s) > begin:
                found.append(n)
            offset += len(s) + 1
        return found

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
        "title_separator": separator,
        "title_separator_codepoints": [f"U+{ord(separator):04X}"],
        "layout_warning": "Nonsemantic U+FFFD title separator preserved verbatim" if separator == "\uFFFD" else None,
        "parser_revision": "v51r3",
        "identity_route": identity_route,
        "usdl_source": usdl_source,
        "corroboration_line_locators": span_lines(*raw_corroboration_span) if raw_corroboration_span else [],
        "usdl_line_locators": [n for n, s in lines if identifiers[0] in s],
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






