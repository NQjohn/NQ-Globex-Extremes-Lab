"""Authorized fixed-formula historical test; no 2025 capture aggregation."""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[key]='1'
import argparse
import json
from pathlib import Path
import time
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_q01_control as q
from . import nq_n14 as n14
from .nq_n03 import placement,scenarios,record
from .nq_n14_sum import optimize

OUT=core.ROOT/'research/kestrel/nq_n14_2026_authorized'
PRIVATE=core.ROOT/'data/databento/nq_n14_2026_authorized'
NEW=core.LAB/'data/processed/databento_5m_all_contracts_2025_2026_user_authorized.parquet'
CAL=OUT/'calendar.csv'
AUDIT=OUT/'data_audit.json'
PROTOCOL=core.ROOT/'docs/NQ_N14_2026_AUTHORIZED_PROTOCOL.md'

def setup():
    """Only calendar/source validity and code generation; no capture scores."""
    n14.verify();assert core.digest(NEW)=='232dca05f7fa10656d72992d2b8c260ac4a3c3594799f98e176659f5c47fb3c5'
    OUT.mkdir(parents=True,exist_ok=True)
    oldcal=pd.read_csv(core.CAL);newcal=[]
    bad25={'2025-'+s for s in ['01-09','01-20','02-17','04-18','05-26','06-19','07-03','07-04','09-01','11-27','11-28','12-24','12-31']}
    bad26={'2026-'+s for s in ['01-19','02-16','05-25','06-19','07-03']}
    for ts in pd.bdate_range('2025-01-02','2026-08-06'):
        day=ts.date().isoformat()
        if day in {'2025-12-25','2026-01-01'}:continue
        start=(ts-pd.Timedelta(days=1)+pd.Timedelta(hours=18)).tz_localize('America/New_York').tz_convert('UTC')
        end=(ts+pd.Timedelta(hours=9,minutes=15) if day=='2026-04-03' else ts+pd.Timedelta(hours=17)).tz_localize('America/New_York').tz_convert('UTC')
        verified=day not in bad25|bad26
        newcal.append(dict(session=day,start=start.isoformat(),end=end.isoformat(),verified=verified,status='regular' if verified else 'unresolved_exception',evidence='CME_NQ_product_table_20261126',source_url='https://www.cmegroup.com/trading-hours.html'))
    pd.concat([oldcal,pd.DataFrame(newcal)],ignore_index=True).to_csv(CAL,index=False,lineterminator='\n',mode='x')
    d=pd.concat([pd.read_parquet(core.DATA),pd.read_parquet(NEW)],ignore_index=True)
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    assert np.all(a[:,7]>=a[:,0]+300)
    a=a[np.argsort(a[:,0],kind='stable')];g=core.grouped(a);cal=pd.read_csv(CAL);plan=core.contract_plan(g,cal.session.unique());audit=[]
    for z in newcal:
        day=z['session'];cid=plan[day];start=pd.Timestamp(z['start']).timestamp();end=pd.Timestamp(z['end']).timestamp()
        b=g.get(day,a[:0]);b=b[(b[:,1]==cid)&(b[:,0]>=start)&(b[:,0]<end)]
        expected=np.arange(start,end,300);missing=np.setdiff1d(expected,b[:,0]);extra=np.setdiff1d(b[:,0],expected)
        valid=bool(z['verified'] and len(b) and not len(missing) and len(np.unique(b[:,0]))==len(b) and np.isfinite(b).all() and np.all(b[:,3]>=np.maximum(b[:,2],b[:,5])) and np.all(b[:,4]<=np.minimum(b[:,2],b[:,5])))
        audit.append(dict(day=day,contract=None if cid is None else int(cid),target_known=valid,calendar_verified=z['verified'],missing_slots=len(missing),extra_slots=len(extra),first_missing=missing[:3].tolist(),rows=len(b)))
    core.save(AUDIT,dict(sessions=audit))
    # Explicit new case version: exact frozen feature math, extended inputs/audit only.
    source=Path(q.__file__).with_name('nq_q01_cases.py').read_text()
    source=source.replace('from .nq_quality_q01 import intersecting_dates','from .nq_quality_q01 import intersecting_dates\nfrom .nq_n14_2026 import NEW,CAL,AUDIT')
    source=source.replace("d=pd.read_parquet(core.DATA);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')","d=pd.concat([pd.read_parquet(core.DATA),pd.read_parquet(NEW)],ignore_index=True)")
    source=source.replace('pd.read_csv(core.CAL)','pd.read_csv(CAL)')
    source=source.replace('out=[];ranges=[]',"known_audit.update({r['day']:r for r in json.loads(AUDIT.read_text())['sessions']})\n    out=[];ranges=[]")
    source='"""Separate authorized 2026 input revision; original Q01 remains immutable."""\n'+source
    casefile=Path(__file__).with_name('nq_n14_2026_cases.py')
    with casefile.open('x',encoding='utf-8',newline='\n') as f:f.write(source)
    paths=[Path(__file__),casefile,Path(q.__file__),Path(__file__).with_name('nq_n14_sum.py'),Path(__file__).with_name('nq_n03.py'),PROTOCOL,CAL,AUDIT,n14.OUT/'selection.json',q.OUT/'manifest.json']
    core.save(OUT/'freeze.json',dict(registered_at=pd.Timestamp.now(tz='UTC').isoformat(),status='before_2026_capture_aggregation',sha256={str(p):core.digest(p) for p in paths},new_price_sha256=core.digest(NEW),test_dates=[r['session'] for r in newcal if r['session'].startswith('2026')],initialization='2025 causal labels/residuals only, no capture score',new_level_variants=0))
    print('Registered',len(newcal),'new daily windows; test',sum(r['session'].startswith('2026') for r in newcal),flush=True)

