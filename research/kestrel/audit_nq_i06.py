"""Streamed independent continuation-label, pool and final prediction checks."""
from collections import deque
import hashlib
import json
from pathlib import Path
import numpy as np
from . import nq_i06 as run
from . import nq_n01 as core


def read_days(path):
    decoder=json.JSONDecoder()
    with path.open(encoding='utf-8') as f:
        buf=f.read(1048576);assert buf.lstrip().startswith('[');pos=buf.index('[')+1
        while True:
            while pos<len(buf) and buf[pos] in ' \r\n\t,':pos+=1
            if pos<len(buf) and buf[pos]==']':return
            try:day,end=decoder.raw_decode(buf,pos)
            except json.JSONDecodeError:
                extra=f.read(1048576)
                if not extra:raise
                buf=buf[pos:]+extra;pos=0;continue
            yield day;pos=end
            if pos>1048576:buf=buf[pos:];pos=0


def stop1(row,end):
    if row['emitted_at']==end-3600:return True
    p=row.get('p_emit');q=row.get('probability')
    return p>=q if p is not None and q is not None else True


def gradient_check(model,cal,pool,cal_pool):
    result={}
    if model is not None:
        x=np.concatenate([z[0] for z in pool]);y=np.concatenate([z[1] for z in pool]);w=np.concatenate([z[2] for z in pool]);mean=np.average(x,axis=0,weights=w);scale=np.sqrt(np.maximum(np.average((x-mean)**2,axis=0,weights=w),1e-6));assert np.max(abs(mean-model['mean']))<1e-10 and np.max(abs(scale-model['scale']))<1e-10
        z=np.column_stack([np.ones(len(y)),(x-mean)/scale]);b=np.asarray(model['beta']);p=1/(1+np.exp(-np.clip(z@b,-30,30)));g=z.T@(w*(p-y))+np.asarray([1e-6]+[10.]*9)*b;result['base_max_gradient']=float(np.max(abs(g)));assert result['base_max_gradient']<1e-5
    if cal is not None:
        x=np.concatenate([z[0] for z in cal_pool]);y=np.concatenate([z[1] for z in cal_pool]);w=np.concatenate([z[2] for z in cal_pool]);z=np.column_stack([np.ones(len(y)),x]);b=np.asarray(cal['beta']);p=1/(1+np.exp(-np.clip(z@b,-30,30)));g=z.T@(w*(p-y))+np.array([1e-6,10.])*b
        if b[1]<=1e-10 and g[1]>=0:g[1]=0
        result['calibration_max_projected_gradient']=float(np.max(abs(g)));assert result['calibration_max_projected_gradient']<1e-3
    return result


