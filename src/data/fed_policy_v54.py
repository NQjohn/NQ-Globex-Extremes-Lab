"""Fed statement extraction and lazy policy chronology; synthetic-only until frozen.

No I/O, fetching, model features or self-certification of source readiness.
"""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from fractions import Fraction
import hashlib
import re
from typing import Callable, Collection, Sequence
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
MONTHS = 'January February March April May June July August September October November December'.split()
MONTH = '(?:'+'|'.join(MONTHS)+')'
DATE = MONTH+r'\s+\d{1,2},\s+\d{4}'
RATE = r'(?:\d+[-\u2011]\d+/\d+|\d+/\d+|\d+\.\d+|\d+)'
COMMITTEE = r'(?:the\s+Federal\s+Open\s+Market\s+Committee|the\s+Committee)'
TITLES = {'Federal Reserve issues FOMC statement', 'Statement Regarding Monetary Policy Implementation'}


def statement_date(url: str, observed_urls: Collection[str]) -> date:
    """Validate observed official source/date BEFORE inspecting a body payload."""
    if not isinstance(url,str):
        raise ValueError('Official observed statement URL required')
    p = urlsplit(url)
    match = re.fullmatch(r'/newsevents/pressreleases/monetary(\d{8})a\.htm',p.path)
    if p.scheme != 'https' or p.netloc != 'www.federalreserve.gov' or p.query or p.fragment or match is None:
        raise ValueError('Main official a.htm statement required; no implementation/PDF fallback')
    try:
        day = datetime.strptime(match.group(1),'%Y%m%d').date()
    except ValueError as exc:
        raise ValueError('Invalid actual announcement URL date') from exc
    if not date(2016,1,1) <= day <= date(2024,12,31):
        raise ValueError('Announcement URL outside frozen source budget')
    if url not in observed_urls:
        raise ValueError('Statement path not in frozen observed inventory')
    return day


def rate_fraction(literal: str) -> Fraction:
    """Exact rational percentage points, never float or digit/letter repair."""
    if not isinstance(literal,str) or re.fullmatch(RATE,literal) is None:
        raise ValueError('Unsupported exact rate literal')
    try:
        if '-' in literal or '\u2011' in literal:
            whole,part = re.split('[-\u2011]',literal)
            fraction = Fraction(part)
            if not 0 < fraction < 1:
                raise ValueError('Mixed rate fraction must be proper')
            return Fraction(whole)+fraction
        return Fraction(literal)
    except (ValueError,ZeroDivisionError) as exc:
        raise ValueError('Invalid exact rate literal') from exc


def pair(lower: str, upper: str):
    result = rate_fraction(lower),rate_fraction(upper)
    if not 0 <= result[0] < result[1]:
        raise ValueError('Strict nonnegative federal-funds target range required')
    return result


def admissible_at(day: date) -> datetime:
    return datetime.combine(day+timedelta(days=1),time.min,NY)


