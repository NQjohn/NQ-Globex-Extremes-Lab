"""Metadata-only initial-release relevance graph; never certifies target versions."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo('America/New_York')


def main():
    sources = ['data/processed/market_math_examples_v8.json',
               'data/manifests/cpi_release_url_inventory_2016_2024_v51.json',
               'docs/CPI_HEADLINE_PIT_SOURCE_CONTRACT_V51.md']
    rows = json.loads((ROOT / sources[0]).read_text(encoding='utf-8'))
    inventory = json.loads((ROOT / sources[1]).read_text(encoding='utf-8'))
    events = []
    for item in inventory['rows']:
        day = date.fromisoformat(item['release_date_from_filename'])
        assert date(2016, 1, 1) <= day <= date(2024, 12, 31)
        events.append((datetime.combine(day + timedelta(days=1), time(), NY), day, item['url']))
    events.sort()
    assert len(events) == 108 and len({e[1] for e in events}) == 108
    selected = Counter()
    first, last = {}, {}
    publications = []
    for row in rows:
        if row['mode'] != 'midnight':
            continue
        cut = datetime.fromisoformat(row['cutoff']).astimezone(NY)
        assert date(2017, 1, 1) <= cut.date() <= date(2024, 12, 31)
        assert cut.time() == time()
        admissible = [e for e in events if e[0] <= cut]
        assert admissible
        _, day, url = admissible[-1]
        selected[url] += 1
        first.setdefault(url, cut.isoformat())
        last[url] = cut.isoformat()
        publications.append({'session': row['session'], 'cutoff': cut.isoformat(),
                             'initial_release_date': day.isoformat(), 'url': url})
    assert len(publications) == 2065
    assert len({r['session'] for r in publications}) == 2065
    assert [r['cutoff'] for r in publications] == sorted(r['cutoff'] for r in publications)
    result = {
        'schema': 'CPI_REQUIRED_MIDNIGHTS_INITIAL_METADATA_V51',
        'source_sha256': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
        'midnights': len(publications), 'first': publications[0], 'last': publications[-1],
        'initial_release_relevance': [
            {'url': url, 'initial_release_date': day.isoformat(),
             'selected_midnights': selected[url], 'first_selected': first.get(url),
             'last_selected': last.get(url)} for _, day, url in events],
        'selection': 'Latest admissible initial monthly RELEASE DATE metadata, not target values or version certification',
        'limitations': [
            'Parsed reference-month monotonicity and corrections must be audited separately.',
            'A later correction within a required reference month needs intervening target proof.',
            'No numerical CPI payload, price feature, label or score is consulted by this audit.',
            'This relevance graph is not a predictor availability mask; all 2065 research midnights remain.',
            'Historical dated-document assumption and whole-candidate readiness gate remain unchanged.'],
        'readiness': False, 'all_midnight_versions_proven': False,
        'numeric_cpi_values_extracted': 0, 'features_built': 0, 'fits': 0,
        'nq_2025_plus_rows_read': 0,
    }
    destination = ROOT / 'results/CPI_REQUIRED_MIDNIGHTS_INITIAL_METADATA_V51.json'
    destination.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'midnights': len(publications), 'selected_initial_releases': len(selected),
                      'first_initial_release': publications[0]['initial_release_date'],
                      'readiness': False}))


if __name__ == '__main__':
    main()
