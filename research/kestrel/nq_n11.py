"""Finite direct-price support oracle, not a prediction or universal ceiling."""
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from .nq_q01_cases import cases
from .nq_q01_control import verify_sources

OUT=core.ROOT/'research/kestrel/nq_n11_20261126';PRIVATE=core.ROOT/'data/databento/nq_n11_20261126'

def support(history,current):
    # Explicit allowlist: pub/contract/clock/past only. Current final labels absent.
    cid=current['contract'];pub=current['pub'];hh=[r for r in history if r['contract']==cid and r['end']<pub]
    refs=[]
    for n in [1,5,20]:
        if len(hh)<n:continue
        selected=hh[-n:]
        for side,index,fn in [('H',0,max),('L',1,min)]:
            value=float(fn(r['target'][index] for r in selected))
            refs.append(dict(side=side,window=n,price=value,source_days=[r['day'] for r in selected],
                source_ends=[r['end'] for r in selected],contract=cid,source_kind='certified_Q01_completed_session'))
    if current['clock']=='00:00' and current['past'] is not None:
        for side,v in zip(['H','L'],current['past']):
            refs.append(dict(side=side,window='prefix',price=float(v),source_days=[current['day']],
                source_ends=[pub],contract=cid,source_kind='observed_prefix_not_final_quality_certified'))
    h=sorted(set(r['price'] for r in refs if r['side']=='H'));l=sorted(set(r['price'] for r in refs if r['side']=='L'))
    pairs=[(x,y) for x in h for y in l if x>=y]
    assert all(abs(v/.25-round(v/.25))<1e-7 for v in h+l)
    return refs,pairs

def main():
    verify_sources();cc=[c for c in cases() if c['day']<'2024-01-01'];history=[];trace=[];rows=[]
    for i in range(0,len(cc),2):
        for c in cc[i:i+2]:
            refs,pairs=support(history,c)
            # Read current target only AFTER immutable support construction.
            target=c['target'];known=c['target_known']
            hit=bool(known and any(abs(h-target[0])<=20+1e-8 and abs(l-target[1])<=20+1e-8 for h,l in pairs))
            marginal=[bool(known and any(abs(r['price']-target[j])<=20+1e-8 for r in refs if r['side']==side)) for j,side in enumerate(['H','L'])]
            row=dict(day=c['day'],clock=c['clock'],cohort=c['cohort'],target_known=known,oracle_joint=hit,oracle_marginal=marginal,
                distinct_H=len(set(r['price'] for r in refs if r['side']=='H')),distinct_L=len(set(r['price'] for r in refs if r['side']=='L')),distinct_pairs=len(pairs))
            rows.append(row);trace.append(dict(**row,publication=c['pub'],contract=c['contract'],references=refs,pairs=pairs))
        c=cc[i]
        if c['target_known']:history.append(dict(day=c['day'],contract=c['contract'],end=c['end'],target=c['target']))
    results={}
    for clock in ['18:00','00:00']:
        for group in ['initial','validation']+[str(y) for y in range(2017,2024)]:
            rr=[r for r in rows if r['clock']==clock and (r['cohort']==group or r['day'].startswith(group))]
            n=len(rr);count=sum(r['oracle_joint'] for r in rr)
            results[clock+'/'+group]=dict(n=n,oracle_joint=count,oracle_rate=count/n,unknown_targets=sum(not r['target_known'] for r in rr),
                oracle_H=sum(r['oracle_marginal'][0] for r in rr),oracle_L=sum(r['oracle_marginal'][1] for r in rr),
                no_pairs=sum(not r['distinct_pairs'] for r in rr),
                support_mean_H=float(np.mean([r['distinct_H'] for r in rr])),support_mean_L=float(np.mean([r['distinct_L'] for r in rr])),
                pair_count_quantiles_0_25_50_75_100=np.quantile([r['distinct_pairs'] for r in rr],[0,.25,.5,.75,1]).tolist())
    decision={clock:'close_fixed_library_without_selector_fit' if results[clock+'/validation']['oracle_rate']<.5 else 'selector_research_possible_not_proven' for clock in ['18:00','00:00']}
    core.save(PRIVATE/'reference_lineage.json',trace)
    core.save(OUT/'diagnostic.json',dict(status='FUTURE_SUPPORT_ORACLE_NOT_A_PREDICTION_OR_UNIVERSAL_BOUND',results=results,decision=decision,
        criterion='2021_2023_validation_oracle_joint_all775_at_least50pct_required_for_selector_research',
        source_sha256=core.digest(Path(__file__)),protocol_sha256=core.digest(core.ROOT/'docs/NQ_N11_REFERENCE_SUPPORT_PROTOCOL.md'),
        attempts_cumulative=34,new_level_methods=0,holdout_price_rows_read=0,no2024_scores_calculated=True))
    print(json.dumps({k:v for k,v in results.items() if k.endswith('/validation') or k.endswith('/initial')},indent=2));print(decision)

if __name__=='__main__':main()