def parse_snapshot(snapshot: str, url: str, *, observed_urls: Collection[str]) -> dict:
    day = statement_date(url,observed_urls)
    if not isinstance(snapshot,str) or not snapshot.splitlines() or '('+url+')' not in snapshot.splitlines()[0]:
        raise ValueError('Decoded statement tool string/source URL mismatch')
    raw_lines = [(int(n),s) for n,s in re.findall(r'^L(\d+): ?(.*)$',snapshot,re.M)]
    total = re.findall(r'Total lines: (\d+)',snapshot)
    if len(total) != 1 or not raw_lines or [n for n,_ in raw_lines] != list(range(int(total[0]))):
        raise ValueError('Complete contiguous rendered statement lines required')
    # Keep exact raw rendering and line offsets; matching tolerates whitespace only.
    text = '\n'.join(s for _,s in raw_lines)
    line_spans = []; offset = 0
    for n,s in raw_lines:
        line_spans.append((n,offset,offset+len(s))); offset += len(s)+1
    def locators(start,end):
        return [n for n,a,b in line_spans if a < end and b > start]
    press = list(re.finditer(r'^## Press Release\s*$',text,re.M))
    headings = list(re.finditer(r'^### ([^\n]+)$',text,re.M))
    if len(press) != 1 or len(headings) != 1 or headings[0].group(1).strip() not in TITLES:
        raise ValueError('Main Board statement source-kind/title required')
    heading = headings[0]
    if heading.start() <= press[0].end():
        raise ValueError('Statement header order invalid')
    header = text[press[0].end():heading.start()]
    dates = list(re.finditer(r'^('+DATE+r')\s*$',header,re.M))
    if len(dates) != 1:
        raise ValueError('Unique printed announcement date required')
    printed = datetime.strptime(re.sub(r'\s+',' ',dates[0].group(1)),'%B %d, %Y').date()
    if printed != day:
        raise ValueError('Printed announcement date differs from observed URL')
    tail = text[heading.end():]
    clocks = list(re.finditer(r'^For release at (\d{1,2})(?::(\d{2}))? (a\.m\.|p\.m\.) (EST|EDT)\s*$',tail,re.M))
    if len(clocks) != 1:
        raise ValueError('Unique printed statement release clock required')
    clock = clocks[0]; hour = int(clock.group(1)); minute = int(clock.group(2) or '0')
    if not 1 <= hour <= 12 or not 0 <= minute <= 59:
        raise ValueError('Invalid printed release clock')
    hour24 = hour%12+(12 if clock.group(3)=='p.m.' else 0)
    if datetime.combine(day,time(hour24,minute),NY).tzname() != clock.group(4):
        raise ValueError('Printed EST/EDT contradicts NY announcement date')
    body_start = heading.end()+clock.end()
    body_end_match = re.search(r'^Last Update:|^###### Board of Governors',text[body_start:],re.M)
    if body_end_match is None:
        raise ValueError('Complete statement body/footer boundary required')
    body_end = body_start+body_end_match.start()
    body = text[body_start:body_end]
    voting = re.search(r'\bVoting\b',body)
    operative_end = voting.start() if voting else len(body)
    operative_text = body[:operative_end]
    operative_pattern = (COMMITTEE+r'\s+decided(?:\s+today)?\s+to\s+(raise|lower|maintain)\s+'
        r'the\s+target\s+range\s+for\s+the\s+federal\s+funds\s+rate\s+'
        r'(?:by\s+('+RATE+r')\s+percentage\s+points?,?\s+)?(?:to|at)\s+'
        r'('+RATE+r')\s+to\s+('+RATE+r')\s+percent\b')
    decisions = list(re.finditer(operative_pattern,operative_text,re.I))
    if len(decisions) > 1:
        raise ValueError('Ambiguous operative Committee target ranges')
    routes = []
    if decisions:
        match = decisions[0]
        preceding = operative_text[:match.start()].rsplit('\n',1)[-1]
        if '>' in preceding or '"' in preceding or '\u201c' in preceding:
            raise ValueError('Quoted target is not an operative decision clause')
        lower,upper = match.group(3),match.group(4)
        # Validate a supplied action magnitude without treating it as a target.
        if match.group(2) is not None:
            rate_fraction(match.group(2))
        routes.append({'kind':'operative_committee_decision','pair':pair(lower,upper),
                       'lower_literal':lower,'upper_literal':upper,
                       'target_locators':locators(body_start+match.start(),body_start+match.end())})
    authorization_prefix = (COMMITTEE+r'\s+voted(?:\s+unanimously)?\s+to\s+authorize\s+and\s+direct\s+'
        r'the\s+Federal\s+Reserve\s+Bank\s+of\s+New\s+York,\s+until\s+instructed\s+otherwise,\s+'
        r'to\s+execute\s+transactions\s+in\s+the\s+System\s+Open\s+Market\s+Account\s+'
        r'in\s+accordance\s+with\s+the\s+following\s+domestic\s+policy\s+directive:')
    authorization = authorization_prefix+r'\s*>\s*["\u201c](?P<quote>.*?)["\u201d]'
    authorized = list(re.finditer(authorization,body,re.I|re.S))
    if len(re.findall(authorization_prefix,body,re.I)) != len(authorized):
        raise ValueError('Committee authorization has no immediately attached complete quote')
    directive_pattern = (r'^Effective\s+('+DATE+r'),\s+the\s+Federal\s+Open\s+Market\s+Committee\s+'
        r'directs\s+the\s+Desk\s+to\s+undertake\s+open\s+market\s+operations\s+as\s+necessary\s+'
        r'to\s+maintain\s+the\s+federal\s+funds\s+rate\s+in\s+a\s+target\s+range\s+of\s+'
        r'('+RATE+r')\s+to\s+('+RATE+r')\s+percent\b')
    if len(authorized) > 1:
        raise ValueError('Ambiguous authorized domestic policy directives')
    if authorized:
        authorization_match = authorized[0]; quoted = authorization_match.group('quote')
        directive = re.search(directive_pattern,quoted,re.I)
        if directive is None:
            raise ValueError('Authorized directive target identity missing')
        # A second federal-funds target clause inside this quote is ambiguous.
        if len(re.findall(r'maintain\s+the\s+federal\s+funds\s+rate\s+in\s+a\s+target\s+range',quoted,re.I)) != 1:
            raise ValueError('Multiple targets in authorized directive')
        lower,upper = directive.group(2),directive.group(3)
        start = body_start+authorization_match.start('quote')+directive.start()
        end = body_start+authorization_match.start('quote')+directive.end()
        routes.append({'kind':'committee_authorized_domestic_directive','pair':pair(lower,upper),
                       'lower_literal':lower,'upper_literal':upper,
                       'directive_effective_date_literal':directive.group(1),
                       'authorization_locators':locators(body_start+authorization_match.start(),start),
                       'target_locators':locators(start,end)})
    if not routes or any(route['pair'] != routes[0]['pair'] for route in routes[1:]):
        raise ValueError('No unambiguous agreed federal-funds target pair; whole source pending')
    date_start = press[0].end()+dates[0].start()
    clock_start = heading.end()+clock.start()
    return {'url':url,'source_kind':'official_main_statement_HTML',
            'initial_announcement_date':day,'printed_release_date':printed,
            'printed_release_time':f'{hour24:02d}:{minute:02d}','printed_timezone':clock.group(4),
            'target_lower_pct':routes[0]['pair'][0],'target_upper_pct':routes[0]['pair'][1],
            'range_routes':routes,'printed_date_locators':locators(date_start,press[0].end()+dates[0].end()),
            'printed_clock_locators':locators(clock_start,heading.end()+clock.end()),
            'notice_lines':[{'line':n,'text':s} for n,s in raw_lines if re.search(r'NOTE|correct|revis|Last Update:',s,re.I)],
            'snapshot_string_sha256':hashlib.sha256(snapshot.encode('utf-8')).hexdigest(),
            'hash_identity':'decoded tool string UTF8, not wrapper/publisher/historical bytes',
            'initial_admissible_at_if_proven':admissible_at(day),
            'version_event_date':None,'version_admissible_at':None,'readiness':False}


