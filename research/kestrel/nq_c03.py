"""Frozen descriptive C03 event census; no predictive fit or STDV calculation."""
import argparse
import json
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n14 as n14
from .nq_q01_cases import cases
from .nq_c03_source import ReferenceIndex
from .nq_c03_events import EventBook,window_status,matched_days

OUT=core.ROOT/'research/kestrel/nq_c03_20261126';PRIVATE=core.ROOT/'data/databento/nq_c03_20261126'
PROTOCOL=core.ROOT/'docs/NQ_C03_H1_H4_CONFLUENCE_PROTOCOL.md'
COMPONENTS=['A1','A4','B_bar','C1','C4','C']

def register():
    n14.verify();files=[Path(__file__),Path(__file__).with_name('nq_c03_events.py'),Path(__file__).with_name('nq_c03_source.py'),Path(__file__).with_name('c03_pilot_acceptance.json'),PROTOCOL,core.DATA,core.CAL,n14.OUT/'manifest.json']
    core.save(OUT/'freeze.json',dict(registered_at=pd.Timestamp.now(tz='UTC').isoformat(),status='before_C03_real_event_counts',sha256={str(p):core.digest(p) for p in files},source_acceptance_cases_from='D:/Projets/nq_globex_extreme_lab/research/pilot_c03_review_cases.json',new_level_models=0,completed_level_evaluations=43,N18='paused; no real fit/score/worker',STDV='pending user convention; not executed'))

def verify():
    n14.verify()
    for p,sha in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==sha,p

def window(frame,anchor,start,end):
    z=frame[(frame.t>=anchor-1800)&(frame.t<=anchor+1800)]
    truncated=bool(anchor-1800<start+300 or anchor+1800>end)
    basic=bool(not truncated and len(z) and z.bar_observed.all())
    status={k:window_status(z[k].to_numpy(),truncated) for k in COMPONENTS}
    hits=z[z.C==1];first_id=int(hits.iloc[0].event_id) if len(hits) else -1
    unavailable={str(h):sorted(set(str(v) for v in z.loc[~z[f'reference{h}_known'],f'reference{h}_bucket'])) for h in [1,4]}
    return dict(**status,basic=basic,truncated=truncated,left_truncated=bool(anchor-1800<start+300),right_truncated=bool(anchor+1800>end),observed_slots=int(z.bar_observed.sum()),expected_slots=len(z),unknown_C_slots=int((z.C==-1).sum()),open_position_unknown_slots=int((z.B_bar==-1).sum()),unavailable_reference_buckets=unavailable,first_event_id=first_id)

def clock_for(day,wall):
    d=pd.Timestamp(day);h,m=map(int,wall.split(':'))
    if h>=18:d-=pd.Timedelta(days=1)
    return (d+pd.Timedelta(hours=h,minutes=m)).tz_localize('America/New_York').timestamp()

