"""Offline documentary version proof. Synthetic-only until separately frozen."""
from datetime import date, datetime
from decimal import Decimal
import hashlib
import re

from src.data.cpi_headline_v51 import MONTHS, NY, ReleaseEvent, admissible_at, resolve_headline, release_date

ROUTES = {'ordinary', 'card', 'jec', 'original_text', 'corrected_quote', 'card_later_reissue',
          'outside_required'}
CATALOGUE_CLASSES = {'outside_required_temporal_graph', 'different_artifact_or_population_or_field',
                     'required_national_release_exception'}
LATER_REISSUES = {'2021-01-13': '2021-01-19', '2021-02-10': '2021-02-11'}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def normal(text):
    return re.sub(r'\s+', ' ', text).strip()


def rendered_lines(snapshot, pdf=False):
    pattern = r'^L(\d+)@P0: ?(.*)$' if pdf else r'^L(\d+): ?(.*)$'
    pairs = [(int(n), s) for n, s in re.findall(pattern, snapshot, re.M)]
    if not pairs or len(dict(pairs)) != len(pairs):
        raise ValueError('Missing or duplicate evidence locators')
    return dict(pairs)


def document_from_result(result, url):
    """Split combined web result at actual document headers, not guessed page bytes."""
    headers = list(re.finditer(r'^.*\(https://[^\n]+\)\s*$', result, re.M))
    matches = [i for i, m in enumerate(headers) if '(' + url + ')' in m.group()]
    if len(matches) != 1:
        raise ValueError('Missing or ambiguous corroboration document URL')
    i = matches[0]
    end = headers[i+1].start() if i+1 < len(headers) else len(result)
    return result[headers[i].start():end]


def signed_rate(direction, literal):
    value = Decimal(literal)
    if not value.is_finite() or value < 0:
        raise ValueError('Finite unsigned magnitude required')
    return value.copy_negate() if direction.lower() in ('decreased', 'declined', 'fell') else value


def same_decimal(left, right):
    # Retain declared negative zero as part of exact signed representation.
    return left == right and (not left.is_zero() or left.is_signed() == right.is_signed())


def independent_nsa(snapshot, expected, reference_month):
    """Independent NSA section, distinct from the parser's opening paragraph."""
    lines = rendered_lines(snapshot)
    text = '\n'.join(lines.values())
    matches = list(re.finditer(r'Not seasonally adjusted CPI measures', text, re.I))
    if len(matches) != 1:
        raise ValueError('One explicit NSA section required')
    tail = text[matches[0].end():]
    tail = re.split(r'The Consumer Price Index for Urban Wage Earners|The Chained Consumer', tail, 1)[0]
    normalized = normal(tail)
    pattern = (r'The Consumer Price Index for All Urban Consumers \(CPI-U\) '
               r'(increased|rose|decreased|declined|fell) (\d+\.\d) percent '
               r'over the last 12 months to an index level of')
    annual = re.findall(pattern, normalized, re.I)
    if len(annual) != 1 or not same_decimal(signed_rate(*annual[0]), expected):
        raise ValueError('Independent national NSA annual target mismatch')
    # Exact national geography/population label, not the regional/core tables.
    all_text = normal(text)
    header = 'Table A. Percent changes in CPI for All Urban Consumers (CPI-U): U.S. city average'
    if header.lower() not in all_text.lower():
        raise ValueError('National Table A identity required')
    if not re.fullmatch(r'\d{4}-\d{2}', reference_month):
        raise ValueError('Canonical reference month required')
    ref = date.fromisoformat(reference_month + '-01')
    target_lines = [n for n, s in lines.items() if 'Not seasonally adjusted CPI measures' in s]
    return {'route': 'independent_nsa_paragraph_and_national_table_A_identity',
            'section_header_locators': target_lines, 'reference_month': ref.isoformat()[:7],
            'snapshot_string_sha256': sha(snapshot)}


