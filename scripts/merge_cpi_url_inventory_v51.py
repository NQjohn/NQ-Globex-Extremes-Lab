"""Validate and merge official release URL metadata, without fetching bodies."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from scripts.collect_cpi_release_metadata_v51 import release_date

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ['data/manifests/cpi_release_url_inventory_2016_2019_v51.json',
          'data/manifests/cpi_release_url_inventory_2020_2024_v51.json']
OUTPUT = 'data/manifests/cpi_release_url_inventory_2016_2024_v51.json'
CONTRACT = 'docs/CPI_HEADLINE_PIT_SOURCE_CONTRACT_V51.md'


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def main():
    rows = []
    sources = []
    for name in INPUTS:
        document = json.loads((ROOT/name).read_text(encoding='utf-8'))
        entries = document.get('rows', document.get('records'))
        assert isinstance(entries, list)
        sources.append(dict(file=name, sha256=sha(name), records=len(entries)))
        for index, entry in enumerate(entries):
            url = entry['url']
            day = release_date(url)
            declared = entry.get('actual_release_date_from_filename', entry.get('release_date'))
            assert day.isoformat() == declared
            assert entry['release_body_fetched'] is False
            rows.append(dict(url=url, release_date_from_filename=declared,
                reference_month=None, source_inventory=name, source_record_index=index,
                body_fetched=False, printed_header_verified=False, daily_vintage_proven=False))
    rows.sort(key=lambda row: row['release_date_from_filename'])
    assert len(rows) == len({row['url'] for row in rows}) == 108
    months = Counter(row['release_date_from_filename'][:7] for row in rows)
    expected = {f'{year}-{month:02}' for year in range(2016, 2025) for month in range(1, 13)}
    assert set(months) == expected and set(months.values()) == {1}
    result = dict(version='cpi_release_url_inventory_2016_2024_v51', rows=rows,
        count=108, release_date_budget=['2016-01-01', '2024-12-31'],
        source_inventories=sources, contract=CONTRACT, contract_sha256=sha(CONTRACT),
        code='scripts/merge_cpi_url_inventory_v51.py', code_sha256=sha('scripts/merge_cpi_url_inventory_v51.py'),
        status='PENDING_BODY_AND_DAILY_VERSION_AUDIT', candidate_ready=False,
        caveat='Filename dates and search metadata do not prove printed dates, numerical values, correction history or daily vintages.',
        reference_months_inferred=False, bodies_fetched=0, headline_values_extracted=0,
        historical_masks_created=0, features_built=0, fits=0, predictive_scores=0,
        final_NQ_opened=False)
    data = (json.dumps(result, indent=2)+'\n').encode('utf-8')
    path = ROOT/OUTPUT
    if path.exists():
        assert path.read_bytes() == data, 'Immutable merged inventory differs'
    else:
        path.write_bytes(data)
    print(json.dumps(dict(count=108, first=rows[0]['release_date_from_filename'],
        last=rows[-1]['release_date_from_filename'], candidate_ready=False, sha256=sha(OUTPUT))))


if __name__ == '__main__':
    main()