def prepare():
    verify();cc={c['day']:c for c in cases() if c['clock']=='00:00'}
    d=pd.read_parquet(core.DATA);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)]);a=a[np.argsort(a[:,0],kind='stable')];del d
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);refs=ReferenceIndex(a,cal)
    frames={};spans={};events=[];event_lookup={};case_rows=[];snapshots=[];offcalendar_targets=0
    for i,(day,z) in enumerate(cal.groupby('session',sort=True)):
        c=cc[day];start=float(z.s.min());end=float(z.e.max());expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]);spans[day]=(start,end)
        source=refs.bycontract.get(int(c['contract'])) if c['contract'] is not None else None
        source=np.empty((0,8)) if source is None else source[np.searchsorted(source[:,0],start):np.searchsorted(source[:,0],end)]
        lookup={float(r[0]):r for r in source};book=EventBook(core.stamp(day,'00:00'),c['scale']);records=[]
        for stamp in expected:
            t=float(stamp);raw=lookup.get(t);bar=None
            if raw is not None and np.isfinite(raw).all() and raw[7]<=t+300 and raw[3]>=max(raw[2],raw[5]) and raw[4]<=min(raw[2],raw[5]):bar=raw[[2,3,4,5]]
            levels={h:refs.get(h,t,c['contract']) for h in [1,4]}
            buckets={h:refs.selected(h,t) for h in [1,4]}
            for r in book.step(t,bar,levels):
                side=0 if r['side']=='H' else 1;target_end=float(c['first'][side]+300) if c['target_known'] else None
                r.update(day=day,cohort=core.cohort(day),target_known=c['target_known'],near_extreme=-1 if target_end is None else int(abs(r['t']-target_end)<=1800),reference1_known=levels[1] is not None,reference4_known=levels[4] is not None,reference1_bucket=buckets[1]['bucket'] if buckets[1] else None,reference4_bucket=buckets[4]['bucket'] if buckets[4] else None)
                records.append(r)
        book.cancel(end,'session_end');f=pd.DataFrame(records);frames[day]={s:f[f.side==s].reset_index(drop=True) for s in ['H','L']}
        for event in book.events:
            event['day']=day;events.append(event);event_lookup[(day,event['id'])]=event
        for clock in ['18:00','00:00']:
            cut=core.stamp(day,clock);confirmed=[e for e in book.events if e['status']=='confirmed' and e['available_at']<=cut]
            snapshots.append(dict(day=day,clock=clock,cutoff=cut,current_day_A1_confirmed=sum(e['horizon']==1 for e in confirmed),current_day_A4_confirmed=sum(e['horizon']==4 for e in confirmed),latest_confirmation=max((e['available_at'] for e in confirmed),default=None),reference_known={str(h):refs.get(h,cut,c['contract']) is not None for h in [1,4]},O00_bar_known=False,C_using_true_midnight_open_available=False,note='current-session prefix only; not a retrospective feature from final extrema'))
        for j,side in enumerate(['H','L']):
            entry=dict(day=day,cohort=core.cohort(day),side=side,target_known=c['target_known'],anchor=None,wall=None,status=None,price_errors=None,timing=None)
            if c['target_known']:
                anchor=float(c['first'][j]+300);wall=pd.Timestamp(anchor,unit='s',tz='UTC').tz_convert('America/New_York').strftime('%H:%M');summary=window(frames[day][side],anchor,start,end)
                entry.update(anchor=anchor,wall=wall,status=summary)
                if anchor not in set(f.t):offcalendar_targets+=1
                if summary['first_event_id']>=0:
                    e=event_lookup[(day,summary['first_event_id'])];target=c['target'][j];entry['price_errors']={k:float(e[field]-target) for k,field in [('sweep_wick','wick'),('confirmation_close','confirmation_close'),('reference','reference')]};entry['timing']='before_extreme_bar' if e['available_at']<=anchor-300 else 'within_extreme_bar' if e['available_at']<=anchor else 'after_extreme_bar'
            case_rows.append(entry)
        if i%200==0:print('C03 sessions',i+1,flush=True)
    matched=[]
    by_case={(r['day'],r['side']):r for r in case_rows}
    for case in case_rows:
        if not case['target_known']:continue
        day=case['day'];side=case['side'];wall=case['wall'];candidates=[];window_cache={}
        for other in cc:
            if other==day or other[:7]!=day[:7]:continue
            r=by_case[(other,side)];point=clock_for(other,wall);f=frames[other][side];s,e=spans[other];w=window(f,point,s,e);window_cache[other]=w
            candidates.append(dict(day=other,clock_exists=bool(np.any(f.t==point)),outcome_known=r['target_known'],ordinary=bool(r['target_known'] and abs(point-r['anchor'])>1800),basic=w['basic']))
        controls=matched_days(day,case['status']['basic'],candidates);matched.append(dict(day=day,side=side,case_C=case['status']['C'],controls=[dict(day=d,C=window_cache[d]['C']) for d in controls]))
    PRIVATE.mkdir(parents=True,exist_ok=True);opportunities=pd.concat([f for byside in frames.values() for f in byside.values()],ignore_index=True)
    for col in ['day','side','cohort']:opportunities[col]=opportunities[col].astype('category')
    for col in COMPONENTS+['near_extreme']:opportunities[col]=opportunities[col].astype('int8')
    destination=PRIVATE/'opportunities.parquet';assert not destination.exists();opportunities.to_parquet(destination,index=False)
    core.save(PRIVATE/'events.json',events);core.save(PRIVATE/'extreme_windows.json',case_rows);core.save(PRIVATE/'matched_controls.json',matched)
    core.save(PRIVATE/'publication_snapshots.json',snapshots)
    core.save(OUT/'run.json',dict(sessions=len(cc),extreme_cases=len(case_rows),opportunities=len(opportunities),events=len(events),known_targets=sum(c['target_known'] for c in cc.values()),offcalendar_first_extreme_bars=offcalendar_targets,reference_cache_entries=len(refs.cache),source_sha256=core.digest(core.DATA),opportunities_sha256=core.digest(destination),freeze_sha256=core.digest(OUT/'freeze.json'),no2025plus_source=True,STDV_not_executed=True,N18_not_fitted=True))
    print('C03 census complete',len(cc),len(events),flush=True)