def card_rate(snapshot, initial_day, reference_month):
    lines = rendered_lines(snapshot, pdf=True)
    day = date.fromisoformat(initial_day)
    month = date.fromisoformat(reference_month + '-01')
    if normal(lines.get(0, '')) != 'CONSUMER PRICE INDEX' or normal(lines.get(1, '')) != f'{MONTHS[month.month-1]} {month.year}':
        raise ValueError('Card reference title mismatch')
    expected_date = f'For release: {day.strftime("%A")}, {MONTHS[day.month-1]} {day.day}, {day.year}'
    if normal(lines.get(3, '')) != expected_date:
        raise ValueError('Card printed date mismatch')
    if normal(lines.get(5, '')) != 'All urban consumers Wage earners & clerical workers':
        raise ValueError('Card population columns mismatch')
    if normal(lines.get(18, '')) not in ('U.S. City Average1', 'U.S. City Average¹'):
        raise ValueError('Card national geography mismatch')
    short = MONTHS[month.month-1][:3]
    if normal(lines.get(10, '')) != f'{short} {str(month.year-1)[2:]} to' or normal(lines.get(11, '')) != f'{short} {str(month.year)[2:]}':
        raise ValueError('Card annual interval mismatch')
    match = re.fullmatch(r'All items \(1982-84=100\)\s+(.+)', lines.get(19, ''))
    tokens = match.group(1).split() if match else []
    if len(tokens) != 6 or any(not re.fullmatch(r'[+-]?\d+\.\d+', x) for x in tokens):
        raise ValueError('Card all-items columns ambiguous')
    value = Decimal(tokens[1])  # CPI-U annual; never index/monthly or CPI-W.
    if value.as_tuple().exponent != -1:
        raise ValueError('One-decimal card target required')
    return value


def jec_rate(snapshot, initial_day):
    lines = rendered_lines(snapshot)
    day = date.fromisoformat(initial_day)
    text = normal(' '.join(lines.values()))
    date_literal = f'{MONTHS[day.month-1]} {day.day}, {day.year}'
    if date_literal not in text:
        raise ValueError('JEC printed day missing')
    bullets = [normal(s) for s in lines.values()
               if re.match(r'^\s*(?:\*\s*)?Headline CPI-U inflation\b', normal(s))
               and re.search(r'% y/y\.', normal(s)) and 'm/m' in normal(s)
               and not re.search(r'core|CPI-W|C-CPI-U|cumulative', normal(s), re.I)]
    if len(bullets) != 1:
        raise ValueError('JEC explicit headline CPI-U identity required')
    annual = re.findall(r'(?:(increased|decreased) )?([+-]?\d+\.\d)% y/y\.', bullets[0])
    if len(annual) != 1:
        raise ValueError('JEC annual target ambiguous')
    direction, literal = annual[0]
    return signed_rate(direction or 'increased', literal)


def prove_exception(route, snapshot, day, month, current_value, release_snapshot):
    if route in ('card', 'card_later_reissue'):
        return card_rate(snapshot, day, month)
    if route == 'jec':
        return jec_rate(snapshot, day)
    if route == 'original_text':
        text = normal(' '.join(rendered_lines(snapshot, pdf=True).values()))
        attestation = 'Data found elsewhere including the text version of the news release are correct as originally published.'
        literal_day = f'{MONTHS[date.fromisoformat(day).month-1]} {date.fromisoformat(day).day}, {day[:4]}'
        if attestation not in text or literal_day not in text:
            raise ValueError('Explicit original-text attestation required')
        return current_value
    if route == 'corrected_quote':
        text = normal(' '.join(rendered_lines(release_snapshot).values()))
        # Bound to the note, not a later ordinary annual sentence.
        note = re.search(r'\(NOTE:.*?\)', text)
        if note is None or 'reissued' not in note.group():
            raise ValueError('Corrected same-day note required')
        literal_day = f'{MONTHS[date.fromisoformat(day).month-1]} {date.fromisoformat(day).day}, {day[:4]}'
        if literal_day not in note.group():
            raise ValueError('Correction day differs from initial day')
        annual = re.findall(r'The all items index (rose|increased|decreased|declined|fell) (\d+\.\d) percent for the 12 months ending (\w+)', note.group())
        if len(annual) != 1 or annual[0][2] != MONTHS[int(month[5:])-1]:
            raise ValueError('Corrected annual quote identity mismatch')
        return signed_rate(annual[0][0], annual[0][1])
    raise ValueError('Unsupported exception proof route')


