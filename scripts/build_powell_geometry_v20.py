"""Build closed-bar Powell-port geometry from the same pre2025 cache as v8."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from src.features.powell_geometry_v20 import powell_geometry,COLUMNS
from src.data.cme_calendar import build_calendar
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
INPUT='data/processed/market_math_examples_v8.json'
OUTPUT='data/processed/powell_geometry_examples_v20.json'
BARS='data/processed/databento_5m_all_contracts_2017_2024.parquet'
PORT='src/features/nahom.py'


def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def reconstruct(rows):
    parent=json.loads((ROOT/'data/manifests/market_math_features_v8.json').read_text())
    assert sha(BARS)==parent['bar_cache_sha256'] and parent['holdout_price_rows_read']==0
    before=sha(PORT);bars=pd.read_parquet(ROOT/BARS)
    assert bars.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    cal=build_calendar();cal=cal[cal.is_open].set_index('session')
    wall=bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    sid=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    minutes=wall.dt.hour*60+wall.dt.minute
    mask=(bars.timestamp>=sid.map(cal.start))&(bars.available_at<=sid.map(cal.end))\
        &~((sid<'2021-06-28')&(minutes>=975)&(minutes<990))
    by_contract={c:g.sort_values('timestamp') for c,g in bars[mask].groupby('contract',sort=False)}
    complete=0
    for p in rows:
        assert p['session']<'2025-01-01'
        f,stamp=powell_geometry(by_contract.get(p['contract'],bars.iloc[:0]),p)
        p['features'].update(f);p['powell_geometry_available_at']=stamp
        if stamp is not None:
            assert stamp<=pd.Timestamp(p['cutoff'])
            old=p.get('feature_source_latest');p['feature_source_latest']=max(pd.Timestamp(old),stamp) if old else stamp
            complete+=int(sum(np.isfinite(v) for v in f.values())>=10)
    assert sha(PORT)==before,'Reference port changed during reconstruction'
    return rows,dict(bar_rows=len(bars),filtered_bar_rows=int(mask.sum()),source_port_sha256=before,rows_with_observed_counts=complete)


def main():
    if (ROOT/OUTPUT).exists():raise FileExistsError('Immutable feature snapshots')
    rows=json.loads((ROOT/INPUT).read_text());rows,meta=reconstruct(rows)
    (ROOT/OUTPUT).write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/market_math_feature_groups_v8.json').read_text());groups['powell_geometry']=COLUMNS
    gf='configs/powell_geometry_feature_groups_v20.json';(ROOT/gf).write_text(json.dumps(groups,indent=2)+'\n')
    parent='data/manifests/market_math_features_v8.json'
    fm=dict(input=INPUT,input_sha256=sha(INPUT),output=OUTPUT,output_sha256=sha(OUTPUT),
        parent_feature_manifest=parent,parent_manifest_sha256=sha(parent),bar_cache=BARS,bar_cache_sha256=sha(BARS),
        feature_groups=gf,feature_groups_sha256=sha(gf),source_port=PORT,source_port_sha256=meta['source_port_sha256'],
        personal_pine_blob='1cd665dc79dde1de72b48ef0347339e095d3081a',original_fidelity_certified=False,
        new_columns=COLUMNS,rows=len(rows),holdout_price_rows_read=0,**{k:v for k,v in meta.items() if k!='source_port_sha256'},
        policy='Closed same-contract 5m bars only; contiguous2/3bar patterns; far-edge traversals computed only through cutoff; no resting-order claim')
    (ROOT/'data/manifests/powell_geometry_features_v20.json').write_text(json.dumps(fm,indent=2)+'\n')
    print(json.dumps(fm,indent=2))


if __name__=='__main__':main()
