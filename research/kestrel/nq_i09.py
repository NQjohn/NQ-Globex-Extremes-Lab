"""Two causal side clocks, one controlled full/future modal contrast."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i07 as source
from . import nq_i08 as previous
from . import nq_n01 as core
from .nq_i09_policy import clocks,publication,fit_actions,emit_side
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_i09_asynchronous_pre2026'
PRIVATE=core.ROOT/'data/databento/nq_i09_asynchronous_pre2026'
PROTOCOL=core.ROOT/'docs/NQ_I09_ASYNCHRONOUS_FUTURE_OBJECTIVE_PROTOCOL.md'


def snapshots(rows,expected,pubs,end,scale):
    # Each side is built independently, never gated by the later side's prefix.
    return [dict(published=False,reason='missing_clock') if pub is None else source.prefix_snapshot(rows,expected,pub,end,scale) for pub in pubs]


def emit_day(day,actions,version):
    result={m:[None,None] for m in ['C','F']};reasons=[None,None]
    # Iterate actual available publication order. Inputs to emit_side contain no
    # labels and no snapshot for the other side.
    for j in sorted(range(2),key=lambda j:float('inf') if day['pubs'][j] is None else day['pubs'][j]):
        emitted,status=emit_side(day['day'],j,day['pubs'][j],day['contract'],day['snapshots'][j],day['scale'],actions,version)
        reasons[j]=status
        for m in result:result[m][j]=emitted[m]
    return result,reasons


def metric(day,signals,clock):
    first=day['first'] if clock==5 else day['first1m']
    hit=[bool(signals[j] is not None and day['target_known'] and abs(signals[j]['payload']['center']-day['target'][j])<=20+1e-8) for j in range(2)]
    future=[bool(hit[j] and first is not None and first[j]>signals[j]['payload']['publication']) for j in range(2)]
    return dict(H=int(hit[0]),L=int(hit[1]),joint=int(all(hit)),union=int(any(hit)),strict_H=int(future[0]),strict_L=int(future[1]),strict_joint=int(all(future)),strict_union=int(any(future)))


def register():
    previous.verify();OUT.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True)
    paths=[Path(__file__),Path(__file__).with_name('nq_i09_policy.py'),Path(__file__).with_name('test_nq_i09.py'),PROTOCOL,source.OUT/'freeze.json',previous.OUT/'freeze.json',source.PRIVATE/'cases2020_2023.json',source.labels.PRIVATE/'development_events.json',source.parent.source.cache.CACHE,source.labels.source.base26.CAL]
    core.save(OUT/'freeze.json',dict(status='before_any_I09_fit_or_score',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},policies=['C','F'],clock_quantile=.25,pool=252,min_pool=120,no2026=True))


def verify():
    previous.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def build():
    verify();base=json.loads((source.PRIVATE/'cases2020_2023.json').read_text())
    history=[d for d in json.loads((source.labels.PRIVATE/'development_events.json').read_text()) if d['day']<'2024-01-01']
    assert [d['day'] for d in history]==sorted(set(d['day'] for d in history))
    df=pd.read_parquet(source.parent.source.cache.CACHE,filters=[('timestamp','<',pd.Timestamp('2024-01-01',tz='UTC'))])
    a=np.column_stack([core.epoch_seconds(df.timestamp),df.instrument_id,df[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(df.available_at)]);del df
    cal=pd.read_csv(source.labels.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);calendar={d:z for d,z in cal.groupby('session',sort=True)}
    month=None;offsets=None;clock_archive=[];days=[]
    for d in base:
        if month!=d['day'][:7]:
            month=d['day'][:7];offsets,meta=clocks(history,d['start']);clock_archive.append(dict(month=month,offsets=offsets,meta=meta))
        assert meta['cutoff']<=d['start'] and (meta['latest_end'] is None or meta['latest_end']<meta['cutoff'])
        expected=np.concatenate([np.arange(r.s,r.e,60) for r in calendar[d['day']].itertuples()]);pubs=[publication(expected,d['start'],d['end'],None if offsets is None else offsets[j]) for j in range(2)]
        b=a[(a[:,1]==d['contract'])&np.isin(a[:,0],expected)];b=b[np.argsort(b[:,0],kind='stable')];assert len(np.unique(b[:,0]))==len(b)
        snaps=snapshots(b[:,[0,2,3,4,5,6,7]],expected,pubs,d['end'],d['scale'])
        # Only now attach closed truth; same immutable target and minute
        # certification as I07, not a reconstruction from incomplete minutes.
        days.append(dict(day=d['day'],start=d['start'],end=d['end'],contract=d['contract'],scale=d['scale'],pubs=pubs,snapshots=snaps,target_known=d['target_known'],target=d['target'],first=d['first'],first1m=d['first1m'],clock_month=month))
    assert len([d for d in days if d['day']>='2021-01-01'])==775
    core.save(PRIVATE/'cases2020_2023.json',days);core.save(OUT/'clocks.json',clock_archive)
    core.save(OUT/'source_manifest.json',dict(days=len(days),case_sha256=core.digest(PRIVATE/'cases2020_2023.json'),clocks_sha256=core.digest(OUT/'clocks.json'),no2026_prices=True,minute_certification_reused_from='I07 exact same sessions and contracts',source_minutes_before2020_extracted=False))
    print('I09 build complete',len(days),'side snapshots',sum(s['published'] for d in days for s in d['snapshots']),flush=True)


def prepare():
    verify();manifest=json.loads((OUT/'source_manifest.json').read_text());assert manifest['case_sha256']==core.digest(PRIVATE/'cases2020_2023.json');assert manifest['clocks_sha256']==core.digest(OUT/'clocks.json')
    days=json.loads((PRIVATE/'cases2020_2023.json').read_text());assert [d['day'] for d in days]==sorted(set(d['day'] for d in days)) and days[-1]['day']<'2024-01-01'
    rows=[];archive=[];month=None;version=core.digest(OUT/'freeze.json')
    for d in days:
        if month!=d['day'][:7]:
            month=d['day'][:7];actions,meta=fit_actions(days,d['start']);archive.append(dict(month=month,actions=actions,meta=meta));print('I09',month,meta['pool_total'],meta['future_reward_donors'],flush=True)
        assert meta['cutoff']<=d['start'] and (meta['latest_end'] is None or meta['latest_end']<meta['cutoff'])
        emitted,reasons=emit_day(d,actions,version)
        for method,signals in emitted.items():rows.append(dict(day=d['day'],method=method,signals=signals,reasons=reasons,metrics5m=metric(d,signals,5),metrics1m=metric(d,signals,1)))
    core.save(PRIVATE/'actions.json',archive);core.save(PRIVATE/'predictions2020_2023.json',rows)
    val=[r for r in rows if r['day']>='2021-01-01'];results={}
    for method in ['C','F']:
        rr=[r for r in val if r['method']==method];assert len(rr)==775
        results[method]=dict(n=775,signals=sum(s is not None for r in rr for s in r['signals']),side_absences=sum(s is None for r in rr for s in r['signals']),side_common_reference=sum(s is not None and s['payload']['status']=='common_side_reference' for r in rr for s in r['signals']),counts5m={k:sum(r['metrics5m'][k] for r in rr) for k in rr[0]['metrics5m']},counts1m={k:sum(r['metrics1m'][k] for r in rr) for k in rr[0]['metrics1m']})
    paired=contrast([{**r,'strict_joint':r['metrics1m']['strict_joint']} for r in val if r['method']=='F'],[{**r,'strict_joint':r['metrics1m']['strict_joint']} for r in val if r['method']=='C'])
    passed=paired['delta_rate']>=.03 and paired['ci95'][0]>0
    core.save(OUT/'evaluation_pre2026.json',dict(results=results,paired_strict_joint1m=paired,gate_passed=passed,no2026_model_score=True,freeze_sha256=version))
    report='# I09 : deux horaires causaux, récompense complète ou future\n\n775 séances 2021–2023 réutilisées, absences et inconnues en échec.\n\n|Politique|Signaux|Joint complet|Union complète|Joint strict minute|Union stricte minute|\n|---|---:|---:|---:|---:|---:|\n'
    for m,r in results.items():report+=f"|{m}|{r['signals']}|{r['counts5m']['joint']}/775|{r['counts5m']['union']}/775|{r['counts1m']['strict_joint']}/775|{r['counts1m']['strict_union']}/775|\n"
    report+='\nContraste F−C : '+json.dumps(paired)+'. Porte passée : '+str(passed)+'.\n\nLes horaires changent pour les deux méthodes : ce contraste isole la récompense, pas la valeur des nouveaux horaires contre I08. Payoff futur conservateur observable : horloge non certifiée rapporte zéro sans être déclarée passée. Aucun score 2026.\n'
    with (core.ROOT/'docs/NQ_I09_PRE2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(report)
    print(results,paired,'gate',passed,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','build','prepare']);args=p.parse_args();globals()[args.action]()