def build_ledger(candidates, snapshots, classifications, catalogue, cutoffs, proofs, *,
                 expected_counts=(108, 97, 99, 2065), later_reissues=None):
    """All-or-nothing proof candidate; returns readiness=False pending independent QA."""
    later_reissues = LATER_REISSUES if later_reissues is None else later_reissues
    total, selected_count, catalogue_count, midnight_count = expected_counts
    urls = [r['url'] for r in candidates]
    if len(urls) != total or len(set(urls)) != total or set(urls) != set(snapshots) or set(urls) != set(classifications):
        raise ValueError('ALL initial captures and notice classifications required')
    if len(catalogue) != catalogue_count or len({x['locator'] for x in catalogue}) != catalogue_count:
        raise ValueError('Complete unique catalogue scope classification required')
    if any(x.get('classification') not in CATALOGUE_CLASSES or not x.get('official_scope_text_numeric_rates_redacted') for x in catalogue):
        raise ValueError('Unknown catalogue scope blocks whole ledger')
    selected = [r for r in candidates if classifications[r['url']]['required']]
    selected.sort(key=lambda r: r['parsed']['initial_release_date'])
    if len(selected) != selected_count:
        raise ValueError('Required initial release count mismatch')
    months = [r['parsed']['reference_month'] for r in selected]
    if months != sorted(set(months)):
        raise ValueError('Selected reference months must be unique chronological')
    events, event_rows, release_rows = [], [], []
    seen_later = set()
    for candidate in candidates:
        url = candidate['url']; parsed = candidate['parsed']; cls = classifications[url]
        actual = release_date(url)
        if candidate.get('status') != 'parsed_pending_global_audit' or parsed['initial_release_date'] != actual.isoformat():
            raise ValueError('Successful dated metadata required for ALL captures')
        ref = date.fromisoformat(parsed['reference_month']+'-01')
        if ref >= actual.replace(day=1):
            raise ValueError('Reference month cannot follow actual publication')
        route = cls.get('route')
        if route not in ROUTES or type(cls.get('required')) is not bool:
            raise ValueError('Unknown release notice classification')
        if sha(snapshots[url]) != parsed['snapshot_string_sha256']:
            raise ValueError('Parsed snapshot hash mismatch')
        if not cls['required']:
            if route != 'outside_required':
                raise ValueError('Nonrequired initial release needs explicit relevance classification')
            release_rows.append({'url': url, 'route': route, 'required': False})
            continue
        day = parsed['initial_release_date']; month = parsed['reference_month']
        initial = date.fromisoformat(day)
        value = Decimal(parsed['headline_yoy_pct'])
        if not value.is_finite():
            raise ValueError('Finite parsed target required')
        independent = independent_nsa(snapshots[url], value, month)
        proof = proofs.get(day)
        if route == 'ordinary':
            if parsed['correction_literal_present']:
                raise ValueError('Correction literal cannot be ordinary positive proof')
            initial_value = value
        else:
            if route != 'corrected_quote' and proof is None:
                raise ValueError('Positive exceptional target evidence required')
            initial_value = prove_exception(route, proof['snapshot'] if proof else '', day, month,
                                            value, snapshots[url])
            if route != 'card_later_reissue' and not same_decimal(initial_value, value):
                raise ValueError('Positive day target disagrees with release target')
        dates_values = [(initial, initial_value, route)]
        if route == 'card_later_reissue':
            correction = cls.get('correction_day')
            if later_reissues.get(day) != correction:
                raise ValueError('Unexpected later correction day')
            correction_date = date.fromisoformat(correction)
            correction_literal = f'{MONTHS[correction_date.month-1]} {correction_date.day}, {correction_date.year}'
            note = re.search(r'\(NOTE:.*?\)', normal(' '.join(rendered_lines(snapshots[url]).values())))
            if note is None or not re.search(r'reissued (?:on )?'+re.escape(correction_literal), note.group()):
                raise ValueError('Later reissue note date missing')
            dates_values.append((date.fromisoformat(correction), value, 'later_reissue_current_target'))
            seen_later.add(day)
        elif day in later_reissues:
            raise ValueError('Required later reissue omitted')
        for event_day, payload, event_route in dates_values:
            identifier = month + '@' + event_day.isoformat()
            events.append(ReleaseEvent(month, initial, event_day, lambda v=payload: v,
                                       terminal_day_proven=True))
            event_rows.append({'event_id': identifier, 'reference_month': month,
                'initial_release_date': day, 'event_date': event_day.isoformat(),
                'available_at': admissible_at(event_day).isoformat(), 'headline_yoy_pct': str(payload),
                'proof_route': event_route, 'source_url': url,
                'snapshot_string_sha256': parsed['snapshot_string_sha256'],
                'positive_proof_source': proof.get('source') if proof else url,
                'positive_proof_transport': proof.get('transport') if proof else None,
                'positive_proof_string_sha256': sha(proof['snapshot']) if proof else None,
                'independent_verification': independent, 'terminal_day_proven': True})
        release_rows.append({'url': url, 'route': route, 'required': True,
                             'reference_month': month, 'initial_release_date': day})
    if seen_later != set(later_reissues):
        raise ValueError('ALL later correction events required')
    if len(cutoffs) != midnight_count or len({r['session'] for r in cutoffs}) != midnight_count:
        raise ValueError('ALL unique midnight joins required')
    joins = []
    for row in cutoffs:
        cut = datetime.fromisoformat(row['cutoff'])
        if cut.tzinfo is None or cut.astimezone(NY).year >= 2025:
            raise ValueError('Aware pre2025 midnight required')
        resolved = resolve_headline(events, cut, global_audit_passed=True)
        # Metadata-only initial graph must agree; a late old-month correction cannot regress it.
        if resolved['initial_release_date'].isoformat() != row['initial_release_date']:
            raise ValueError('Version resolution differs from fixed initial relevance graph')
        joins.append({'session': row['session'], 'cutoff': cut.astimezone(NY).isoformat(),
            'reference_month': resolved['reference_month'],
            'event_id': resolved['reference_month']+'@'+resolved['version_event_date'].isoformat(),
            'initial_release_date': resolved['initial_release_date'].isoformat(),
            'available_at': resolved['available_at'].isoformat(),
            'source_age_days': resolved['source_age_days']})
    if [j['cutoff'] for j in joins] != sorted(j['cutoff'] for j in joins):
        raise ValueError('Chronological midnight joins required')
    if {j['initial_release_date'] for j in joins} != {r['parsed']['initial_release_date'] for r in selected}:
        raise ValueError('Every selected initial release must be used by fixed midnight graph')
    manifest = {'schema': 'CPI_VERSION_LEDGER_PROOF_V51', 'global_audit_passed': False,
        'readiness': False, 'independent_qa_required': True,
        'evidence_level': 'conditional_R1_historical_dated_content_assumption',
        'counts': {'initial_captures': total, 'selected_initial_releases': selected_count,
                   'events': len(event_rows), 'catalogue_classifications': catalogue_count,
                   'midnight_joins': len(joins)},
        'release_proof_routes': release_rows, 'features_built': 0, 'fits': 0, 'scores': 0,
        'historical_receipts_certified': False, 'publisher_html_bytes_certified': False}
    return {'schema': 'CPI_VERSION_LEDGER_PRIVATE_V51', 'events': event_rows,
            'midnight_joins': joins, 'readiness': False}, manifest
