"""Observable record catalogue; hindsight support diagnostic, never a policy."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as run
from . import nq_n01 as core
from .nq_i02_rejection_feasibility import summarize


def catalogue(rows,expected,pub_end,day):
    by={}
    for row in rows:
        t=float(row[0]);assert t not in by,'duplicate slot within selected contract'
        by[t]=row
    result={'records':[],'all_closes':[]};high=None;low=None;broken=False;missing=0;complete=0
    for t in expected:
        emission=float(t+300)
        if emission>pub_end:break
        row=by.get(float(t))
        valid=row is not None and np.isfinite(row).all() and row[7]==emission and row[6]>=0 and row[3]>=max(row[2],row[5]) and row[4]<=min(row[2],row[5]) and row[3]>=row[4]
        if not valid:broken=True;missing+=1
        if broken:continue
        complete+=1;h=float(row[3]);l=float(row[4]);new_h=high is None or h>high;new_l=low is None or l<low
        high=h if high is None else max(high,h);low=l if low is None else min(low,l)
        for side,center,new in [('H',high,new_h),('L',low,new_l)]:
            candidate=dict(day=day,side=side,time=emission,current_close=float(row[5]),center=center,horizon=0,event_id=f'{day}:{int(t)}:{side}')
            result['all_closes'].append(candidate)
            if new:result['records'].append(dict(candidate))
    return result,dict(expected_slots_before_cutoff=int(sum(t+300<=pub_end for t in expected)),complete_prefix_closes=complete,missing_or_invalid_slots=missing,prefix_broken=broken)


def main():
    run.verify();out=core.ROOT/'research/kestrel/nq_i03_support_2026_r1';out.mkdir(exist_ok=True)
    protocol=core.ROOT/'docs/NQ_I03_OBSERVABLE_SUPPORT_DIAGNOSTIC_PROTOCOL.md'
    core.save(out/'freeze.json',dict(script_sha256=core.digest(Path(__file__)),protocol_sha256=core.digest(protocol),source_cases_sha256=core.digest(run.PRIVATE/'events2026.json'),status='descriptive_reused2026_no_fit',revision='r0 serialization failure: numpy int64 coverage count; explicit int conversion only, no rule or threshold change; failed outputs preserved separately'))
    days=json.loads((run.PRIVATE/'events2026.json').read_text());assert len(days)==155
    d=pd.read_parquet(run.source.base26.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)])
    cal=pd.read_csv(run.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    slots={day:np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()]) for day,z in cal.groupby('session',sort=True)}
    allrows={'records':[],'all_closes':[]};coverage=[]
    for day in days:
        expected=slots[day['day']];b=a[(a[:,1]==day['contract'])&np.isin(a[:,0],expected)];b=b[np.argsort(b[:,0],kind='stable')]
        rows,quality=catalogue(b,expected,day['end']-3600,day['day']);coverage.append(dict(day=day['day'],target_known=day['target_known'],**quality))
        for name in allrows:allrows[name].extend(rows[name])
    results={name:dict(with_current_distance20=summarize(days,rows,True),without_current_distance_filter=summarize(days,rows,False)) for name,rows in allrows.items()}
    output=dict(status='hindsight_support_NOT_forecast',sessions=155,unknown_targets=sum(not d['target_known'] for d in days),days_prefix_broken=sum(d['prefix_broken'] for d in coverage),days_without_any_complete_prefix=sum(d['complete_prefix_closes']==0 for d in coverage),known_targets_prefix_broken=sum(d['prefix_broken'] and d['target_known'] for d in coverage),coverage=coverage,results=results)
    core.save(out/'results.json',output)
    text='# Support observable 2026 : diagnostic oracle, pas une prévision\n\n155 séances, cinq cibles inconnues en échec. Sources et règles figées avant ce comptage ; 2026 réutilisé. Cutoff fin de séance moins 60 minutes.\n\n| Catalogue | Proximité close-centre | Candidats admissibles | H | L | Joint | Union | H futur | L futur | Joint futur | Union future |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for name,reading in results.items():
        for key,value in reading.items():
            c=value['counts'];near=key=='with_current_distance20';n=value['candidates_within_current20'] if near else value['total_candidates']
            text+='|'+name+'|'+('≤20' if near else 'sans filtre')+'|'+str(n)+'|'+'|'.join(str(c[k])+'/155' for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union'])+'|\n'
    text+=f"\nPréfixe rompu avant cutoff : {output['days_prefix_broken']} dates, dont {output['known_targets_prefix_broken']} à cible connue ; aucun préfixe complet : {output['days_without_any_complete_prefix']}. Ces journées restent au dénominateur. Une cible finale inconnue n'interdit pas rétroactivement les candidats observables.\n\n"
    text+='Les catégories passé/futur/frontière et les délais du premier choix oracle sont détaillés ci-dessous. Plusieurs catégories peuvent exister le même jour ; elles ne forment pas une partition. Une capture proche d’un record connu est une reconnaissance ; la première occurrence strictement future est séparée. Ces plafonds ne sélectionnent aucune politique exécutable et ne prouvent pas qu’un modèle saura choisir les bons événements. Aucun fit ni recherche de délai, aucun changement de largeur ou du cap de deux signaux.\n\n'
    for name,value in results.items():text+=name+' : '+json.dumps(value,ensure_ascii=False)+'\n\n'
    with (core.ROOT/'docs/NQ_I03_SUPPORT_DIAGNOSTIC_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({name:{key:r['counts'] for key,r in value.items()} for name,value in results.items()},flush=True)


if __name__=='__main__':main()