@dataclass(frozen=True)
class PolicyEvent:
    announcement_date: date
    event_date: date
    payload: Callable[[], tuple[Fraction,Fraction]]
    order_within_day: int | None = None
    terminal_day_proven: bool = False


def resolve_policy(events: Sequence[PolicyEvent], cutoff: datetime, *, global_audit_passed=False):
    if global_audit_passed is not True:
        raise ValueError('Global ALL-midnight Fed source proof pending')
    if not isinstance(cutoff,datetime) or cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise ValueError('Aware NY-midnight cutoff required')
    local = cutoff.astimezone(NY)
    if local.time() != time.min or local.year >= 2025:
        raise ValueError('Pre2025 NY-midnight cutoff required')
    # Future versions/announcements do not participate in metadata validation or payload reads.
    eligible = [e for e in events if admissible_at(e.event_date) <= local]
    chosen = []
    for announced in sorted({e.announcement_date for e in eligible}):
        versions = [e for e in eligible if e.announcement_date == announced]
        if not date(2016,1,1) <= announced <= date(2024,12,31) or any(e.event_date < announced for e in versions):
            raise ValueError('Invalid announcement/version chronology')
        newest = max(e.event_date for e in versions)
        terminal = [e for e in versions if e.event_date == newest]
        if len(terminal) > 1:
            orders = [e.order_within_day for e in terminal]
            if any(type(n) is not int for n in orders) or len(set(orders)) != len(orders):
                raise ValueError('Unknown same-day policy version order')
            selected = max(terminal,key=lambda e:e.order_within_day)
        else:
            selected = terminal[0]
        if selected.terminal_day_proven is not True:
            raise ValueError('Required terminal target version is unknown')
        chosen.append(selected)
    if not chosen:
        raise ValueError('No admitted policy announcement')
    previous = None; last_change = None; active_pair = None
    for selected in chosen:
        current_pair = selected.payload()
        if (not isinstance(current_pair,tuple) or len(current_pair) != 2
                or any(not isinstance(v,Fraction) for v in current_pair)
                or not 0 <= current_pair[0] < current_pair[1]):
            raise ValueError('Unknown or invalid exact target pair')
        if previous is not None and current_pair != previous:
            last_change = selected.announcement_date
        previous = active_pair = current_pair
    if last_change is None:
        raise ValueError('Prior actual target-pair change age unknown; observed change seed required')
    latest = chosen[-1]
    evidence_latest = max(e.event_date for e in chosen)
    return {'available':True,'target_upper_pct':active_pair[1],
            'last_change_date':last_change,'change_age_days':(local.date()-last_change).days,
            'initial_announcement_date':latest.announcement_date,
            'version_event_date':latest.event_date,
            'active_target_available_at':admissible_at(latest.event_date),
            'evidence_latest_event_date':evidence_latest,
            'available_at':max(admissible_at(e.event_date) for e in chosen),
            'evidence_level':'conditional_R1_historical_dated_content_assumption'}
