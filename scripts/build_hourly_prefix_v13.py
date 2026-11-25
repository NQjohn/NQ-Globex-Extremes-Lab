"""Extend immutable pre-2025 snapshots; raw licensed bars stay local."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.features.hourly_prefix_v13 import hourly_prefix,COLUMNS
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]


def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    src='data/processed/market_math_examples_v8.json'
    dest='data/processed/hourly_prefix_examples_v13.json'
    if (ROOT/dest).exists():raise FileExistsError('Immutable snapshots')
    cache='data/processed/databento_5m_all_contracts_2017_2024.parquet'
    rows=json.loads((ROOT/src).read_text())
    bars=pd.read_parquet(ROOT/cache)
    assert bars.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    by_contract={c:g for c,g in bars.groupby('contract',sort=False)}
    availability=[]
    for p in rows:
        assert p['session']<'2025-01-01'
        f,stamp=hourly_prefix(by_contract.get(p['contract'],bars.iloc[:0]),p)
        p['features'].update(f)
        if stamp is not None:
            assert stamp<=pd.Timestamp(p['cutoff'])
            old=p.get('feature_source_latest')
            p['feature_source_latest']=max(pd.Timestamp(old),stamp) if old else stamp
        availability.append(sum(pd.notna(v) for v in f.values()))
    (ROOT/dest).write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/market_math_feature_groups_v8.json').read_text())
    groups['hourly_prefix']=COLUMNS
    (ROOT/'configs/hourly_prefix_feature_groups_v13.json').write_text(json.dumps(groups,indent=2)+'\n')
    manifest=dict(input=src,input_sha256=sha(src),output=dest,output_sha256=sha(dest),
        parent_feature_manifest='data/manifests/market_math_features_v8.json',
        parent_manifest_sha256=sha('data/manifests/market_math_features_v8.json'),
        bar_cache=cache,bar_cache_sha256=sha(cache),rows=len(rows),new_columns=COLUMNS,
        feature_groups='configs/hourly_prefix_feature_groups_v13.json',
        feature_groups_sha256=sha('configs/hourly_prefix_feature_groups_v13.json'),
        holdout_price_rows_read=0,midnight_complete_snapshots=sum(n==48 for n in availability),
        policy='Contract-specific closed 5m bars; available_at<=midnight; 12 unique expected bars per hour or missing; no cross-roll price differences')
    (ROOT/'data/manifests/hourly_prefix_features_v13.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':main()
