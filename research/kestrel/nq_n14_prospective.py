"""Minimal research runner: admissible snapshots, frozen decision, immutable ledger.

No current feed adapter, market order, holdout decoder or production activation.
"""
import argparse
import copy
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_q01_control as control
from .nq_n03 import placement,scenarios
from .nq_n14_sum import optimize

FIELDS={'session','clock','publication_utc','session_end_utc','contract','anchor','D20','past','features',
    'max_feature_available_at','max_received_at','source_snapshot_sha256','feature_builder_sha256','calendar_sha256',
    'contract_selected_at_utc','contract_selection_source_max_available_at','calendar_verified_at_utc','receipt_kind'}

def epoch(t):return datetime.fromisoformat(t.replace('Z','+00:00')).timestamp()
def utc():return datetime.now(timezone.utc).isoformat()
def checksum(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def validate_snapshot(s,state,now):
    if set(s)!=FIELDS:raise ValueError('Snapshot schema is strict: no targets/first/post/current final quality')
    if state.get('mode')!='research_enrolled':raise ValueError('Prepared only; current source/calendar not enrolled')
    assert state['frozen_sources']
    for rel,expected in state['frozen_sources'].items():assert core.digest(core.ROOT/rel)==expected
    assert s['clock'] in ['18:00','00:00'] and s['session']>=state['enrollment_start']
    pub=epoch(s['publication_utc']);assert abs(pub-core.stamp(s['session'],s['clock']))<1e-6
    assert epoch(s['session_end_utc'])>pub
    assert epoch(s['max_feature_available_at'])<=min(pub,epoch(now)) and epoch(s['max_received_at'])<=min(pub,epoch(now))
    assert s['calendar_sha256']==state['runtime_calendar_sha256'] and s['feature_builder_sha256']==state['feature_builder_sha256']
    assert epoch(s['calendar_verified_at_utc'])<=pub
    assert epoch(s['contract_selection_source_max_available_at'])<=epoch(s['contract_selected_at_utc'])<=core.stamp(s['session'],'18:00')
    assert s['receipt_kind']=='actual_local_receipt' or (s['receipt_kind']=='synthetic' and state.get('synthetic_tests_only',False))
    assert len(s['source_snapshot_sha256'])==64 and s['anchor']>0
    ranges=state['ranges'][-20:];assert len(ranges)==20 and all(r['end']<pub and r.get('available_at',r['end'])<pub for r in ranges)
    assert abs(s['D20']-float(np.median([r['range'] for r in ranges])))<1e-9 and s['D20']>0
    x=s['features'];assert x is None or (len(x)==11 and np.isfinite(x).all())
    if s['clock']=='18:00':assert s['past'] is None
    else:assert len(s['past'])==2 and s['past'][0]>=s['anchor']>=s['past'][1]

def predict_snapshot(snapshot,state,now=None):
    now=utc() if now is None else now;validate_snapshot(snapshot,state,now);s=snapshot;clock=s['clock'];pub=epoch(s['publication_utc'])
    hh=state['histories'][clock][-252:];bank=state['banks'][clock][-252:]
    assert all(h['end']<pub and h.get('available_at',h['end'])<pub for h in hh)
    assert all(b['end']<pub and b.get('available_at',b['end'])<pub and b['fit_end']<b['publication']<b['end'] for b in bank)
    c=dict(anchor=s['anchor'],scale=s['D20'],past=None if s['past'] is None else np.array(s['past']))
    raw=None;fit_end=None
    if s['features'] is not None and len(hh)>=60:raw=control.nonlinear(hh,np.array(s['features'],float));fit_end=hh[-1]['end']
    ready=raw is not None and len(bank)>=60;baseline=candidate=None
    if ready:
        baseline,_=placement(raw,c,bank)
        candidate=optimize(scenarios(raw+np.array([b['error'] for b in bank]),c),past=c['past'])[0] if clock=='00:00' else baseline.copy()
    diagnostic=np.round((s['anchor']+np.array([.5,-.5])*s['D20'])/.25)*.25
    result=dict(session=s['session'],clock=clock,publication_utc=s['publication_utc'],session_end_utc=s['session_end_utc'],
        contract=s['contract'],computed_at_utc=now,ready=ready,baseline=None if baseline is None else baseline.tolist(),
        candidate=None if candidate is None else candidate.tolist(),diagnostic_levels=diagnostic.tolist(),
        max_feature_available_at=s['max_feature_available_at'],max_received_at=s['max_received_at'],
        source_snapshot_sha256=s['source_snapshot_sha256'],calendar_sha256=s['calendar_sha256'],
        D20=s['D20'],D20_source_days=[r['day'] for r in state['ranges'][-20:]],
        D20_source_end_max=max(r['end'] for r in state['ranges'][-20:]),
        state_input_hash=checksum(state),raw_prediction=None if raw is None else raw.tolist(),max_fit_label_end=fit_end,
        max_residual_label_end=bank[-1]['end'] if bank else None,confidence='unverified')
    pending=dict(snapshot=copy.deepcopy(s),raw=result['raw_prediction'],fit_end=fit_end)
    return result,pending

def read_chain(directory):
    rows=[json.loads(p.read_text()) for p in Path(directory).glob('*.json')];rows.sort(key=lambda r:r['sequence']);previous=None
    for i,r in enumerate(rows,1):
        body={k:v for k,v in r.items() if k!='record_hash'}
        if r['sequence']!=i or r['prev_hash']!=previous or checksum(body)!=r['record_hash']:raise ValueError('Broken ledger chain')
        previous=r['record_hash']
    return rows

def append_record(directory,result,state,pending,written_at=None):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True);rows=read_chain(directory);previous=rows[-1]['record_hash'] if rows else None
    assert state.get('last_record_hash')==previous,'Stale state cannot fork ledger'
    key=(result['session'],result['clock'],state['bundle_hash'])
    if any((r['session'],r['clock'],r['version'])==key for r in rows):raise ValueError('Immutable session/clock/version already exists')
    written=utc() if written_at is None else written_at;on_time=epoch(result['computed_at_utc'])<=epoch(result['publication_utc']) and epoch(written)<=epoch(result['publication_utc'])
    assert epoch(written)>=epoch(result['computed_at_utc'])
    r=copy.deepcopy(result);r.update(sequence=len(rows)+1,prev_hash=previous,version=state['bundle_hash'],written_at_utc=written,on_time=on_time,published=bool(result['ready'] and on_time))
    if not r['published']:
        r['late_or_unpublished_diagnostic']=dict(candidate=r['candidate'],baseline=r['baseline']);r['candidate']=r['baseline']=None
    r['record_hash']=checksum(r)
    path=directory/f"{result['session']}_{result['clock'].replace(':','')}_{state['bundle_hash'][:12]}.json"
    core.save(path,r)
    updated=copy.deepcopy(state);updated['last_record_hash']=r['record_hash'];updated.setdefault('pending',{})[result['session']+'|'+result['clock']]={**pending,'raw_on_time':on_time,'computed_at':epoch(result['computed_at_utc'])}
    return r,updated

