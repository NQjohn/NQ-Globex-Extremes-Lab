"""Sequential minute features; all current labels read only after prefix construction."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as old
from . import nq_i05_cache as cache
from . import nq_i04_build as minute26
from . import nq_n01 as core
from .nq_i01_policy import hour_normalizers
from .nq_i05_features import build_candidates

OUT=cache.OUT;PRIVATE=cache.PRIVATE
PROTOCOL=cache.PROTOCOL


def register():
    assert json.loads((cache.OUT/'cache_audit.json').read_text())['status'].startswith('PASS')
    paths=[Path(__file__),Path(__file__).with_name('nq_i05_features.py'),Path(__file__).with_name('test_nq_i05_features.py'),PROTOCOL,core.ROOT/'docs/NQ_I05_EXECUTION_CLARIFICATIONS.md',cache.CACHE,cache.OUT/'cache_freeze.json',cache.OUT/'cache_manifest.json',cache.OUT/'cache_audit.json',minute26.CACHE,minute26.OUT/'source_audit.json',old.PRIVATE/'development_events.json',old.PRIVATE/'events2026.json',old.source.base26.CAL]
    core.save(OUT/'source_freeze.json',dict(status='before_minute_feature_build_no_fit',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},no_current_labels_in_feature_interface=True))


def verify():
    old.verify()
    for p,h in json.loads((OUT/'source_freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def build():
    verify();all_days=json.loads((old.PRIVATE/'development_events.json').read_text())+json.loads((old.PRIVATE/'events2026.json').read_text());assert [d['day'] for d in all_days]==sorted(set(d['day'] for d in all_days))
    df=pd.concat([pd.read_parquet(cache.CACHE),pd.read_parquet(minute26.CACHE)],ignore_index=True);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at)
    grouped={cid:z.set_index('t') for cid,z in df.groupby('instrument_id',sort=False)};del df
    cal=pd.read_csv(old.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendars={d:z for d,z in cal.groupby('session',sort=True)}
    ranges=[];volumes=[];days=[];normalizers=[];coverage=[]
    for d in all_days:
        if d['day']<'2020-01-01':
            if d['target_known']:ranges.append(dict(day=d['day'],end=d['end'],value=d['target'][0]-d['target'][1]))
            continue
        z=calendars[d['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);start=float(z.s.min());end=float(z.e.max())
        b=grouped.get(d['contract']);b=b.reindex(expected) if b is not None else pd.DataFrame(index=expected,columns=['open','high','low','close','volume','av']);assert not b.index.duplicated().any()
        v=np.column_stack([expected,b[['open','high','low','close','volume','av']].to_numpy(dtype=float)])
        past=ranges[-20:];assert all(h['end']<start for h in past);scale=float(np.median([h['value'] for h in past])) if len(past)>=20 else None
        norm,counts=hour_normalizers(volumes,start)
        rows,first,clock,quality=build_candidates(v,expected,start,end,scale,norm)
        normalizers.append(dict(day=d['day'],D20=scale,D20_source_days=[h['day'] for h in past],D20_max_end=max((h['end'] for h in past),default=None),volume_source_days=[h['day'] for h in volumes[-20:]],volume_max_end=max((h['end'] for h in volumes[-20:]),default=None),hour_values=norm,hour_counts=counts))
        # Labels and full-session quality are deliberately attached only after all prefix candidates.
        known=d['target_known'];valid=np.isfinite(v).all(axis=1)&(v[:,6]==expected+60)&(v[:,5]>=0)&(v[:,2]>=np.maximum(v[:,1],v[:,4]))&(v[:,3]<=np.minimum(v[:,1],v[:,4]))&(v[:,2]>=v[:,3]);complete=bool(valid.all());first1=None
        if known and complete:
            target=[float(v[:,2].max()),float(v[:,3].min())];f=[float(expected[np.flatnonzero(v[:,2]==target[0])[0]]),float(expected[np.flatnonzero(v[:,3]==target[1])[0]])]
            if np.array_equal(target,d['target']) and np.array_equal(np.floor(np.asarray(f)/300)*300,d['first']):first1=f
        for r in rows:r['y']=int(abs(r['center']-d['target'][0 if r['side']=='H' else 1])<=20+1e-8) if known else None
        days.append(dict(day=d['day'],start=start,end=end,contract=d['contract'],target_known=known,target=d['target'],first=d['first'],first1m=first1,candidates=rows,first_candidate=first,clock12=clock))
        coverage.append(dict(day=d['day'],full_minute_grid_complete=complete,target_known5m=known,first1m_certifiable=first1 is not None,candidates=len(rows),features_missing=sum(r['features'] is None for r in rows),**quality))
        if known:
            ranges.append(dict(day=d['day'],end=end,value=d['target'][0]-d['target'][1]))
            if complete:
                hours=pd.to_datetime(expected,unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy();volumes.append(dict(day=d['day'],end=end,volumes={int(h):float(np.median(v[hours==h,5])) for h in np.unique(hours)}))
        if len(days)%200==0:print('I05 feature sessions',len(days),d['day'],flush=True)
    dev=[d for d in days if d['day']<'2026-01-01'];ev=[d for d in days if d['day']>='2026-01-01'];assert len(ev)==155
    core.save(PRIVATE/'development_events.json',dev);core.save(PRIVATE/'events2026.json',ev);core.save(PRIVATE/'normalizers.json',normalizers);core.save(OUT/'source_coverage.json',coverage)
    manifest=dict(status='minute_features_only_no_fit',development_days=len(dev),days2026=len(ev),candidates_development=sum(len(d['candidates']) for d in dev),candidates2026=sum(len(d['candidates']) for d in ev),development_sha256=core.digest(PRIVATE/'development_events.json'),events2026_sha256=core.digest(PRIVATE/'events2026.json'),normalizers_sha256=core.digest(PRIVATE/'normalizers.json'),source_freeze_sha256=core.digest(OUT/'source_freeze.json'))
    core.save(OUT/'source_manifest.json',manifest);print(manifest,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','build']);a=p.parse_args();globals()[a.action]()
