"""Verify experiment artifacts, fences and every saved forecast's width cap."""
from pathlib import Path
import hashlib
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pyarrow.parquet as pq
from src.prediction.zones import width
from src.evaluation.metrics import evaluate

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    exp=sys.argv[1] if len(sys.argv)>1 else 'EXP-20261124-002'
    manifest=json.loads((ROOT/f'data/manifests/{exp}.json').read_text())
    source=json.loads((ROOT/'data/manifests/databento_preholdout_v2.json').read_text())
    raw=pq.ParquetFile(source['source'])
    col=raw.schema.names.index('ts_event')
    boundary=pd.Timestamp('2025-01-01T00:00:00Z')
    for group in source['selected_row_groups']:
        assert raw.metadata.row_group(group).column(col).statistics.max<boundary
    for group in source['unread_boundary_row_groups']:
        assert group not in source['selected_row_groups']
    assert source['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    assert digest(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet')==manifest['input_sha256']==source['cache_sha256']
    assert digest(ROOT/'configs/cme_nq_calendar_2017_2024_v2.csv')==manifest['calendar_sha256']
    results=json.loads((ROOT/f'results/{exp}.json').read_text())
    lookup={(r['mode'],r['model'],r['width_model']):r for r in results['results']}
    forecasts=0; rows_count=0
    for item in manifest['journals']:
        path=ROOT/item['file']
        assert digest(path)==item['sha256']
        rows=json.loads(path.read_text())
        wm=path.stem.split('_')[-2]
        mode='globex_open' if '_globex_open_' in path.name else 'midnight'
        expected_hour=18 if mode=='globex_open' else 0
        assert len(rows)==item['rows']==1551
        for r in rows:
            rows_count+=1
            assert '2019-01-01'<=r['session']<'2025-01-01'
            cutoff=pd.Timestamp(r['cutoff'])
            assert cutoff<boundary
            assert cutoff.tz_convert('America/New_York').hour==expected_hour
            if r.get('training_latest_end') is not None:
                assert pd.Timestamp(r['training_latest_end'])<=cutoff
            if r['hod_zone'] is None:
                assert r['lod_zone'] is None and r['reason']
                continue
            forecasts+=1
            cap=width(wm,r['anchor'])
            assert abs(cap-r['width_cap'])<1e-9
            for key in ['hod_zone','lod_zone']:
                lo,hi=r[key]
                assert 0<=hi-lo<=cap+1e-9
                assert lo*4==round(lo*4) and hi*4==round(hi*4)
        model=next(m for m in results['config']['models'] if f'_{m}_' in path.name)
        actual=evaluate(rows); expected=lookup[(mode,model,wm)]['metrics']
        for key in ['sessions','valid_predictions','missing_predictions','unscorable_targets','fully_successful','joint_accuracy','hod_accuracy','lod_accuracy']:
            assert actual[key]==expected[key],(key,actual[key],expected[key])
    print(json.dumps(dict(journals=len(manifest['journals']),rows_verified=rows_count,forecasts_verified=forecasts,
        holdout_price_rows_read=0,width_cap_violations=0,tick_violations=0,metric_recomputation='passed',hash_checks='passed'),indent=2))


if __name__=='__main__':
    main()
