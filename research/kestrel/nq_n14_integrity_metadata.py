"""Time/schema/footer/manifest inventory only; no raw market row-group reads."""
import json
import re
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n01 as core

OUT=core.ROOT/'research/kestrel/nq_n14_validation_20261126'

def main():
    raw=Path('C:/Users/John/Documents/NQ.parquet');p=pq.ParquetFile(raw);idx=p.schema.names.index('ts_event');fence=pd.Timestamp('2025-01-01',tz='UTC');stats=[]
    for i in range(p.metadata.num_row_groups):
        s=p.metadata.row_group(i).column(idx).statistics
        if s is None or not s.has_min_max:raise ValueError('Missing timestamp footer statistics')
        lo=pd.Timestamp(s.min);hi=pd.Timestamp(s.max)
        stats.append(dict(group=i,start=str(lo),end=str(hi),kind='development' if hi<fence else 'boundary_unread' if lo<fence else 'designated_reserve'))
    fixtures=[]
    for path in sorted((core.ROOT/'research/kestrel').glob('*validation*.json')):
        text=path.read_text(encoding='utf8')
        # Extract string metadata only; do not JSON-decode OHLC/levels/references.
        names=list(re.finditer(r'"name"\s*:\s*"([^"\n]*)"',text));cases=[]
        for j,m in enumerate(names):
            if 'NQ' not in m.group(1):continue
            part=text[m.end():names[j+1].start() if j+1<len(names) else len(text)]
            date=re.search(r'"date"\s*:\s*"(\d{4}-\d{2}-\d{2})"',part)
            cases.append(dict(name=m.group(1),date=date.group(1) if date else None))
        if cases:fixtures.append(dict(path=str(path.relative_to(core.ROOT)),sha256=core.digest(path),cases=cases))
    access=[]
    paths=[core.ROOT/'research/kestrel/selective_s01_20261126/NQ_data_manifest.json',core.ROOT/'research/kestrel/selective_s02_20261126/NQ_data_manifest.json',core.ROOT/'research/kestrel/nq_n01_20261126/holdout_rollover_metadata.json']
    for path in paths:
        q=json.loads(path.read_text());access.append(dict(path=str(path.relative_to(core.ROOT)),sha256=core.digest(path),reported_NQ2025_rows_read=q.get('NQ_2025_plus_rows_read'),reported_test_opened=q.get('final_test_opened')))
    manifest=Path('D:/Projets/nq_globex_extreme_lab/data/manifests/databento_preholdout_v2.json');source=json.loads(manifest.read_text());rawsha=core.digest(raw)
    assert rawsha==source['source_sha256'] and core.digest(core.DATA)==source['cache_sha256']
    dates=sorted(set(c['date'] for x in fixtures for c in x['cases'] if c['date']))
    last=max(pd.Timestamp(s['end']) for s in stats)
    report=dict(status='independence_not_established_no_test_opening',source_sha256=rawsha,source_bytes=raw.stat().st_size,
        raw_rows_footer=p.metadata.num_rows,row_groups=p.metadata.num_row_groups,last_timestamp=str(last),
        entirely_development_groups=sum(s['kind']=='development' for s in stats),boundary_groups=[s for s in stats if s['kind']=='boundary_unread'],reserve_groups=sum(s['kind']=='designated_reserve' for s in stats),
        designated_reserve_start='2025-01-01T00:00:00Z',unread_boundary_groups=source['unread_boundary_row_groups'],
        known_fixture_dates=dates,fixture_dates_overlapping_this_raw_reserve=[d for d in dates if fence<=pd.Timestamp(d,tz='UTC')<=last],
        fixtures=fixtures,existing_manifest_access_claims=access,comprehensive_file_or_chat_access_log_found=False,
        reason='Bounded manifests assert fenced reads; footer/mtime/SHA cannot establish all prior user/chat/project access. Existing NQ2026 fixtures are known exposure even if outside the named raw reserve.',
        no_new_price_row_groups_decoded=True,no_raw_price_or_level_values_parsed=True,final_test_opened=False,
        prospective_status='prepare_only_not_started_no_current_source_or_receipt_adapter_established')
    core.save(OUT/'integrity_metadata.json',report)
    print(json.dumps({k:v for k,v in report.items() if k not in ['fixtures','existing_manifest_access_claims']},indent=2))

if __name__=='__main__':main()
