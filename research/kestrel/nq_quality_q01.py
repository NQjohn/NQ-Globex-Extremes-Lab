"""Retrospective conservative label quarantine; never a predictive feature."""
import json
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
from . import nq_n01 as core

DEGRADED=('2017-11-13','2019-01-15','2019-02-22','2019-03-13','2019-03-26',
          '2020-02-27','2020-02-28','2020-06-30','2020-07-01')

def intersecting_dates(start,end):
    start=pd.Timestamp(start);end=pd.Timestamp(end)
    assert start.tzinfo is not None and end.tzinfo is not None and start<end
    return [d for d in DEGRADED if start<pd.Timestamp(d,tz='UTC')+pd.Timedelta(days=1)
            and end>pd.Timestamp(d,tz='UTC')]

def audit():
    cal=pd.read_csv(core.CAL)
    old=json.loads((core.OUT/'data_audit.json').read_text())
    lookup={r['day']:r for r in old['sessions']};rows=[]
    for day,g in cal.groupby('session',sort=True):
        dates=intersecting_dates(pd.to_datetime(g.start,utc=True).min(),pd.to_datetime(g.end,utc=True).max())
        if dates:rows.append(dict(day=day,utc_degraded_dates=dates,previous_target_known=lookup[day]['target_known']))
    manifest=Path('D:/Projets/nq_globex_extreme_lab/data/manifests/databento_preholdout_v2.json')
    source=json.loads(manifest.read_text());sha=core.digest(core.DATA)
    assert sha==source['cache_sha256']==old['price_sha256']
    p=pq.ParquetFile(core.DATA)
    out=dict(policy='Q01_conservative_UTC_capture_quarantine',status='uncertainty_not_proven_OHLCV_corruption',
        sessions=rows,affected_sessions=len(rows),newly_unknown=sum(r['previous_target_known'] for r in rows),
        eligible_sessions=old['eligible_sessions'],old_known_targets=old['known_targets'],
        revised_known_targets=old['known_targets']-sum(r['previous_target_known'] for r in rows),
        cache_sha256=sha,manifest_sha256=core.digest(manifest),schema=str(p.schema_arrow),
        metadata_keys=[k.decode() for k in p.metadata.metadata],
        correction_certificate_found_in_inspected_metadata=False,capture_identifier_found_in_inspected_metadata=False,
        provenance='Local OHLCV1s aggregated to5m; exact bytes linked by manifest SHA, no vendor correction version linked',
        holdout_price_rows_read=0,old_modules_changed=False,
        source_url='https://issues.databento.com/b/6vrl98vl/feature-ideas/glbxmdp3-degraded-dates-prior-to-2024-12-09-can-have-stuck-orders')
    core.save(core.ROOT/'research/kestrel/nq_q01_20261126/audit.json',out)
    print(json.dumps({k:v for k,v in out.items() if k not in ['schema','metadata_keys']},indent=2))

if __name__=='__main__':audit()
