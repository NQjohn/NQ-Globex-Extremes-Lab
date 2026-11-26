"""Supplemental two-document PDF grammar; synthetic only until separate freeze.

No I/O, HTML fallback, implementation extraction or source self-approval.
"""
from datetime import date, datetime
import hashlib
import re

from src.data.fed_policy_v54 import RATE, DATE, MONTHS, rate_fraction, pair


OBSERVED = {
    'https://www.federalreserve.gov/monetarypolicy/files/monetary20180131a1.pdf':
        (date(2018, 1, 31), 4, 'combined_statement_then_mutable_implementation'),
    'https://www.federalreserve.gov/monetarypolicy/files/monetary20191011a1.pdf':
        (date(2019, 10, 11), 2, 'primary_technical_statement'),
}
IMPLEMENTATION = 'Decisions Regarding Monetary Policy Implementation'
TECHNICAL = 'Statement Regarding Monetary Policy Implementation'


def statement_date(url, observed_urls):
    """Guard exact observed PDF identity BEFORE touching body payload."""
    if url not in OBSERVED or url not in observed_urls:
        raise ValueError('Only two separately observed official PDF identities allowed')
    return OBSERVED[url][0]


def parse_snapshot(snapshot, url, *, observed_urls):
    day = statement_date(url, observed_urls)
    expected_pages, kind = OBSERVED[url][1:]
    if not isinstance(snapshot, str) or not snapshot.strip():
        raise ValueError('Exact decoded tool STRING required')
    first = snapshot.splitlines()[0]
    if not first.endswith('('+url+')'):
        raise ValueError('PDF source preamble identity mismatch')
    pages = re.findall(r'Number of pages: (\d+)', snapshot)
    totals = re.findall(r'Total lines: (\d+)', snapshot)
    lines = re.findall(r'^L(\d+)@P(\d+)(?:-(\d+))?: ?(.*)$', snapshot, re.M)
    if (pages != [str(expected_pages)] or len(totals) != 1
            or snapshot.count('Content type: application/pdf;') != 1):
        raise ValueError('Exact PDF page/line metadata required')
    if [int(n) for n, _, _, _ in lines] != list(range(int(totals[0]))):
        raise ValueError('Complete contiguous PDF rendered line coverage required')
    spans = [(int(p), int(end) if end else int(p)) for _, p, end, _ in lines]
    page_ids = [p for start, end in spans for p in range(start, end+1)]
    if (any(end < start or end-start > 1 for start, end in spans)
            or sorted(set(page_ids)) != list(range(expected_pages))
            or [x[0] for x in spans] != sorted(x[0] for x in spans)
            or any(left[1] > right[0] for left, right in zip(spans, spans[1:]))):
        raise ValueError('Complete ordered PDF page coverage required')
    rows = [(int(n), int(p), text) for n, p, _, text in lines]
    page_spans = {int(n): (start, end) for (n, _, _, _), (start, end) in zip(lines, spans)}
    header = r'For release at (\d{1,2}(?::\d{2})?) (a\.m\.|p\.m\.) (EST|EDT) ('+DATE+r')'
    headers = [(n, p, m) for n, p, text in rows for m in re.finditer(header, text)]
    expected_first = (0, 0) if day.year == 2018 else (1, 0)
    if (len(headers) != (4 if day.year == 2018 else 1)
            or headers[0][:2] != expected_first):
        raise ValueError('Printed release header on first PDF page required')
    expected_clock = ('2', 'p.m.', 'EST') if day.year == 2018 else ('11:00', 'a.m.', 'EDT')
    for _, _, m in headers:
        if datetime.strptime(m.group(4), '%B %d, %Y').date() != day or m.groups()[:3] != expected_clock:
            raise ValueError('Exact printed release day/clock mismatch')
    if day.year == 2018:
        if not first.startswith('Federal Reserve issues FOMC statement ('):
            raise ValueError('Observed combined PDF primary title required')
        boundaries = [(n, p) for n, p, t in rows if t == IMPLEMENTATION]
        if len(boundaries) != 1 or boundaries[0][1] != 2:
            raise ValueError('Unique implementation boundary on page2 required')
        selected = [(n, p, t) for n, p, t in rows if page_spans[n][1] < 2 and n < boundaries[0][0]]
        route = 'primary_statement_operative'
        pattern = r'\bthe Committee decided to maintain the target range for the federal funds rate at ('+RATE+r') to ('+RATE+r') percent'
    else:
        if [(n, p) for n, p, t in rows if t == TECHNICAL] != [(2, 0)]:
            raise ValueError('Observed primary technical title at L2/P0 required')
        if any(IMPLEMENTATION in t for _, _, t in rows):
            raise ValueError('Unexpected separate implementation section')
        selected = rows
        route = 'primary_authorized_domestic_directive'
        pattern = (r'the Federal Open Market Committee voted unanimously to authorize and direct the Federal Reserve Bank of New York, until instructed otherwise, '
                   r'to execute transactions in the System Open Market Account in accordance with the following domestic policy directive: '
                   r'\u201cEffective ('+DATE+r'), the Federal Open Market Committee directs the Desk to undertake open market operations as necessary to '
                   r'maintain the federal funds rate in a target range of ('+RATE+r') to ('+RATE+r') percent\.(?:(?!\u201c).)*?\u201d')
    text = ' '.join(t for _, _, t in selected)
    # Whitespace joining only: preserve each rate literal, punctuation and glyph.
    voting = re.search(r'\bVoting\b', text)
    if day.year == 2018:
        if voting is None:
            raise ValueError('Primary voting boundary required')
        body = text[:voting.start()]
    else:
        body = text
    matches = list(re.finditer(pattern, body))
    if len(matches) != 1:
        raise ValueError('Unique explicit primary PDF target clause required')
    match = matches[0]
    lower, upper = match.groups()[-2:]
    effective = datetime.strptime(match.group(1), '%B %d, %Y').date() if day.year == 2019 else None
    target = pair(lower, upper)
    offsets = []; position = 0
    for n, p, t in selected:
        if position < match.end() and position+len(t) > match.start():
            offsets.append({'line': n, 'page': p, 'page_span': list(page_spans[n])})
        position += len(t)+1
    return {'url': url, 'source_kind': kind, 'initial_announcement_date': day,
            'printed_release_date': day, 'directive_effective_date': effective, 'printed_clock': expected_clock,
            'target_lower_pct': target[0], 'target_upper_pct': target[1],
            'lower_literal': lower, 'upper_literal': upper, 'route': route,
            'route_locators': offsets,
            'printed_header_locators': [{'line': n, 'page': p} for n, p, _ in headers],
            'rendered_page_spans': [{'line': n, 'start_page': start, 'end_page': end} for n, (start, end) in page_spans.items()],
            'pages_observed': expected_pages, 'lines_observed': len(rows),
            'excluded_implementation_pages': [2, 3] if day.year == 2018 else [],
            'snapshot_string_sha256': hashlib.sha256(snapshot.encode()).hexdigest(),
            'visual_section_verification': 'external_pending',
            'version_event_date': None, 'readiness': False,
            'hash_identity': 'decoded tool string UTF8, not publisher/historical bytes'}
