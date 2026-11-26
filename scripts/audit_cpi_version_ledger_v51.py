"""Independent documentary values and chronological joins; never NQ prices/scores."""
import hashlib
import json
import re
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo('America/New_York')


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def digest(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def normal(text):
    return re.sub(r'\s+', ' ', text).strip()


def signed(verb, token):
    value = Decimal(token)
    assert value.is_finite() and value >= 0
    return value.copy_negate() if verb.lower() in ('decreased', 'declined', 'fell') else value


def lines(text, pdf=False):
    pattern = r'^L(\d+)@P0: ?(.*)$' if pdf else r'^L(\d+): ?(.*)$'
    pairs = [(int(n), s) for n, s in re.findall(pattern, text, re.M)]
    assert pairs and len(dict(pairs)) == len(pairs)
    return dict(pairs)


def document(result, url):
    headers = list(re.finditer(r'^.*\(https://[^\n]+\)\s*$', result, re.M))
    indexes = [i for i, m in enumerate(headers) if '(' + url + ')' in m.group()]
    assert len(indexes) == 1
    i = indexes[0]
    return result[headers[i].start():headers[i+1].start() if i+1 < len(headers) else len(result)]


def resolve_metadata(events, cutoff):
    """Own metadata-only sweep; deliberately never touches a target payload."""
    within = {}
    for event in events:
        available = datetime.fromisoformat(event['available_at'])
        if available <= cutoff:
            month = event['reference_month']
            if month not in within or event['event_date'] > within[month]['event_date']:
                within[month] = event
    assert within
    return within[max(within)]


def main():
    ledger_path = 'data/processed/cpi_version_ledger_v51r1.json'
    proof_path = 'data/manifests/cpi_version_ledger_v51r1.json'
    proof = read(proof_path)
    assert proof['global_audit_passed'] is False and proof['independent_qa_required'] is True
    assert digest(ledger_path) == proof['private_ledger_sha256']
    approved = {v['path']: v['sha256'] for v in proof['frozen_inputs'].values()}
    approved.update({ledger_path: digest(ledger_path), proof_path: digest(proof_path)})
    for path, expected in {**approved, **proof['frozen_code_hashes']}.items():
        assert digest(path) == expected, path
    ledger = read(ledger_path)
    assert ledger['readiness'] is False
    capture = read(approved_path(proof, 'capture_manifest'))
    classes = read(approved_path(proof, 'classifications'))
    candidates = read(approved_path(proof, 'candidates'))['records']
    by_url = {r['url']: r['parsed'] for r in candidates}
    snapshots = {}
    for row in capture['records']:
        path = row['capture_file']
        assert digest(path) == row['wrapper_file_sha256']
        source = read(path)
        assert source['url'] == row['url']
        text = source['result']
        assert hashlib.sha256(text.encode()).hexdigest() == row['snapshot_string_sha256']
        visible = lines(text)
        assert list(visible) == list(range(len(visible)))
        snapshots[row['url']] = normal(' '.join(visible.values()))
        approved[path] = digest(path)
    positive = read(approved_path(proof, 'positive_corroboration_manifest'))
    combined = []
    for item in positive['captures']:
        assert digest(item['path']) == item['wrapper_sha256']
        result = read(item['path'])['result']
        assert hashlib.sha256(result.encode()).hexdigest() == item['decoded_string_sha256']
        combined.append(result)
        approved[item['path']] = digest(item['path'])
    expected_events = {}
    required = 0
    for url, classification in classes['releases'].items():
        if not classification['required']:
            assert classification['route'] == 'outside_required'
            continue
        required += 1
        parsed = by_url[url]
        actual = datetime.strptime(re.search(r'cpi_(\d{8})\.htm$', url).group(1), '%m%d%Y').date()
        assert parsed['printed_release_date'] == parsed['initial_release_date'] == actual.isoformat()
        text = snapshots[url]
        # Independently recover the explicit NSA population paragraph, not its opening prose.
        assert text.count('Not seasonally adjusted CPI measures') == 1
        tail = text.split('Not seasonally adjusted CPI measures', 1)[1]
        population = 'The Consumer Price Index for All Urban Consumers (CPI-U)'
        assert tail.lstrip().startswith(population)
        match = re.match(re.escape(population) + r' (increased|rose|decreased|declined|fell) (\d+\.\d) percent over the last 12 months to an index level of', tail.strip())
        assert match, url
        current = signed(*match.groups())
        assert current == Decimal(parsed['headline_yoy_pct']), url
        initial_value = current
        route = classification['route']
        day = actual.isoformat()
        if route in ('card', 'card_later_reissue', 'jec', 'original_text'):
            proof_url = classes['proof_sources'][day]['url']
            matches = [document(s, proof_url) for s in combined if '(' + proof_url + ')' in s]
            assert len(matches) == 1
            content = lines(matches[0], pdf=route != 'jec')
            month = date.fromisoformat(parsed['reference_month'] + '-01')
            if route in ('card', 'card_later_reissue'):
                assert actual.strftime('%B %d, %Y').replace(' 0', ' ') in normal(content[3])
                assert normal(content[1]) == month.strftime('%B %Y')
                assert normal(content[5]) == 'All urban consumers Wage earners & clerical workers'
                assert normal(content[18]) == 'U.S. City Average1'
                short = month.strftime('%b')
                assert normal(content[10]) == f'{short} {str(month.year-1)[2:]} to'
                assert normal(content[11]) == f'{short} {str(month.year)[2:]}'
                tokens = re.fullmatch(r'All items \(1982-84=100\)\s+(.+)', content[19]).group(1).split()
                assert len(tokens) == 6
                initial_value = Decimal(tokens[1])
            elif route == 'jec':
                date_line, target_line = (9, 20) if day == '2024-06-12' else (22, 33)
                assert actual.strftime('%B %d, %Y').replace(' 0', ' ') in normal(content[date_line])
                bullet = normal(content[target_line])
                assert bullet.startswith('* Headline CPI-U inflation ') and '% m/m and ' in bullet
                annual = re.search(r'(?:and |increased )([0-9]+\.[0-9])% y/y\.$', bullet)
                assert annual
                assert Decimal(annual.group(1)) == current
            else:
                attestation = normal(' '.join(content[n] for n in (5, 6, 7)))
                assert 'text version of the news release are correct as originally published.' in attestation
        elif route == 'corrected_quote':
            note = text.split('(NOTE:', 1)[1].split(')', 1)[0]
            assert actual.strftime('%B %d, %Y').replace(' 0', ' ') in note
            quoted = re.search(r'The all items index (rose|increased) (\d+\.\d) percent for the 12 months ending (\w+)', note)
            assert quoted and quoted.group(3) == date.fromisoformat(parsed['reference_month']+'-01').strftime('%B')
            assert signed(quoted.group(1), quoted.group(2)) == current
        else:
            assert route == 'ordinary' and not parsed['correction_literal_present']
        if route != 'card_later_reissue':
            assert initial_value == current
        key = parsed['reference_month'] + '@' + day
        expected_events[key] = (initial_value, day)
        if route == 'card_later_reissue':
            correction = classification['correction_day']
            literal = datetime.fromisoformat(correction).strftime('%B %d, %Y').replace(' 0', ' ')
            assert literal in text
            expected_events[parsed['reference_month'] + '@' + correction] = (current, day)
    events = ledger['events']
    assert required == 97 and len(events) == len(expected_events) == 99
    assert {e['event_id'] for e in events} == set(expected_events)
    for event in events:
        value, initial = expected_events[event['event_id']]
        assert Decimal(event['headline_yoy_pct']) == value
        assert event['initial_release_date'] == initial and event['terminal_day_proven'] is True
        day = date.fromisoformat(event['event_date'])
        assert datetime.fromisoformat(event['available_at']) == datetime.combine(day+timedelta(days=1), time(), NY)
    midnights = read(approved_path(proof, 'midnights'))['rows']
    assert len(midnights) == len(ledger['midnight_joins']) == 2065
    for original, saved in zip(midnights, ledger['midnight_joins']):
        cut = datetime.fromisoformat(original['cutoff']).astimezone(NY)
        assert cut.year < 2025 and cut.time() == time() and cut.date().isoformat() == original['session']
        chosen = resolve_metadata(events, cut)
        assert saved['session'] == original['session']
        assert saved['event_id'] == chosen['event_id']
        assert saved['reference_month'] == chosen['reference_month']
        assert saved['initial_release_date'] == chosen['initial_release_date'] == original['initial_release_date']
        assert saved['available_at'] == chosen['available_at']
        assert saved['source_age_days'] == (cut.date()-date.fromisoformat(chosen['initial_release_date'])).days
    parent = 'data/processed/market_math_examples_v8.json'
    approved[parent] = read('data/manifests/market_math_features_v8.json')['output_sha256']
    for path, expected in approved.items():
        assert digest(path) == expected
    report = dict(schema='CPI_VERSION_LEDGER_GLOBAL_VERIFICATION_V51', global_audit_passed=True,
        evidence_level='conditional_R1_historical_dated_content_assumption',
        counts=dict(initial_captures=108, selected_initial_releases=97, events=99, midnight_joins=2065),
        approved_artifact_sha256=approved, independent_metadata_resolution=True,
        independent_explicit_NSA_values_and_exception_routes=True,
        audit_code_sha256=digest('scripts/audit_cpi_version_ledger_v51.py'),
        limitations=['Historical dated-content assumption, not immutable bytes, receipt or08:30first print.',
                    'Official catalogue classifications and calendar keys share the frozen source review.',
                    'Only retained rendered prefixes and applicable catalogue/positive corroborations were available; no complete historical HTML certificate.',
                    'PDF column identity checked from complete one-page text; no usable visual screenshot.'],
        features_built=0, fits=0, scores=0, nq_2025_plus_price_rows_read=0)
    output = ROOT/'results/CPI_VERSION_LEDGER_V51_GLOBAL_VERIFICATION.json'
    assert not output.exists()
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'global_audit_passed': True, 'counts': report['counts'], 'evidence_level': report['evidence_level']}))


def approved_path(proof, role):
    return proof['frozen_inputs'][role]['path']


if __name__ == '__main__':
    main()
