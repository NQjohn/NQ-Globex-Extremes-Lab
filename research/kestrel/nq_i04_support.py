"""One-minute observable support, oracle diagnostic only; no fitted model."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_i02 as run
from . import nq_n01 as core
from . import nq_i01 as i01
from . import nq_i04_build as build
from .nq_i02_rejection_feasibility import summarize


def candidates(values,expected,cutoff,day):
    # Columns timestamp, O,H,L,C,V,available_at. Future rows never enter the loop.
    assert len(values)==len(expected)
    result={'records':[],'all_closes':[]};high=None;low=None;broken=False;valid_slots=0;invalid_slots=0
    valid=np.isfinite(values).all(axis=1)&(values[:,6]==expected+60)&(values[:,5]>=0)&(values[:,2]>=np.maximum(values[:,1],values[:,4]))&(values[:,3]<=np.minimum(values[:,1],values[:,4]))&(values[:,2]>=values[:,3])
    for j,t in enumerate(expected):
        pub=float(t+60)
        if pub>cutoff:break
        if not valid[j]:broken=True;invalid_slots+=1
        if broken:continue
        valid_slots+=1;v=values[j];new_h=high is None or v[2]>high;new_l=low is None or v[3]<low
        high=float(v[2]) if high is None else max(high,float(v[2]));low=float(v[3]) if low is None else min(low,float(v[3]))
        for side,center,new in [('H',high,new_h),('L',low,new_l)]:
            row=dict(day=day,side=side,time=pub,current_close=float(v[4]),center=center,horizon=0,event_id=f'{day}:{int(t)}:{side}')
            result['all_closes'].append(row)
            if new:result['records'].append(dict(row))
    return result,valid,dict(prefix_broken=broken,complete_prefix_closes=valid_slots,invalid_or_absent_slots_before_cutoff=invalid_slots)


def summary_clock(days,rows,near,resolution):
    result=summarize(days,rows,near)
    if resolution==60:
        delays=[]
        for d in days:
            if not d['target_known']:continue
            for j,side in enumerate(['H','L']):
                good=[r for r in rows if r['day']==d['day'] and r['side']==side and abs(r['center']-d['target'][j])<=20+1e-8 and (not near or abs(r['current_close']-r['center'])<=20+1e-8)]
                if good:
                    r=min(good,key=lambda r:(r['time'],r['horizon'],r['event_id']))
                    if d['first'][j]<r['time']:delays.append(max(0,(r['time']-d['first'][j]-60)/60))
        result['first_oracle_choice_stats']['recognition_delay_lower']=i01.describe(delays)
    result['first_extreme_bar_resolution_seconds']=resolution
    return result


def main():
    run.verify();audit=json.loads((build.OUT/'source_audit.json').read_text());assert audit['status'].startswith('PASS')
    assert core.digest(build.CACHE)==json.loads((build.OUT/'source_manifest.json').read_text())['cache_sha256']
    core.save(build.OUT/'diagnostic_freeze.json',dict(script_sha256=core.digest(Path(__file__)),protocol_sha256=core.digest(core.ROOT/'docs/NQ_I04_ONE_MINUTE_SUPPORT_PROTOCOL.md'),source_audit_sha256=core.digest(build.OUT/'source_audit.json'),no_fit=True))
    days=json.loads((run.PRIVATE/'events2026.json').read_text());assert len(days)==155
    df=pd.read_parquet(build.CACHE);df['t']=core.epoch_seconds(df.timestamp);df['av']=core.epoch_seconds(df.available_at)
    cal=pd.read_csv(run.source.base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end)
    rows={'records':[],'all_closes':[]};coverage=[];minute_days=[]
    for d in days:
        z=cal[cal.session==d['day']];expected=np.concatenate([np.arange(r.s,r.e,60) for r in z.itertuples()]);b=df[(df.instrument_id==d['contract'])&df.t.isin(expected)]
        assert not b.t.duplicated().any();b=b.set_index('t').reindex(expected);values=np.column_stack([expected,b[['open','high','low','close','volume','av']].to_numpy()])
        local,valid,quality=candidates(values,expected,d['end']-3600,d['day'])
        complete=bool(valid.all());compatible=False;first=None
        if d['target_known'] and complete:
            target=[float(values[:,2].max()),float(values[:,3].min())];first=[float(expected[np.flatnonzero(values[:,2]==target[0])[0]]),float(expected[np.flatnonzero(values[:,3]==target[1])[0]])]
            compatible=bool(np.array_equal(target,d['target']) and np.array_equal(np.floor(np.asarray(first)/300)*300,d['first']))
        minute_days.append({**d,'target_known':compatible,'first':first if compatible else None})
        coverage.append(dict(day=d['day'],target_known5m=d['target_known'],full_minute_grid_complete=complete,minute_first_certifiable=compatible,missing_or_invalid_full_session=int((~valid).sum()),**quality))
        for name in rows:rows[name].extend(local[name])
    result=dict(status='hindsight_support_NOT_prediction',sessions=155,unknown_targets5m=sum(not d['target_known'] for d in days),complete_minute_sessions=sum(c['full_minute_grid_complete'] for c in coverage),certified_minute_first_sessions=sum(c['minute_first_certifiable'] for c in coverage),days_prefix_broken=sum(c['prefix_broken'] for c in coverage),days_without_complete_prefix=sum(c['complete_prefix_closes']==0 for c in coverage),coverage=coverage,
        results5m_clock={name:{'with_current_distance20':summary_clock(days,rr,True,300),'without_current_distance_filter':summary_clock(days,rr,False,300)} for name,rr in rows.items()},
        results1m_clock_certified_subset_all155_denominator={name:{'with_current_distance20':summary_clock(minute_days,rr,True,60),'without_current_distance_filter':summary_clock(minute_days,rr,False,60)} for name,rr in rows.items()})
    core.save(build.OUT/'results.json',result)
    text='# I04 : support observable à une minute, aucun modèle\n\n155 mêmes dates 2026, cinq cibles 5 minutes inconnues en échec ; année réutilisée. Ces existences utilisent le futur pour choisir les candidats : ni signaux ni taux réalisables.\n\n| Catalogue minute | Proximité | H | L | Joint complet | Union complète | H futur | L futur | Joint futur | Union future |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for name,rr in result['results5m_clock'].items():
        for key,value in rr.items():text+='|'+name+'|'+('≤20' if key=='with_current_distance20' else 'sans filtre')+'|'+'|'.join(str(value['counts'][k])+'/155' for k in ['H','L','joint','union','strict_H','strict_L','strict_joint','strict_union'])+'|\n'
    text+=f"\nTable principale : première occurrence finale conservatrice au début de barre 5 minutes, mêmes labels que I03. Séances avec grille minute entière complète : {result['complete_minute_sessions']}/155 ; premières occurrences minute certifiables et cohérentes : {result['certified_minute_first_sessions']}/155. Préfixe rompu avant cutoff : {result['days_prefix_broken']}, aucun préfixe complet : {result['days_without_complete_prefix']}. Pas de remplissage des minutes absentes.\n\n"
    baseline=json.loads((core.ROOT/'research/kestrel/nq_i03_support_2026_r1/results.json').read_text())
    text+='| Catalogue, proximité ≤20 | Joint oracle 5m | Joint oracle 1m | Union future 5m | Union future 1m (même horloge de cible 5m) |\n|---|---:|---:|---:|---:|\n'
    for name in rows:
        old=baseline['results'][name]['with_current_distance20']['counts'];new=result['results5m_clock'][name]['with_current_distance20']['counts'];text+=f"|{name}|{old['joint']}/155|{new['joint']}/155|{old['strict_union']}/155|{new['strict_union']}/155|\n"
    text+='\nLa résolution temporelle minute, uniquement sur séances certifiables, les catégories passée/frontière et les délais sont archivés en JSON. Les non-certifiables restent des échecs dans ce diagnostic supplémentaire sur 155 dates ; comparer ce sous-ensemble aux résultats complets exige de regarder ses effectifs. Une reconnaissance rapide reste distincte d’une projection d’un nouveau record futur. Aucun fit, réglage de délai, achat, live ou production.\n'
    with (core.ROOT/'docs/NQ_I04_SUPPORT_DIAGNOSTIC_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({k:{q:v['counts'] for q,v in rr.items()} for k,rr in result['results5m_clock'].items()},flush=True);print({k:result[k] for k in ['complete_minute_sessions','certified_minute_first_sessions','days_prefix_broken','days_without_complete_prefix']},flush=True)


if __name__=='__main__':main()