def ratio_ci(days,numerators,denominators):
    days=list(days);num=np.array(numerators,float);den=np.array(denominators,float)
    if not len(days) or den.sum()==0:return dict(numerator=int(num.sum()),denominator=int(den.sum()),rate=None,ci95=None)
    weeks={};ids=[]
    for day in days:
        iso=pd.Timestamp(day).isocalendar();key=(iso.year,iso.week)
        if key not in weeks:weeks[key]=len(weeks)
        ids.append(weeks[key])
    ids=np.array(ids);nw=len(weeks);ns=np.bincount(ids,weights=num,minlength=nw);ds=np.bincount(ids,weights=den,minlength=nw);rng=np.random.default_rng(26011)
    boot=((rng.integers(nw,size=(2000,(nw+3)//4))[:,:,None]+np.arange(4))%nw).reshape(2000,-1)[:,:nw];sden=ds[boot].sum(axis=1);snum=ns[boot].sum(axis=1);values=snum[sden>0]/sden[sden>0]
    return dict(numerator=int(num.sum()),denominator=int(den.sum()),rate=float(num.sum()/den.sum()),ci95=np.quantile(values,[.025,.975]).tolist() if len(values) else None)

def report():
    verify();case_rows=json.loads((PRIVATE/'extreme_windows.json').read_text());events=json.loads((PRIVATE/'events.json').read_text());matched=json.loads((PRIVATE/'matched_controls.json').read_text());opps=pd.read_parquet(PRIVATE/'opportunities.parquet');tables={};matrix={};controls={}
    for cohort in ['initial','validation','evaluation']:
        for side in ['H','L']:
            key=cohort+'/'+side;rr=[r for r in case_rows if r['cohort']==cohort and r['side']==side];days=[r['day'] for r in rr];statuses=[r['status']['C'] if r['status'] is not None else -1 for r in rr]
            tables[key]=dict(sessions=len(rr),target_known=sum(r['target_known'] for r in rr),components={k:{str(v):sum((r['status'][k] if r['status'] is not None else -1)==v for r in rr) for v in [1,0,-1]} for k in COMPONENTS},global_verified_presence=ratio_ci(days,[int(s==1) for s in statuses],[1]*len(rr)),conditional_presence=ratio_ci(days,[int(s==1) for s in statuses],[int(s>=0) for s in statuses]),truncated=sum(r['status'] is not None and r['status']['truncated'] for r in rr),timing=dict(Counter(r['timing'] for r in rr if r['timing'] is not None)),price_errors={})
            for field in ['sweep_wick','confirmation_close','reference']:
                values=[r['price_errors'][field] for r in rr if r['price_errors'] is not None];tables[key]['price_errors'][field]=dict(n=len(values),signed_mean=float(np.mean(values)) if values else None,MAE=float(np.mean(np.abs(values))) if values else None,within20=sum(abs(v)<=20+1e-8 for v in values),abs_quantiles=np.quantile(np.abs(values),[.25,.5,.75,.9]).tolist() if values else [])
            z=opps[(opps.cohort==cohort)&(opps.side==side)];component_tables={}
            for field in COMPONENTS:
                tab={f'{a}/{b}':int(((z[field]==a)&(z.near_extreme==b)).sum()) for a in [1,0,-1] for b in [1,0,-1]};component_tables[field]=tab
            p=z.assign(TP=((z.C==1)&(z.near_extreme==1)).astype(int),FP=((z.C==1)&(z.near_extreme==0)).astype(int),FN=((z.C==0)&(z.near_extreme==1)).astype(int),TN=((z.C==0)&(z.near_extreme==0)).astype(int),near=(z.near_extreme==1).astype(int),known=(z.near_extreme>=0).astype(int),Cpositive=(z.C==1).astype(int));daily=p.groupby('day',observed=True).agg(TP=('TP','sum'),FP=('FP','sum'),FN=('FN','sum'),TN=('TN','sum'),near=('near','sum'),known=('known','sum'),Cpositive=('Cpositive','sum')).reset_index()
            precision=ratio_ci(daily.day,daily.TP,daily.TP+daily.FP);base=ratio_ci(daily.day,daily.TP+daily.FN,daily.TP+daily.FP+daily.FN+daily.TN)
            matrix[key]=dict(opportunities=len(z),tables=component_tables,C_precision_on_verified_labels=precision,base_near_prevalence=base,base_all_known_target_clocks=ratio_ci(daily.day,daily.near,daily.known),clock_sensitivity=ratio_ci(daily.day,daily.TP,daily.TP+daily.FN),clock_specificity=ratio_ci(daily.day,daily.TN,daily.TN+daily.FP),enrichment=None if precision['rate'] is None or not base['rate'] else precision['rate']/base['rate'],verified_success_over_all_C=ratio_ci(daily.day,daily.TP,daily.Cpositive))
            mm=[r for r in matched if r['side']==side and core.cohort(r['day'])==cohort];pairs=[(r['case_C'],c['C']) for r in mm for c in r['controls'] if r['case_C']>=0 and c['C']>=0]
            controls[key]=dict(extremes_with_known_target=len(mm),controls_available=dict(Counter(str(len(r['controls'])) for r in mm)),verifiable_pairs=len(pairs),case_presence=float(np.mean([a for a,b in pairs])) if pairs else None,control_presence=float(np.mean([b for a,b in pairs])) if pairs else None,note='matched retrospective sample; repeated controls correlated, not population precision or independent prediction')
    attempt_summary={}
    for side in ['H','L']:
        ee=[r for r in events if r['side']==side];attempt_summary[side]=dict(status=dict(Counter(r['status'] for r in ee)),B_sweep_among_attempts={str(v):sum(r['B_sweep']==v for r in ee) for v in [-1,0,1]},B_sweep_among_confirmations={str(v):sum(r['B_sweep']==v and r['status']=='confirmed' for r in ee) for v in [-1,0,1]},dual_sweep_attempts=sum(r['dual_sweep_bar'] for r in ee))
    output=dict(status='descriptive_retrospective_not_fixed_midnight_prediction',extreme_table=tables,all_opportunities=matrix,matched_controls=controls,attempts=attempt_summary,run_sha256=core.digest(OUT/'run.json'),STDV='not counted, convention pending',N18='no real fit',level_evaluation_count=43)
    core.save(OUT/'evaluation.json',output)
    text='# C03 : sweeps H1/H4 et position face àl’open minuit\n\nComptage descriptif figé,NQ2017–2024,2065dates,deux côtés ; aucun modèle ou score2026. C1=A1confirméETBsursonpropre sweep,C4idem,C=C1OUC4. O00_bar n’est connu qu’à00:05 ; cette confluence n’est donc pas une feature de prévision fixe à00:00. Les événements tardifs peuvent reconnaître l’extrême.\n\n## Tableau1 — par extrême/journée\n\n|Cohorte/côté|Dates|Cible connue|C présente|C absente vérifiable|Indéterminée|Présence/toutes dates|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for k,v in tables.items():n=v['components']['C'];text+=f"|{k}|{v['sessions']}|{v['target_known']}|{n['1']}|{n['0']}|{n['-1']}|{100*v['global_verified_presence']['rate']:.2f} %|\n"
    text+='\nUne absence non observable reste inconnue ; une présence vérifiée reste vraie même si la fenêtre est incomplète. A1/A4/B_bar et B_sweep ont des dénominateurs distincts dans evaluation.json.\n\n## Tableau2 — toutes opportunités5min\n\n|Cohorte/côté|Horloges|TP|FP descriptifs|FN|TN|Précision vérifiable|Prévalence de base|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for k,v in matrix.items():tab=v['tables']['C'];pr=v['C_precision_on_verified_labels']['rate'];base=v['base_near_prevalence']['rate'];text+=f"|{k}|{v['opportunities']}|{tab['1/1']}|{tab['1/0']}|{tab['0/1']}|{tab['0/0']}|{100*pr:.2f} %|{100*base:.2f} %|\n" if pr is not None and base is not None else f"|{k}|{v['opportunities']}|{tab['1/1']}|{tab['1/0']}|{tab['0/1']}|{tab['0/0']}|NA|NA|\n"
    text+='\nFP=pas de premier extrême proche dans la fenêtre rétrospective±30min, pas perte d’un trade. Vérités inconnues et Cindéterminées ont leurs cases séparées ; aucune fusion avec fauxpositif certain. IC descriptifs par blocs4semaines dans le JSON.\n\n## Témoins mêmes heures\n\n'
    for k,v in controls.items():text+=k+' : '+json.dumps(v,ensure_ascii=False)+'.\n\n'
    text+='Les prix de mèche initiale, extrême observé pendant confirmation, clôture de confirmation et référence ne sont pas interchangeables. Les erreurs et délais du premier événement Cde chaque fenêtre sont archivés ; aucun événement n’est choisi comme le meilleur près de la vérité. Les bandes prix±20et la fenêtretemps±30min sont distinctes. STDV reste en attente de convention ; N18 non exécuté. Aucune majorité présupposée, aucune activationR2, aucune conclusion d’impossibilitéuniverselle.\n'
    with (core.ROOT/'docs/NQ_C03_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({k:v['components']['C'] for k,v in tables.items()},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','report']);a=p.parse_args();globals()[a.action]()
