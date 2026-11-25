"""Build immutable pre2025 external caches and publication-fenced features."""
import copy,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.features.cross_asset_v25 import cross_asset_features,COLUMNS,SYMBOLS,LAG_SECONDS
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
INPUT='data/processed/market_math_examples_v8.json'
OUTPUT='data/processed/cross_asset_examples_v25.json'
MANIFEST='data/manifests/cross_asset_features_v25.json'
INVENTORY='data/manifests/cross_asset_inventory_v25.json'
PARENT='data/manifests/market_math_features_v8.json'
GROUPS='configs/cross_asset_feature_groups_v25.json'


def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def extract():
    inv=json.loads((ROOT/INVENTORY).read_text());records=[]
    for symbol in SYMBOLS:
        r=next(r for r in inv['records'] if r['symbol']==symbol and r.get('before_2025',0)>0)
        source=Path(r['path']);assert sha(source)==r['sha256']
        cache=f'data/processed/cross_{symbol.lower()}_m1_pre2025_v25.parquet';p=ROOT/cache
        if p.exists():raise FileExistsError('Immutable source cache already exists: '+cache)
        # Logical timestamp filtering and column projection before observations
        # reach Python. No NQ/NAS100 source is opened by this extractor.
        b=pd.read_parquet(source,columns=['open','high','low','close'],filters=[
            (r['timestamp_column'],'>=',pd.Timestamp('2017-01-01',tz='UTC')),
            (r['timestamp_column'],'<',pd.Timestamp('2025-01-01',tz='UTC'))])
        assert len(b)==r['between_2017_2024']
        assert b.index.tz is not None and str(b.index.tz)=='UTC'
        assert b.index.is_monotonic_increasing and not b.index.has_duplicates
        assert b.index.min()>=pd.Timestamp('2017-01-01T00:00Z') and b.index.max()<pd.Timestamp('2025-01-01T00:00Z')
        assert b.columns.tolist()==['open','high','low','close']
        b.to_parquet(p)
        records.append(dict(symbol=symbol,source=r['path'],source_sha256=r['sha256'],
            cache=cache,cache_sha256=sha(p),rows=len(b),minimum=str(b.index.min()),maximum=str(b.index.max())))
    return records


def reconstruct(original,caches):
    rows=copy.deepcopy(original);assets={}
    for r in caches:
        assert r['symbol'] in SYMBOLS and sha(ROOT/r['cache'])==r['cache_sha256']
        b=pd.read_parquet(ROOT/r['cache'])
        assert len(b)==r['rows'] and b.index.max()<pd.Timestamp('2025-01-01T00:00Z')
        assert b.columns.tolist()==['open','high','low','close']
        assets[r['symbol']]=b
    availability={s:dict(midnight_with_prefix=0,midnight_with_price_context=0,eligible_with_price_context=0) for s in SYMBOLS}
    for p in rows:
        assert p['session']<'2025-01-01'
        p['features'].update(dict.fromkeys(COLUMNS,np.nan));stamps=[]
        if p['mode']=='midnight':
            cut=pd.Timestamp(p['cutoff'])
            for symbol,b in assets.items():
                # Select by timestamp only; helper independently enforces lag.
                prefix=b.iloc[b.index.searchsorted(cut-pd.Timedelta(hours=6)):b.index.searchsorted(cut,side='right')]
                f,stamp=cross_asset_features(prefix,cut,symbol);p['features'].update(f)
                valid=np.isfinite(f[f'cross_{symbol.lower()}_return_360_bps'])
                availability[symbol]['midnight_with_prefix']+=int(stamp is not None)
                availability[symbol]['midnight_with_price_context']+=int(valid)
                availability[symbol]['eligible_with_price_context']+=int(valid and p['session']>='2019-01-01')
                if stamp is not None:stamps.append(stamp)
        p['cross_asset_assumed_available_at']=max(stamps) if stamps else None
        if stamps:
            old=p.get('feature_source_latest')
            p['feature_source_latest']=max([pd.Timestamp(old)]*bool(old)+stamps)
    return rows,availability


def main():
    for name in [OUTPUT,MANIFEST,GROUPS]:
        if (ROOT/name).exists():raise FileExistsError('Immutable feature output: '+name)
    parent=json.loads((ROOT/PARENT).read_text());assert sha(ROOT/INPUT)==parent['output_sha256']
    records=extract();rows,availability=reconstruct(json.loads((ROOT/INPUT).read_text()),records)
    (ROOT/OUTPUT).write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/market_math_feature_groups_v8.json').read_text());groups['cross_asset']=COLUMNS
    (ROOT/GROUPS).write_text(json.dumps(groups,indent=2)+'\n')
    fm=dict(input=INPUT,input_sha256=sha(ROOT/INPUT),output=OUTPUT,output_sha256=sha(ROOT/OUTPUT),
        parent_feature_manifest=PARENT,parent_manifest_sha256=sha(ROOT/PARENT),
        inventory=INVENTORY,inventory_sha256=sha(ROOT/INVENTORY),asset_caches=records,
        feature_groups=GROUPS,feature_groups_sha256=sha(ROOT/GROUPS),new_columns=COLUMNS,
        rows=len(rows),availability=availability,delivery_lag_seconds=LAG_SECONDS,
        historical_receipts_certified=False,spread_and_volume_excluded=True,
        holdout_price_rows_read=0,policy='M1 duration60s plus assumed delivery60s; no current labels; missing context retained')
    (ROOT/MANIFEST).write_text(json.dumps(fm,indent=2)+'\n')
    print(json.dumps(fm,indent=2))


if __name__=='__main__':main()