def main():
    run.verify();all_stats={};all_gradients={};total_rows=0
    for stage in [1,2]:
        manifest=json.loads((run.OUT/f'stage{stage}_manifest.json').read_text());assert manifest['freeze_sha256']==core.digest(run.OUT/'freeze.json')
        for field,suffix in [('training_sha256','training'),('scores_sha256','scores'),('final_sha256','final')]:assert manifest[field]==core.digest(run.PRIVATE/f'stage{stage}_{suffix}.json')
        info={kind:{s:[] for s in ['H','L']} for kind in ['base','calibration']};pools={s:deque(maxlen=252) for s in ['H','L']};cal_pools={s:deque(maxlen=252) for s in ['H','L']}
        streams=[read_days(run.base.PRIVATE/'prequential_scores.json'),read_days(run.PRIVATE/f'stage{stage}_training.json'),read_days(run.PRIVATE/f'stage{stage}_scores.json')]
        if stage==2:streams.append(read_days(run.PRIVATE/'stage1_scores.json'))
        checked=0;days_checked=0
        for group in zip(*streams,strict=True):
            original,training,scored=group[:3];previous=group[3] if stage==2 else None;assert original['day']==training['day']==scored['day'];assert original['end']<run.FINAL;assert len(original['candidates'])==len(training['candidates'])==len(scored['candidates']);days_checked+=1
            for side in ['H','L']:
                indices=np.array([i for i,r in enumerate(original['candidates']) if r['side']==side],int);stops=indices if stage==1 else np.array([i for i in indices if stop1(previous['candidates'][i],original['end'])],int);pos=np.searchsorted(stops,indices,side='right');valid=pos<len(stops);nxt={int(i):(int(stops[p]) if ok else None) for i,p,ok in zip(indices,pos,valid)}
                if original['target_known']:assert np.all(np.diff([original['candidates'][i]['y'] for i in indices])>=0),'Observed-record capture labels must be monotone'
                for i in indices:
                    src=original['candidates'][i];t=training['candidates'][i];r=scored['candidates'][i];j=nxt[int(i)];expected_y=None if not original['target_known'] else (original['candidates'][j]['y'] if j is not None else 0)
                    assert t['y']==r['y']==expected_y and t['continuation_index']==r['continuation_index']==j
                    assert t['p_emit']==r['p_emit']==src['probability'] and t['features']==r['features']==src['features']
                    assert t['emit_metadata']==r['emit_metadata']=={k:src.get(k) for k in ['base_cutoff','base_latest_end','calibration_cutoff','calibration_latest_end']}
                    for field in ['side','emitted_at','center','current_close']:assert t[field]==r[field]==src[field]
                    if stage==2:assert t['q1_probability']==r['q1_probability']==previous['candidates'][i]['probability']
                    for prefix,score in [('base',r['raw']),('calibration',r['probability'])]:
                        if score is not None:assert r[prefix+'_latest_end']<r[prefix+'_cutoff']<=r['emitted_at']
                    checked+=1
                if not original['target_known']:continue
                for kind in ['base','calibration']:
                    rr=[scored['candidates'][i] for i in indices if scored['candidates'][i]['y'] is not None and (scored['candidates'][i]['features'] is not None if kind=='base' else scored['candidates'][i]['raw'] is not None)]
                    if not rr:continue
                    info[kind][side].append(dict(day=original['day'],end=original['end'],rows=len(rr),positive=any(r['y']==1 for r in rr),negative=any(r['y']==0 for r in rr)))
                    y=np.array([r['y'] for r in rr],float);w=np.full(len(rr),1/len(rr))
                    if kind=='base':pools[side].append((np.array([r['features'] for r in rr]),y,w))
                    else:
                        p=np.clip([r['raw'] for r in rr],.001,.999);cal_pools[side].append((np.log(p/(1-p)),y,w))
        fits=json.loads((run.PRIVATE/f'stage{stage}_fits.json').read_text());final=json.loads((run.PRIVATE/f'stage{stage}_final.json').read_text())
        for fit in fits+[dict(cutoff=run.FINAL,meta=final['meta'])]:
            cutoff=fit['cutoff']
            for side in ['H','L']:
                for kind in ['base','calibration']:
                    pool=[d for d in info[kind][side] if d['end']<cutoff][-252:];m=fit['meta'][side][kind];assert m['fit_days']==[d['day'] for d in pool] and m['latest_end']==max((d['end'] for d in pool),default=None)
                    if 'weight_total' in m:assert abs(m['weight_total']-len(pool))<1e-8
                    for key,field in [('rows','rows'),('positive_days','positive'),('negative_days','negative')]:
                        if key in m:assert m[key]==sum(d[field] for d in pool)
        all_gradients[stage]={s:gradient_check(final['models'][s]['base'],final['models'][s]['calibration'],pools[s],cal_pools[s]) for s in ['H','L']};all_stats[stage]=dict(days=days_checked,label_rows=checked,monthly_pools=len(fits));total_rows+=checked;print('I06 audit stage',stage,all_stats[stage],all_gradients[stage],flush=True)
    # Replay all 2026 scores and the first-stop state; no 2026 targets enter scoring.
    final={k:json.loads((run.PRIVATE/f'stage{k}_final.json').read_text()) for k in [1,2]};source=json.loads((run.base.PRIVATE/'scored2026.json').read_text());archived=json.loads((run.PRIVATE/'scores2026.json').read_text());rows=json.loads((run.PRIVATE/'signals2026.json').read_text());rowmap={(r['day'],r['method']):r for r in rows};assert len(rowmap)==620;emissions=0;modes={};queries={}
    for d,stored in zip(source,archived,strict=True):
        one=run.base.score_day(run.prediction_day(d),final[1]['models'],final[1]['meta']);two=run.base.score_day(run.prediction_day(d,one),final[2]['models'],final[2]['meta']);assert two==stored and not any(k in two for k in ['target','first','target_known']) and all(r['y'] is None and 'continuation_index' not in r for r in two['candidates'])
        # Separate first-crossing evaluation of the declared fallback ladder.
        selected={}
        for r in two['candidates']:
            side=r['side']
            if side in selected or r['emitted_at']>d['end']-3600:continue
            p=r['p_emit'];q2=r['probability'];q1=r['q1_probability']
            if r['emitted_at']==d['end']-3600:take=True;mode='terminal'
            elif p is not None and q2 is not None:take=p>=q2;mode='comparison2'
            elif p is not None and q1 is not None:take=p>=q1;mode='fallback1'
            else:take=True;mode='fallback0'
            queries[mode]=queries.get(mode,0)+1
            if take:selected[side]=(r,mode);modes[mode]=modes.get(mode,0)+1
        output=rowmap[(d['day'],'continuation2')]['signals'];assert set(output)==set(selected) and len(output)<=2
        for side,(original,mode) in selected.items():
            signal=output[side];assert signal['center']==original['center'] and signal['emitted_at']==original['emitted_at'] and signal['decision_mode']==mode
        for method in run.METHODS:
            entry=rowmap[(d['day'],method)];out=entry['signals'];assert len(out)<=2;emissions+=len(out);assert entry['minute_clock_certifiable']==(d['first1m'] is not None)
            for side,s in out.items():
                payload=s['emission_payload'];assert not any(k in payload for k in ['y','target','first','continuation_index','target_known']);assert hashlib.sha256(json.dumps(payload,sort_keys=True,allow_nan=False).encode()).hexdigest()==s['emission_payload_sha256'];assert abs(s['current_close']-s['center'])<=20+1e-8 and s['emitted_at']<=d['end']-3600
                j=0 if side=='H' else 1;hit=bool(d['target_known'] and abs(s['center']-d['target'][j])<=20+1e-8);assert s['hit']==hit and s['strict_hit']==bool(hit and d['first'][j]>s['emitted_at'])
                first1=None if d['first1m'] is None else d['first1m'][j];assert s['first1m_bar_start']==first1 and s['minute_clock_certifiable']==(first1 is not None) and s['strict1m_hit']==bool(hit and first1 is not None and first1>s['emitted_at'])
    evaluation=json.loads((run.OUT/'evaluation.json').read_text());assert modes==evaluation['emissions_by_mode'] and queries==evaluation['pre_emission_queries_by_mode']
    for method,m in evaluation['results'].items():
        rr=[r for r in rows if r['method']==method];assert len(rr)==155
        for k,v in m['captures'].items():assert v==sum(run.base.metrics.value(r,k) for r in rr)
        flags=[{s:bool(r['signals'].get(s,{}).get('strict1m_hit',False)) for s in ['H','L']} for r in rr];minute=dict(H=sum(f['H'] for f in flags),L=sum(f['L'] for f in flags),joint=sum(f['H'] and f['L'] for f in flags),union=sum(f['H'] or f['L'] for f in flags));assert m['minute_clock_all_days']==minute and m['minute_clock_certifiable_days']==sum(d['first1m'] is not None for d in source)
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_streamed_return_labels_pools_final_gradients_and_2026_replay',stage_statistics=all_stats,final_gradient_checks=all_gradients,total_training_labels_checked=total_rows,all2026_predictions_replayed=True,emissions_checked=emissions,modes_verified=True,strict5m_and_strict1m_checked=True,minute_uncertified_dates=[d['day'] for d in source if d['first1m'] is None],minute_certification_shared_with_audited_I05_source=True,shared_prediction_math=True,no_supplier_or_live_certification=True,audit_sha256=core.digest(Path(__file__))))
    print('I06 audit PASS',emissions,modes,flush=True)


if __name__=='__main__':main()
