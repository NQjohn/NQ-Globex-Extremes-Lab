"""Independent exhaustive modal-overlap audit plus exact control replay."""
import hashlib
import json
from pathlib import Path
import numpy as np
from . import nq_i08 as run
from . import nq_n01 as core


def exhaustive(ext,scales):
    xs=np.unique(np.r_[0.,np.maximum(0.,(ext[:,0]-20)/scales)]);ys=np.unique(np.r_[0.,np.maximum(0.,(ext[:,1]-20)/scales)]);best=-1;point=None
    for a in xs:
        active=abs(scales*a-ext[:,0])<=20+1e-8
        counts=np.sum((abs(scales[active,None]*ys[None,:]-ext[active,1,None])<=20+1e-8),axis=0);k=int(np.argmax(counts));n=int(counts[k])
        if n>best:best=n;point=[float(a),float(ys[k])]
    return point,best


def main():
    run.verify();days=json.loads((run.source.PRIVATE/'cases2020_2023.json').read_text());actions=json.loads((run.PRIVATE/'actions.json').read_text());monthly={a['month']:a for a in actions};rows=json.loads((run.PRIVATE/'predictions2020_2023.json').read_text());table={(r['day'],r['method']):r for r in rows};old={(r['day'],r['method']):r for r in json.loads((run.source.PRIVATE/'predictions2020_2023.json').read_text())};checked=0
    for a in actions:
        cutoff=next(d['start'] for d in days if d['day'][:7]==a['month']);pool=[d for d in days if d['end']<cutoff and d['y'] is not None and d['snapshot'].get('features') is not None][-252:];assert a['meta']['fit_days']==[d['day'] for d in pool] and a['meta']['cutoff']==cutoff and a['meta']['ready']==(len(pool)>=120)
        if a['point'] is not None:
            scales=np.array([d['scale'] for d in pool]);ext=np.array([[d['target'][0]-d['snapshot']['high'],d['snapshot']['low']-d['target'][1]] for d in pool]);point,mass=exhaustive(ext,scales);assert mass==a['meta']['training_count'];np.testing.assert_allclose(point,a['point'],atol=1e-10,rtol=0);checked+=1
    for d in days:
        action=monthly[d['day'][:7]]['point']
        for method in ['R','U','M']:
            r=table[(d['day'],method)];payload=r['emission_payload'];assert hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()==r['emission_payload_sha256'];assert payload['centers']==r['prices'] and not any(k in payload for k in ['target','first','y','target_known'])
            if method in ['R','U']:
                assert r['prices']==old[(d['day'],method)]['prices'] and r['metrics5m']==old[(d['day'],method)]['metrics5m'] and r['metrics1m']==old[(d['day'],method)]['metrics1m']
            elif r['prices'] is not None:
                hp=d['snapshot']['high'];lp=d['snapshot']['low'];raw=[hp,lp] if action is None else np.array([hp+d['scale']*action[0],lp-d['scale']*action[1]])
                expected=[hp,lp] if not np.isfinite(raw).all() or np.any(np.asarray(raw)<=0) else [max(hp,float(np.rint(raw[0]/.25)*.25)),min(lp,float(np.rint(raw[1]/.25)*.25))];assert r['prices']==expected
            hit=[bool(r['prices'] is not None and d['target_known'] and abs(r['prices'][j]-d['target'][j])<=20+1e-8) for j in range(2)]
            for key,first in [('metrics5m',d['first']),('metrics1m',d['first1m'])]:
                future=[bool(hit[j] and first is not None and first[j]>d['pub']) for j in range(2)];expected=dict(H=int(hit[0]),L=int(hit[1]),joint=int(all(hit)),union=int(any(hit)),strict_H=int(future[0]),strict_L=int(future[1]),strict_joint=int(all(future)),strict_union=int(any(future)));assert r[key]==expected
            if r['prices'] is not None:assert len(r['prices'])==2 and r['prices'][0]>=r['prices'][1] and all(b-a==40 for a,b in payload['zones']) and payload['publication']==d['pub']<=d['end']-1800
    evaluation=json.loads((run.OUT/'evaluation_pre2026.json').read_text());assert not evaluation['gate_passed'] and evaluation['no2026_model_score'];assert len(table)==3102
    for method,v in evaluation['results'].items():
        rr=[r for r in rows if r['method']==method and r['day']>='2021-01-01'];assert len(rr)==775
        for key,field in [('counts5m','metrics5m'),('counts1m','metrics1m')]:assert v[key]=={k:sum(r[field][k] for r in rr) for k in rr[0][field]}
    result=dict(status='PASS_independent_modal_overlap_ties_pools_ticks_control_replay_and_capture_counts',cases=len(days),months=len(actions),ready_actions_exhaustively_checked=checked,forecasts_replayed=len(rows),U_R_exact=True,both_clocks_checked=True,gate_failed=True,no2026_model_evaluation=True,audit_sha256=core.digest(Path(__file__)));core.save(run.OUT/'independent_audit.json',result);print(result,flush=True)


if __name__=='__main__':main()
