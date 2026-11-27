import argparse
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_q01_control as control
from .nq_q01_cases import cases
from .nq_n03 import scenarios,placement,record
from .nq_n14_sum import optimize

OUT=core.ROOT/'research/kestrel/nq_n14_20261126';PRIVATE=core.ROOT/'data/databento/nq_n14_20261126'
METHODS=['control','marginal_sum']

def prepare():
    control.verify_sources();cc=cases();old={}
    for name in ['development.json','evaluation_private.json']:old.update({(r['day'],r['clock']):r for r in json.loads((control.PRIVATE/name).read_text())})
    banks={clock:[] for clock in ['18:00','00:00']};rows=[];archives=[]
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            base=old[(c['day'],c['clock'])];bank=banks[c['clock']][-252:];assert all(b['end']<c['pub'] and b['fit_end']<b['publication']<b['end'] for b in bank)
            raw=None if base['raw_prediction'] is None else np.array(base['raw_prediction']);r={**base,'method':'marginal_sum'};mass=None
            if base['forecast']:
                replay,replaymass=placement(raw,c,bank);np.testing.assert_array_equal(replay,base['levels']);assert abs(replaymass-base['training_concentration'])<1e-10
                p=scenarios(raw+np.array([b['error'] for b in bank]),c);levels,mass=optimize(p,past=c['past'])
                r=record(c,'marginal_sum',True,levels,None,base['max_fit_label_end'],base['max_residual_label_end']);r['raw_prediction']=base['raw_prediction']
                r['scenario_expected_side_count']=mass['expected_side_count'];r['scenario_joint_mass']=mass['joint'];r['scenario_union_mass']=mass['union']
            rows.extend([{**base,'method':'control'},r]);archives.append(dict(day=c['day'],clock=c['clock'],publication=c['pub'],donor_days=[b['day'] for b in bank],max_label_end=bank[-1]['end'] if bank else None,mass=mass))
            if c['y'] is not None and raw is not None:pending.append((c['clock'],dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=base['max_fit_label_end'])))
        for clock,r in pending:banks[clock].append(r)
    core.save(PRIVATE/'development.json',[r for r in rows if r['cohort']!='evaluation']);core.save(PRIVATE/'evaluation_private.json',[r for r in rows if r['cohort']=='evaluation']);core.save(PRIVATE/'decision_archive.json',archives)
    core.save(OUT/'manifest.json',dict(source_sha256=core.digest(Path(__file__)),decision_sha256=core.digest(Path(__file__).with_name('nq_n14_sum.py')),
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_N14_MARGINAL_DECISION_PROTOCOL.md'),control_manifest_sha256=core.digest(control.OUT/'manifest.json'),
        attempts_cumulative=40,new_level_methods=2,Q01_all_pairs_replayed_exactly=True,new_fits=0,holdout_price_rows_read=0))
    print('N14 prepared4130cases; no new fit; Q01 exact')

def verify():
    control.verify_sources();m=json.loads((OUT/'manifest.json').read_text())
    for key,p in [('source_sha256',Path(__file__)),('decision_sha256',Path(__file__).with_name('nq_n14_sum.py')),('protocol_sha256',core.ROOT/'docs/NQ_N14_MARGINAL_DECISION_PROTOCOL.md'),('control_manifest_sha256',control.OUT/'manifest.json')]:assert m[key]==core.digest(p),key

def summary(rows):
    out={}
    for clock in ['18:00','00:00']:
        for method in METHODS:
            rr=[r for r in rows if r['clock']==clock and r['method']==method];v=core.metrics(rr);n=len(rr);total=v['H']['captures']+v['L']['captures'];one=total-v['joint']['count'];v.update(side_capture_count=total,expected_captured_sides_per_day=total/n,at_least_one=one,neither=n-one)
            g=[r['geometry'] for r in rr if r['forecast'] and r['geometry'] is not None];v['geometry']=dict(n=len(g),C_MAE=float(np.mean([x['center_abs'] for x in g])),R_MAE=float(np.mean([x['range_abs'] for x in g])))
            out[clock+'/'+method]=v
    return out

def select():
    verify();rows=json.loads((PRIVATE/'development.json').read_text());v=summary([r for r in rows if r['cohort']=='validation'])
    choices={clock:max(METHODS,key=lambda m:(v[clock+'/'+m]['side_capture_count'],-METHODS.index(m))) for clock in ['18:00','00:00']}
    core.save(OUT/'selection.json',dict(status='frozen_before2024_aggregation_reused_development',objective='sum_H_L_captures_not_union_or_joint',choices=choices,validation=v,manifest_sha256=core.digest(OUT/'manifest.json')))
    print(choices,{k:(r['side_capture_count'],r['joint']['count']) for k,r in v.items()})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select']);a=p.parse_args();globals()[a.action]()
