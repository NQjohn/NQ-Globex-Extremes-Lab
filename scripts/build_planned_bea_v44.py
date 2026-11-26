"""Build private immutable planned-BEA feature cache after parent protocol freeze."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.features.planned_bea_v44 import COLUMNS, augment_rows

ROOT = Path(__file__).resolve().parents[1]
INPUT = 'data/processed/market_math_examples_v8.json'
PARENT = 'data/manifests/market_math_features_v8.json'
CONFIG = 'configs/planned_bea_schedules_v44.json'
OUTPUT = 'data/processed/planned_bea_examples_v44.json'
GROUPS = 'configs/planned_bea_feature_groups_v44.json'
MANIFEST = 'data/manifests/planned_bea_features_v44.json'
EVIDENCE = 'data/manifests/omb_publication_evidence_v16.json'
SOURCE_MANIFEST = 'data/manifests/public_omb_v16.json'
PROTOCOL = 'docs/PLANNED_BEA_V44_PROTOCOL.md'
CODE_FILES = ['scripts/build_planned_bea_v44.py', 'src/features/planned_bea_v44.py']


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def immutable_json(name, value):
    raw = (json.dumps(value, indent=2, allow_nan=False)+'\n').encode('utf-8')
    path = ROOT/name
    if path.exists():
        assert path.read_bytes() == raw, ('Immutable rebuild differs', name)
    else:
        path.write_bytes(raw)


def main():
    parent = read(PARENT)
    assert sha(INPUT) == parent['output_sha256'] == '0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    config = read(CONFIG)
    evidence = {str(v['year']): v for v in read(EVIDENCE)['sources']}
    sources = {str(v['year']): v for v in read(SOURCE_MANIFEST)['sources']}
    source_hashes = {}
    for year, cfg in config['years'].items():
        assert cfg['conservative_known_at'] == evidence[year]['conservative_known_at']
        name = cfg['source_file']
        assert sha(name) == cfg['source_sha256'] == sources[year]['sha256']
        source_hashes[name] = sha(name)
    rows = read(INPUT)
    assert len(rows) == 4130
    output = augment_rows(rows, config)
    assert all(sum(r['mode'] == mode for r in output) == 2065 for mode in ['midnight', 'globex_open'])
    groups = read('configs/market_math_feature_groups_v8.json')
    groups['planned_bea'] = COLUMNS
    immutable_json(OUTPUT, output)
    immutable_json(GROUPS, groups)
    counts = {mode: {'rows': sum(r['mode'] == mode for r in output),
        'known_rows': sum(r['mode'] == mode and r['features']['planned_bea_known'] == 1 for r in output)}
        for mode in ['globex_open', 'midnight']}
    manifest = dict(input=INPUT, input_sha256=sha(INPUT), output=OUTPUT, output_sha256=sha(OUTPUT),
        parent_feature_manifest=PARENT, parent_manifest_sha256=sha(PARENT),
        calendar_config=CONFIG, calendar_sha256=sha(CONFIG),
        evidence_manifest=EVIDENCE, evidence_sha256=sha(EVIDENCE),
        source_manifest=SOURCE_MANIFEST, source_manifest_sha256=sha(SOURCE_MANIFEST),
        source_files_sha256=source_hashes,
        feature_groups=GROUPS, feature_groups_sha256=sha(GROUPS),
        parent_feature_groups='configs/market_math_feature_groups_v8.json',
        parent_feature_groups_sha256=sha('configs/market_math_feature_groups_v8.json'),
        code_files_sha256={name: sha(name) for name in CODE_FILES},
        protocol=PROTOCOL, protocol_sha256=sha(PROTOCOL), new_columns=COLUMNS,
        rows=len(output), known_rows=sum(r['features']['planned_bea_known'] == 1 for r in output),
        counts_by_mode=counts, date_facts=72, holdout_price_rows_read=0,
        legacy_rows_and_values_preserved=True, exact_historical_pdf_bytes_certified=False,
        policy='Initial announced OMB plans only; no realized rescheduling, values, surprise or release times; within-year gaps capped31; known-at before dates')
    immutable_json(MANIFEST, manifest)
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