def admit_closed_label(state,certificate,now=None):
    # Adapter must certify source/grid; this interface never supplies current features.
    now=utc() if now is None else now;day=certificate['session'];end=epoch(certificate['session_end_utc']);cert=epoch(certificate['certified_at_utc'])
    assert state['mode']=='research_enrolled' and day>=state['enrollment_start'] and end<=cert<=epoch(now)
    updated=copy.deepcopy(state);assert day not in updated.setdefault('admitted_labels',[])
    if certificate['target_known']:
        assert certificate['calendar_verified'] and certificate['complete_unique_grid_checked'] and len(certificate['source_sha256'])==64
        H,L=certificate['H'],certificate['L'];assert np.isfinite([H,L]).all() and H>=L
        for clock in ['18:00','00:00']:
            p=updated.get('pending',{}).get(day+'|'+clock)
            if p is None:continue
            s=p['snapshot'];assert s['contract']==certificate['contract'] and epoch(s['session_end_utc'])==end
            if s['features'] is None:continue
            y=[((H+L)/2-s['anchor'])/s['D20'],float(np.log(max(.25,H-L)/s['D20']))]
            updated['histories'][clock].append(dict(x=s['features'],y=y,end=end,available_at=cert,day=day))
            if p['raw'] is not None and p['raw_on_time']:
                pub=epoch(s['publication_utc']);assert p['fit_end']<pub<end and p['computed_at']<=pub
                updated['banks'][clock].append(dict(error=(np.array(y)-p['raw']).tolist(),end=end,available_at=cert,publication=pub,fit_end=p['fit_end'],day=day))
        updated['ranges'].append(dict(day=day,end=end,range=H-L,available_at=cert))
    updated['admitted_labels'].append(day)
    return updated

