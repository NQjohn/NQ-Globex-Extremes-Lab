"""Post-run audit: clocks, pool membership, modal counts and immutable emissions."""
import json
import hashlib
import numpy as np
from . import nq_i09 as run
from . import nq_n01 as core


def main():
    run.verify()
    history=json.loads((run.source.labels.PRIVATE/'development_events.json').read_text())
    days=json.loads((run.PRIVATE/'cases2020_2023.json').read_text());byday={d['day']:d for d in days}
    actions=json.loads((run.PRIVATE/'actions.json').read_text());rows=json.loads((run.PRIVATE/'predictions2020_2023.json').read_text())
    clocks=json.loads((run.OUT/'clocks.json').read_text())
    for item in clocks:
        meta=item['meta'];pool=[d for d in history if d['end']<meta['cutoff'] and d['target_known'] and d.get('first') is not None][-252:]
        assert [d['day'] for d in pool]==meta['days']
        if len(pool)>=120:
            offsets=[]
            for j in range(2):
                values=sorted(d['first'][j]-d['start'] for d in pool);q=values[int(np.floor((len(values)-1)*.25))]
                offsets.append(max(60,float(np.floor(q/60)*60-60)))
            assert offsets==item['offsets']
    actionmap={a['month']:a for a in actions}
    for a in actions:
        meta=a['meta'];pool=[d for d in days if d['end']<meta['cutoff'] and d['target_known'] and d['scale'] is not None and np.isfinite(d['scale']) and d['scale']>0 and all(s['published'] for s in d['snapshots'])][-252:]
        assert [d['day'] for d in pool]==meta['days']
        eligible=[d for d in pool if d['first1m'] is not None and all(d['first1m'][j]>d['pubs'][j] for j in range(2))]
        if meta['ready']:assert len(eligible)==meta['future_reward_donors']
        if a['actions']['C'] is not None:
            for m,pp in [('C',pool),('F',eligible)]:
                point=a['actions'][m]
                count=sum(all(abs(point[j]*d['scale']-([d['target'][0]-d['snapshots'][0]['high'],d['snapshots'][1]['low']-d['target'][1]])[j])<=20+1e-8 for j in range(2)) for d in pp)
                assert count==meta[m+'_count'] and abs(count/len(pool)-meta[m+'_mass'])<1e-12
    for r in rows:
        d=byday[r['day']];a=actionmap[r['day'][:7]];again,_=run.emit_day(d,a['actions'],core.digest(run.OUT/'freeze.json'))
        assert again[r['method']]==r['signals']
        for signal in r['signals']:
            if signal is None:continue
            p=signal['payload'];assert hashlib.sha256(json.dumps(p,sort_keys=True,allow_nan=False).encode()).hexdigest()==signal['sha256']
            assert p['center']>0 and p['center']*4==round(p['center']*4) and p['zone']==[p['center']-20,p['center']+20]
            assert p['source_last_available']<=p['publication']<=d['end']-1800
        assert r['metrics5m']==run.metric(d,r['signals'],5) and r['metrics1m']==run.metric(d,r['signals'],1)
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_clock_quantiles_pools_counts_payloads_and_shared_emission_replay',cases=len(days),months=len(actions),forecast_rows=len(rows),clock_formula_independent=True,modal_optimum_not_independently_resolved=True,emission_code_shared=True,minute_certification_reused_I07=True,no2026=True))
    print('I09 audit PASS',len(days),len(actions),len(rows),flush=True)


if __name__=='__main__':main()
