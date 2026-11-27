"""Independent normalizers, clocks, current-price/label checks; shared policy replay."""
import hashlib
import json
import numpy as np
from . import nq_s02 as run
from . import nq_n01 as core


def main():
    run.verify();rows=json.loads((run.PRIVATE/'signals.json').read_text());norm=json.loads((run.OUT/'normalization_manifest.json').read_text());by={(r['day'],r['method']):r for r in rows};normal={r['day']:r for r in norm};history=[];checked=0;steps=0
    for day,start,end,tt,a in run.input_days():
        if len(history)>=5:
            p=history[-5:];D5=float(np.median([h['range'] for h in p]));Q=float(np.median([h['volume'] for h in p])/100);n=normal[day]
            assert n['source_days']==[h['day'] for h in p] and n['D5']==D5 and n['Q']==Q and n['latest_end']<start
            emitted,_,quality=run.replay(a,tt,end,D5,Q)
            before=tt+60<=end-1800;v=np.cumsum(a[before,5]);bins=np.floor(v/Q);expected_v=int(np.sum(np.r_[bins[0]>0,np.diff(bins)>0]));expected_t=int(before.sum()//14)
            assert quality['steps']==dict(T=expected_t,V=expected_v);steps+=expected_t+expected_v
            target=[float(a[:,2].max()),float(a[:,3].min())];first=[float(tt[np.flatnonzero(a[:,2]==target[0])[0]]),float(tt[np.flatnonzero(a[:,3]==target[1])[0]])]
            for method in ['T','V']:
                old=by[(day,method)];assert old['quality']==quality and len(old['signals'])==len(emitted[method])<=2
                for s in old['signals']:
                    source=emitted[method][s['side']]
                    for k in source:assert source[k]==s[k]
                    i=int(np.flatnonzero(tt+60==s['emitted_at'])[0]);assert s['center']==a[i,4] and s['current_close']==s['center']
                    j=0 if s['side']=='H' else 1
                    for name,half in [('point',10),('zone',20)]:
                        hit=abs(s['center']-target[j])<=half+1e-8;assert s[name]['hit']==hit and s[name]['strict_hit']==bool(hit and first[j]>s['emitted_at'])
                    assert s['payload_sha256']==hashlib.sha256(json.dumps(s['payload'],sort_keys=True).encode()).hexdigest();checked+=1
        history.append(dict(day=day,end=end,range=float(a[:,2].max()-a[:,3].min()),volume=float(a[:,5].sum())))
    old=json.loads((run.OUT/'evaluation.json').read_text());fresh=run.summarize(rows)
    assert old['results']==fresh['results'] and old['exploratory_continuation_gate']==fresh['exploratory_continuation_gate']
    core.save(run.OUT/'audit.json',dict(status='PASS_normalizers_clocks_current_prices_labels_and_shared_policy_replay',days=13,signal_rows=checked,clock_steps=steps,normalizers_and_clocks_independent=True,policy_replay_shared=True,source='TradingView_NQZ2026_local_regular_grid_not_supplier_certification',gate_passed=False))
    print('S02 audit PASS',13,checked,steps,flush=True)


if __name__=='__main__':main()
