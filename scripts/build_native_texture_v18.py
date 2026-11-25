"""Stream only the hash-verified preholdout native cache; keep derived data local."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
import pyarrow.parquet as pq
from src.features.native_texture_v18 import native_texture,COLUMNS,LAG_SECONDS
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
SOURCE='data/processed/databento_primary_5s_2017_2024.parquet'
INPUT='data/processed/market_math_examples_v8.json'
OUTPUT='data/processed/native_texture_examples_v18.json'


def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def reconstruct(rows):
    native=json.loads((ROOT/'data/manifests/native_preholdout_v4.json').read_text())
    assert native['holdout_price_rows_read']==0 and native['holdout_start'].startswith('2025-01-01')
    assert str(native['cache']).replace('\\','/')==SOURCE
    assert sha(SOURCE)==native['cache_sha256']
    lookup={(p['session'],p['contract']):p for p in rows if p['mode']=='midnight'}
    output={};key=None;parts=[];seen=set();source_rows=0
    def flush(k,items):
        if k is None:return
        if k in seen:raise ValueError('Noncontiguous native session/contract')
        seen.add(k)
        if k in lookup:
            d=pd.concat(items,ignore_index=True)
            f,stamp=native_texture(d,lookup[k]);output[k]=(f,stamp)
    for batch in pq.ParquetFile(ROOT/SOURCE).iter_batches(batch_size=200000,use_threads=False):
        d=batch.to_pandas();source_rows+=len(d)
        assert d.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
        assert (d.session<'2025-01-01').all()
        for k,g in d.groupby(['session','contract'],sort=False):
            if key is not None and k!=key:flush(key,parts);parts=[]
            key=k;parts.append(g)
    flush(key,parts)
    availability=[]
    for p in rows:
        assert p['session']<'2025-01-01'
        f,stamp=output.get((p['session'],p['contract']),(dict.fromkeys(COLUMNS,np.nan),None)) if p['mode']=='midnight' else (dict.fromkeys(COLUMNS,np.nan),None)
        p['features'].update(f);p['native_texture_assumed_available_at']=stamp
        if stamp is not None:
            assert stamp<=pd.Timestamp(p['cutoff'])
            old=p.get('feature_source_latest');p['feature_source_latest']=max(pd.Timestamp(old),stamp) if old else stamp
        availability.append(dict(mode=p['mode'],session=p['session'],finite=sum(np.isfinite(v) for v in f.values())))
    return rows,dict(native_rows_streamed=source_rows,native_sessions_seen=len(seen),availability=availability)


def main():
    if (ROOT/OUTPUT).exists() and '--resume-verified-manifest' not in sys.argv:raise FileExistsError('Immutable feature snapshots')
    if '--resume-verified-manifest' in sys.argv and (ROOT/'data/manifests/native_texture_features_v18.json').exists():raise FileExistsError('Manifest already exists')
    rows=json.loads((ROOT/INPUT).read_text());rows,meta=reconstruct(rows)
    if (ROOT/OUTPUT).exists():
        assert json.loads((ROOT/OUTPUT).read_text())==json_safe(rows),'Immutable cache differs'
    else:(ROOT/OUTPUT).write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/market_math_feature_groups_v8.json').read_text());groups['native_texture']=COLUMNS
    gf='configs/native_texture_feature_groups_v18.json';(ROOT/gf).write_text(json.dumps(groups,indent=2)+'\n')
    parent='data/manifests/market_math_features_v8.json';native='data/manifests/native_preholdout_v4.json'
    manifest=dict(input=INPUT,input_sha256=sha(INPUT),output=OUTPUT,output_sha256=sha(OUTPUT),
        parent_feature_manifest=parent,parent_manifest_sha256=sha(parent),native_source=SOURCE,native_sha256=sha(SOURCE),
        native_manifest=native,native_manifest_sha256=sha(native),feature_groups=gf,feature_groups_sha256=sha(gf),
        new_columns=COLUMNS,rows=len(rows),holdout_price_rows_read=0,assumed_lag_seconds=LAG_SECONDS,
        receive_time_certified=False,native_rows_streamed=meta['native_rows_streamed'],native_sessions_seen=meta['native_sessions_seen'],
        complete_midnight_rows=int(sum(a['mode']=='midnight' and a['finite']==32 for a in meta['availability'])),
        policy='OHLCV candle texture, not trade delta or book; 5s close plus assumed60s delay; adjacent returns only; no fill, no roll gaps')
    (ROOT/'data/manifests/native_texture_features_v18.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':main()