def verify():
    f=json.loads((OUT/'freeze.json').read_text())
    for p,sha in f['sha256'].items():assert core.digest(Path(p))==sha,p
    assert core.digest(NEW)==f['new_price_sha256'];n14.verify()
    return f

def prepare():
    f=verify()
    from .nq_n14_2026_cases import cases
    cc=cases();old={}
    for name in ['development.json','evaluation_private.json']:old.update({(r['day'],r['clock']):r for r in json.loads((q.PRIVATE/name).read_text())})
    hist={k:[] for k in ['18:00','00:00']};banks={k:[] for k in hist};rows=[];rawlogs=[];start=time.monotonic();seed_replays=0
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            clock=c['clock'];hh=hist[clock][-252:];bank=banks[clock][-252:];raw=None;fit_end=None
            assert all(h['end']<c['pub'] for h in hh) and all(b['fit_end']<b['publication']<b['end']<c['pub'] for b in bank)
            if c['day']<'2025-01-01':
                base=old[(c['day'],clock)];raw=None if base['raw_prediction'] is None else np.array(base['raw_prediction']);fit_end=base['max_fit_label_end']
                if base['forecast']:
                    levels,mass=placement(raw,c,bank);np.testing.assert_array_equal(levels,base['levels']);seed_replays+=1
            else:
                if c['features'] is not None and len(hh)>=60:raw=q.nonlinear(hh,c['features']);fit_end=hh[-1]['end']
                ready=raw is not None and len(bank)>=60
                # 2025 raw predictions are needed for prequential state, NOT capture scoring.
                rawlogs.append(dict(day=c['day'],clock=clock,raw=None if raw is None else raw.tolist(),fit_label_days=[h['day'] for h in hh],donor_days=[b['day'] for b in bank],fit_end=fit_end,residual_end=bank[-1]['end'] if bank else None,pub=c['pub'],end=c['end'],y=None if c['y'] is None else c['y'].tolist()))
                if c['day'].startswith('2026'):
                    methods=['control','marginal_sum'] if clock=='00:00' else ['control']
                    for method in methods:
                        levels=mass=None
                        if ready:
                            if method=='control':levels,mass=placement(raw,c,bank)
                            else:levels,details=optimize(scenarios(raw+np.array([b['error'] for b in bank]),c),past=c['past'])
                        elif c['anchor'] is not None and np.isfinite(c['scale']):levels=np.round((c['anchor']+np.array([.5,-.5])*c['scale'])/.25)*.25
                        r=record(c,method,ready,levels,mass,fit_end,bank[-1]['end'] if bank else None)
                        r.update(raw_prediction=None if raw is None else raw.tolist(),D20=float(c['scale']) if np.isfinite(c['scale']) else None,target=None if c['target'] is None else c['target'].tolist())
                        rows.append(r)
            if c['y'] is not None:
                h=dict(day=c['day'],x=c['features'],y=c['y'],end=c['end']);b=None
                if raw is not None:b=dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=fit_end)
                pending.append((clock,h,b))
        for clock,h,b in pending:
            hist[clock].append(h)
            if b is not None:banks[clock].append(b)
        if cc[i]['day']>='2025-01-01' and i%40==0:print(cc[i]['day'],f'{time.monotonic()-start:.1f}s',flush=True)
    core.save(PRIVATE/'predictions2026.json',rows);core.save(PRIVATE/'causal_initialization_and_predictions.json',rawlogs)
    core.save(OUT/'run.json',dict(freeze_sha256=core.digest(OUT/'freeze.json'),seed_exact_Q01_replays=seed_replays,rows2026=len(rows),initialization2025_days=sum(r['day'].startswith('2025') and r['clock']=='00:00' for r in rawlogs),elapsed_seconds=time.monotonic()-start))
    print('Replay completed; aggregate in separate report command',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['setup','prepare']);args=p.parse_args();globals()[args.action]()
