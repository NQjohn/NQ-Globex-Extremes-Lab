"""Sequential event snapshots; labels attached only after each session closes."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14_2026 as base26
from .nq_n14_2026_cases import cases
from .nq_c03_source import ReferenceIndex
from .nq_c03_events import EventBook
from .nq_i01_policy import hour_normalizers
from .nq_i02_features import candidate

OUT=core.ROOT/'research/kestrel/nq_i02_2026';PRIVATE=core.ROOT/'data/databento/nq_i02_2026'
PROTOCOL=core.ROOT/'docs/NQ_I02_TEMPORAL_SELECTION_PROPOSAL.md'


def register():
    base26.verify();paths=[Path(__file__),Path(__file__).with_name('nq_i02_features.py'),Path(__file__).with_name('test_nq_i02_features.py'),Path(__file__).with_name('nq_c03_source.py'),Path(__file__).with_name('nq_c03_events.py'),Path(__file__).with_name('nq_i01_policy.py'),PROTOCOL,core.DATA,base26.NEW,base26.CAL,base26.AUDIT]
    core.save(OUT/'source_freeze.json',dict(status='before_I02_source_build_no_fit',sha256={str(p):core.digest(p) for p in paths},registered_at=pd.Timestamp.now(tz='UTC').isoformat(),feature_count=9,labels_never_in_predictive_interface=True))


def verify():
    base26.verify()
    for p,h in json.loads((OUT/'source_freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def build():
    verify();cc={c['day']:c for c in cases() if c['clock']=='00:00'}
    d=pd.concat([pd.read_parquet(core.DATA),pd.read_parquet(base26.NEW)],ignore_index=True)
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)]);a=a[np.argsort(a[:,0],kind='stable')];del d
    cal=pd.read_csv(base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);refs=ReferenceIndex(a,cal)
    history=[];days=[];normalizers=[]
    for index,(day,z) in enumerate(cal.groupby('session',sort=True)):
        c=cc[day];start=float(z.s.min());end=float(z.e.max());expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()])
        b=refs.bycontract.get(c['contract'],np.empty((0,8)));b=b[(b[:,0]>=start)&(b[:,0]<end)];b=b[np.isin(b[:,0],expected)];lookup={float(r[0]):r for r in b}
        norm,counts=hour_normalizers(history,start);past=history[-20:]
        normalizers.append(dict(day=day,source_days=[r['day'] for r in past],max_source_end=max((r['end'] for r in past),default=None)))
        book=EventBook(c['pub'],c['scale']);observed={'H':None,'L':None};last={};complete=True;events=[];clock={};noon=core.stamp(day,'12:00')
        for t in expected:
            raw=lookup.get(float(t));valid=bool(raw is not None and np.isfinite(raw).all() and raw[7]==t+300 and raw[6]>=0 and raw[3]>=max(raw[2],raw[5]) and raw[4]<=min(raw[2],raw[5]))
            complete=complete and valid
            if valid:
                if observed['H'] is None or raw[3]>=observed['H']:observed['H']=float(raw[3]);last['H']=float(t+300)
                if observed['L'] is None or raw[4]<=observed['L']:observed['L']=float(raw[4]);last['L']=float(t+300)
            before=len(book.events);book.step(float(t),None if not valid else raw[[2,3,4,5]],{h:refs.get(h,float(t),c['contract']) for h in [1,4]})
            for e in book.events[before:]:
                hour=pd.Timestamp(t,unit='s',tz='UTC').tz_convert('America/New_York').hour;v=norm[hour]
                e.update(effort_ratio=None if v is None else float(raw[6]/v),normalizer=v,normalizer_n=counts[hour],normalizer_max_source_end=max((r['end'] for r in past),default=None))
            pub=float(t+300)
            if valid and pub<=end-3600:
                for side in ['H','L']:
                    confirmed=[e for e in book.events if e['side']==side and e['status']=='confirmed' and e.get('available_at')==pub]
                    if confirmed:
                        event=min(confirmed,key=lambda e:e['horizon'])
                        events.append(candidate(side,event,pub,start,end,c['scale'],observed,last,float(raw[5]),complete))
                if pub==noon and complete:
                    clock={s:dict(side=s,emitted_at=pub,center=observed[s],current_close=float(raw[5]),event=dict(kind='clock12')) for s in ['H','L']}
        # All final-label accesses occur after the sequential source loop.
        known=bool(c['target_known'])
        for e in events:
            j=0 if e['side']=='H' else 1
            e['y']=None if not known else int(abs(e['center']-c['target'][j])<=20+1e-8)
        days.append(dict(day=day,start=start,end=end,contract=None if c['contract'] is None else int(c['contract']),target_known=known,
                         target=None if c['target'] is None else c['target'].tolist(),first=None if c['first'] is None else c['first'].tolist(),candidates=events,clock12=clock))
        if known:
            validrows=b[np.isfinite(b).all(axis=1)&(b[:,6]>=0)&(b[:,7]<=end)]
            hours=pd.to_datetime(validrows[:,0],unit='s',utc=True).tz_convert('America/New_York').hour.to_numpy()
            history.append(dict(day=day,end=end,volumes={int(h):float(np.median(validrows[hours==h,6])) for h in np.unique(hours)}))
        if index%250==0:print('I02 source sessions',index+1,day,flush=True)
    dev=[d for d in days if d['day']<'2026-01-01'];ev=[d for d in days if d['day'].startswith('2026')]
    assert len(ev)==155
    core.save(PRIVATE/'development_events.json',dev);core.save(PRIVATE/'events2026.json',ev);core.save(PRIVATE/'source_normalizers.json',normalizers)
    core.save(OUT/'source_manifest.json',dict(development_days=len(dev),days2026=155,candidates_development=sum(len(d['candidates']) for d in dev),candidates2026=sum(len(d['candidates']) for d in ev),
        source_freeze_sha256=core.digest(OUT/'source_freeze.json'),development_sha256=core.digest(PRIVATE/'development_events.json'),events2026_sha256=core.digest(PRIVATE/'events2026.json'),no_fit_or_threshold_score=True))
    print('I02 source build completed; no model fit')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','build']);a=p.parse_args();globals()[a.action]()
