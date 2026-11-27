"""Independent pools/first crossings and emission checks; selected shared-fitter replays."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import numpy as np
from . import nq_i05 as run
from . import nq_i02 as old
from . import nq_n01 as core


def chosen(day,method,threshold):
    if method!='temporal':return day[method]
    result={}
    for r in day['candidates']:
        p=r.get('probability')
        if r['side'] not in result and r['emitted_at']<=day['end']-3600 and p is not None and np.isfinite(p) and p>=threshold:result[r['side']]=r
    return result


def main():
    run.verify();dev=json.loads((run.PRIVATE/'development_events.json').read_text());scored=json.loads((run.PRIVATE/'prequential_scores.json').read_text());fits=json.loads((run.PRIVATE/'fit_archive.json').read_text());final=json.loads((run.PRIVATE/'final_models.json').read_text());assert [d['day'] for d in dev]==[d['day'] for d in scored]
    info={stage:{s:[] for s in ['H','L']} for stage in ['base','calibration']}
    for stage,days in [('base',dev),('calibration',scored)]:
        for d in days:
            if not d['target_known']:continue
            for side in ['H','L']:
                rr=[r for r in d['candidates'] if r['side']==side and r['y'] is not None and (r.get('features') is not None if stage=='base' else r.get('raw') is not None)]
                if rr:info[stage][side].append(dict(day=d['day'],end=d['end'],rows=len(rr),positive=any(r['y']==1 for r in rr),negative=any(r['y']==0 for r in rr)))
    all_fits=fits+[dict(month='final',cutoff=run.FINAL_CUTOFF,meta=final['meta'])]
    for f in all_fits:
        cutoff=f['cutoff']
        if f['month']!='final':assert cutoff==next(d['start'] for d in dev if d['day'][:7]==f['month'])
        for side in ['H','L']:
            for stage in ['base','calibration']:
                pool=[d for d in info[stage][side] if d['end']<cutoff][-252:];m=f['meta'][side][stage]
                assert m['fit_days']==[d['day'] for d in pool] and m['latest_end']==max((d['end'] for d in pool),default=None)
                if 'weight_total' in m:assert abs(m['weight_total']-len(pool))<1e-8
                for key,formula in [('positive_days',lambda d:d['positive']),('negative_days',lambda d:d['negative']),('rows',lambda d:d['rows'])]:
                    if key in m:assert m[key]==sum(formula(d) for d in pool)
    for d in scored:
        for r in d['candidates']:
            if r['raw'] is not None:assert r['base_latest_end']<r['base_cutoff']<=r['emitted_at']
            if r['probability'] is not None:assert r['calibration_latest_end']<r['calibration_cutoff']<=r['emitted_at']
    # First calibration-ready month per year, plus final state. Same fitter,
    # independently reconstructed pools and replayed archived predictions.
    selected=[];years=set()
    for f in fits:
        if f['month'][:4] not in years and all(f['meta'][s]['calibration']['ready'] for s in ['H','L']):years.add(f['month'][:4]);selected.append(f)
    max_diff=0.;refits=0
    for f in selected:
        models,meta=old.bundle(dev,[d for d in scored if d['end']<f['cutoff']],f['cutoff']);assert meta==f['meta'];refits+=1
        for d in scored:
            if d['day'][:7]!=f['month']:continue
            fresh=run.score_day(d,models,meta)
            for a,b in zip(fresh['candidates'],d['candidates']):
                for k in ['raw','probability']:
                    if a[k] is None:assert b[k] is None
                    else:max_diff=max(max_diff,abs(a[k]-b[k]));assert abs(a[k]-b[k])<1e-10
        print('I05 audit replay',f['month'],flush=True)
    models,meta=old.bundle(dev,scored,run.FINAL_CUTOFF);assert models==final['models'] and meta==final['meta'];refits+=1
    selection=json.loads((run.OUT/'selection.json').read_text());validation=[d for d in scored if '2021-01-01'<=d['day']<'2024-01-01'];joints={}
    for threshold in run.THRESHOLDS:
        hit=0
        for d in validation:
            sig=chosen(d,'temporal',threshold);hit+=int(d['target_known'] and all(s in sig and abs(sig[s]['center']-d['target'][j])<=20+1e-8 for j,s in enumerate(['H','L'])))
        assert hit==selection['validation'][str(threshold)]['joint'];joints[threshold]=hit
    assert selection['threshold']==max(run.THRESHOLDS,key=lambda t:(joints[t],-t))
    rows=json.loads((run.PRIVATE/'signals2026.json').read_text());scored26=json.loads((run.PRIVATE/'scored2026.json').read_text());rowmap={(r['day'],r['method']):r for r in rows};assert len(rowmap)==465
    for day in scored26:
        fresh=run.score_day(day,final['models'],final['meta'])
        for a,b in zip(fresh['candidates'],day['candidates']):assert a['raw']==b['raw'] and a['probability']==b['probability']
        for method in run.METHODS:
            selected=chosen(day,method,selection['threshold']);output=rowmap[(day['day'],method)]['signals'];assert set(selected)==set(output) and len(output)<=2
            if len(output)==2:assert output['H']['center']>=output['L']['center']
            for side,s in output.items():
                original=selected[side];assert s['center']==original['center'] and s['emitted_at']==original['emitted_at']<=day['end']-3600 and abs(s['current_close']-s['center'])<=20+1e-8
                payload=s['emission_payload'];assert not any(k in payload for k in ['y','target','first','target_known','current_final_quality','day_event_total']);assert hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()==s['emission_payload_sha256']
                j=0 if side=='H' else 1;hit=bool(day['target_known'] and abs(s['center']-day['target'][j])<=20+1e-8);assert s['hit']==hit and s['strict_hit']==bool(hit and day['first'][j]>s['emitted_at'])
                first=None if day['first1m'] is None else day['first1m'][j];assert s['strict1m_hit']==bool(hit and first is not None and first>s['emitted_at'])
    evaluation=json.loads((run.OUT/'evaluation.json').read_text())
    for method,r in evaluation['results'].items():
        rr=[row for row in rows if row['method']==method];assert len(rr)==155 and r['signals']==sum(len(row['signals']) for row in rr)
        for key,value in r['captures'].items():assert value==sum(run.metrics.value(row,key) for row in rr)
    result=dict(status='PASS_chronology_pools_replayed_predictions_and_immutable_signals',monthly_pools_verified=len(fits),final_pool_verified=True,selected_bundle_refits=refits,max_prediction_difference=max_diff,fit_algorithm_shared=True,all2026_predictions_replayed=True,emissions_checked=sum(len(r['signals']) for r in rows),session_method_pairs=len(rows),unknowns_and_abstentions_kept=True,no2026_supervised_labels=True,audit_sha256=core.digest(Path(__file__)))
    core.save(run.OUT/'independent_model_audit.json',result);print(result,flush=True)


if __name__=='__main__':main()