def evaluate(plan,records,labels,required_sessions=260):
    days=sorted(set(r['session'] for r in plan));assert len(days)==required_sessions
    mapped={(r['session'],r['clock']):r for r in records};out={}
    for clock in ['18:00','00:00']:
        entries=[p for p in plan if p['clock']==clock];assert len(entries)==required_sessions and {r['session'] for r in entries}==set(days)
        for policy in ['baseline','candidate']:
            h=l=joint=one=0;errors=[[],[]]
            for p in entries:
                r=mapped.get((p['session'],clock));q=labels.get(p['session']);hit=[False,False]
                if r is not None and r['published'] and q is not None and q['target_known']:
                    assert epoch(q['certified_at_utc'])>=epoch(q['session_end_utc'])>epoch(r['publication_utc'])
                    e=np.array(r[policy])-[q['H'],q['L']];hit=(abs(e)<=20+1e-8).tolist()
                    for i in range(2):errors[i].append(float(e[i]))
                h+=hit[0];l+=hit[1];joint+=all(hit);one+=any(hit)
            out[clock+'/'+policy]=dict(n=len(entries),H=h,L=l,joint=joint,union=one,neither=len(entries)-one,side_sum=h+l,
                error_n=[len(e) for e in errors],MAE=[float(np.mean(abs(np.array(e)))) if e else None for e in errors])
    return out

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
    f=sub.add_parser('forecast');f.add_argument('--state',required=True);f.add_argument('--snapshot',required=True);f.add_argument('--journal',required=True);f.add_argument('--new-state',required=True)
    u=sub.add_parser('update');u.add_argument('--state',required=True);u.add_argument('--certificate',required=True);u.add_argument('--new-state',required=True)
    e=sub.add_parser('evaluate');e.add_argument('--plan',required=True);e.add_argument('--journal',required=True);e.add_argument('--labels',required=True);e.add_argument('--out',required=True)
    a=p.parse_args()
    if a.action=='forecast':
        state=json.loads(Path(a.state).read_text());snapshot=json.loads(Path(a.snapshot).read_text());r,pending=predict_snapshot(snapshot,state);saved,new=append_record(a.journal,r,state,pending);core.save(Path(a.new_state),new);print(saved['record_hash'],saved['published'])
    elif a.action=='update':core.save(Path(a.new_state),admit_closed_label(json.loads(Path(a.state).read_text()),json.loads(Path(a.certificate).read_text())))
    else:
        plan=json.loads(Path(a.plan).read_text());assert all(epoch(x['session_end_utc'])<epoch(utc()) for x in plan)
        labels={q['session']:q for path in Path(a.labels).glob('*.json') for q in [json.loads(path.read_text())]}
        core.save(Path(a.out),evaluate(plan,read_chain(a.journal),labels))

if __name__=='__main__':main()
