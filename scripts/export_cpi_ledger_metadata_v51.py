"""Export publication keys and pre-score documentary routes, never CPI values."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def main():
    paths = ['data/processed/market_math_examples_v8.json',
             'data/manifests/cpi_release_url_inventory_2016_2024_v51.json',
             'results/CPI_REQUIRED_MIDNIGHTS_INITIAL_METADATA_V51.json',
             'data/manifests/cpi_errata_catalog_review_v51.json']
    source = [json.loads((ROOT / p).read_text(encoding='utf-8')) for p in paths]
    bindings = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    spans = source[2]['initial_release_relevance']
    required = {r['url'] for r in spans if r['selected_midnights'] > 0}
    assert len(required) == 97
    rows = []
    for row in source[0]:
        if row['mode'] != 'midnight':
            continue
        cut = datetime.fromisoformat(row['cutoff']).astimezone(ZoneInfo('America/New_York'))
        assert cut.year < 2025 and row['session'] == cut.date().isoformat()
        candidates = [r for r in spans if r['first_selected'] is not None
                      and datetime.fromisoformat(r['first_selected']) <= cut
                      <= datetime.fromisoformat(r['last_selected'])]
        assert len(candidates) == 1
        rows.append(dict(session=row['session'], cutoff=cut.isoformat(),
                         initial_release_date=candidates[0]['initial_release_date']))
    assert len(rows) == len({r['session'] for r in rows}) == 2065
    exceptions = {
        '2019-02-13': ('card', None), '2020-07-14': ('card', None),
        '2021-01-13': ('card_later_reissue', '2021-01-19'),
        '2021-02-10': ('card_later_reissue', '2021-02-11'),
        '2021-12-10': ('corrected_quote', None), '2022-02-10': ('original_text', None),
        '2024-06-12': ('jec', None), '2024-07-11': ('jec', None),
    }
    releases = {}
    for r in source[1]['rows']:
        url, day = r['url'], r['release_date_from_filename']
        route, correction = exceptions.get(day, ('ordinary', None))
        releases[url] = dict(required=url in required, route=route if url in required else 'outside_required')
        if correction:
            releases[url]['correction_day'] = correction
    cards = {r['release_day']: r['url'] for r in source[3]['positive_day_corroborations']}
    proof = {day: {'url': url} for day, url in cards.items()}
    proof.update({
        '2021-12-10': {'url': 'https://www.bls.gov/news.release/archives/cpi_12102021.htm'},
        '2022-02-10': {'url': 'https://www.bls.gov/news.release/archives/cpi_02102022.pdf'},
        '2024-06-12': {'url': 'https://www.jec.senate.gov/public/index.cfm/republicans/2024/6/vice-chairman-schweikert-on-may-inflation-report'},
        '2024-07-11': {'url': 'https://www.jec.senate.gov/public/index.cfm/republicans/newsroom?id=551348B3-3A30-4E1E-9210-37441D44627E'},
    })
    outputs = {
        'data/manifests/cpi_required_midnights_v51.json': dict(schema='CPI_REQUIRED_MIDNIGHT_KEYS_V51',
            source_sha256=bindings, rows=rows, readiness=False, values_included=False),
        'data/manifests/cpi_release_proof_routes_v51.json': dict(schema='CPI_PRE_SCORE_DOCUMENTARY_ROUTES_V51',
            source_sha256=bindings, releases=releases, proof_sources=proof, readiness=False,
            note='Review routes only, not target/version proof; no model availability mask or numeric feature.'),
    }
    for name, value in outputs.items():
        raw = json.dumps(value, indent=2) + '\n'
        p = ROOT / name
        if p.exists():
            assert p.read_text(encoding='utf-8') == raw, 'Immutable metadata export differs'
        else:
            p.write_text(raw, encoding='utf-8')
    print(json.dumps({'midnights': len(rows), 'required_releases': len(required),
                      'retained_releases': len(releases), 'ready': False}))


if __name__ == '__main__':
    main()
