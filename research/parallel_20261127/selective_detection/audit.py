"""Independent chronological banks/first-crossing reconstruction, no refits."""
import json
import numpy as np
from . import run


def main():
    run.verify();a=dict(np.load(run.PRIVATE/'features.npz'));meta=json.loads((run.PRIVATE/'days.json').read_text());days=[run.day_view(d,a) for d in meta];by={d['day']:d for d in days};raw=np.load(run.PRIVATE/'raw_scores.npz')['scores'];months=json.loads((run.OUT/'monthly_audit.json').read_text());lookup={r['month']:r for r in months};signals=json.loads((run.PRIVATE/'signals_pre2026.json').read_text());evaluation=json.loads((run.OUT/'evaluation_pre2026.json').read_text());assert raw.shape==(len(a['side']),2)
    pools=0
    for record in months:
        cutoff=record['cutoff']
        for mi,method in enumerate(['TIME','PATH']):
            for side in [0,1]:
                key=str((method,side));m=record['models'][key];pool=[d for d in days if d['end']<cutoff and d['known'] and np.any(d['side']==side)][-252:];assert [d['day'] for d in pool]==m['days'];assert m['latest_end'] is None or m['latest_end']<cutoff
                if m['ready']:
                    assert m['rows']==sum(np.sum(d['side']==side) for d in pool);assert abs(m['weight_sum']-len(pool))<1e-8
                bank=[]
                for d in days:
                    if d['end']>=cutoff:continue
                    scores=raw[d['begin']:d['stop'],mi][d['side']==side];scores=scores[np.isfinite(scores)]
                    if len(scores):bank.append((d,scores))
                bank=bank[-252:];t=record['thresholds'][key];assert t['days']==[d['day'] for d,s in bank];assert t['latest_end'] is None or t['latest_end']<cutoff
                if len(bank)>=60:
                    pairs=sorted((float(s),1/len(scores)) for d,scores in bank for s in scores);mass=sum(w for s,w in pairs);cum=0.;value=None
                    for s,w in pairs:
                        cum+=w
                        if cum>=.99*mass:value=s;break
                    assert value is not None and abs(value-t['value'])<1e-12
                else:assert t['value'] is None
                pools+=1
    checked=0;annotation={};counts={};years={}
    for method in ['TIME','PATH']:
        annotation[method]={k:0 for k in ['boundary','near_positive_delay','strict_future','late','uncertified','first_candidate_emissions']};counts[method]=dict(signals=0,point=0,zone=0)
    for row in signals:
        d=by[row['day']];mi=0 if row['method']=='TIME' else 1;record=lookup[row['day'][:7]];reconstructed={}
        for side in [0,1]:
            ids=np.flatnonzero(d['side']==side);scores=raw[d['begin']+ids,mi];limit=record['thresholds'][str((row['method'],side))]['value']
            if limit is None:continue
            hit=np.flatnonzero(np.isfinite(scores)&(scores>limit))
            if len(hit):reconstructed[side]=(int(ids[hit[0]]),int(hit[0]))
        assert len(row['signals'])==len(reconstructed)<=2 and len({s['side'] for s in row['signals']})==len(row['signals'])
        for s in row['signals']:
            i,rank=reconstructed[s['side']];assert s['center']==s['current_close']==d['center'][i] and s['emitted_at']==d['pub'][i];assert s['refit_month']==d['day'][:7];assert s['emitted_at']>=record['cutoff'];assert s['center']*4==round(s['center']*4)
            error=s['center']-d['target'][s['side']] if d['known'] else None;assert error==s['error'];assert s['hit10']==bool(error is not None and abs(error)<=10+1e-8);assert s['hit20']==bool(error is not None and abs(error)<=20+1e-8)
            if error is not None:assert error<=1e-8 if s['side']==0 else error>=-1e-8
            first=d['first1m'];delta=None if first is None else (s['emitted_at']-first[s['side']])/60;assert delta==s['delay_minutes'];checked+=1
            if row['day']<'2021-01-01':continue
            ann=annotation[row['method']];ann['first_candidate_emissions']+=rank==0;category='uncertified' if delta is None else 'boundary' if delta==0 else 'strict_future' if delta<0 else 'near_positive_delay' if delta<=5 else 'late';ann[category]+=1
            count=counts[row['method']];count['signals']+=1;count['point']+=s['hit10'];count['zone']+=s['hit20'];year=years.setdefault(row['day'][:4],{}).setdefault(row['method'],dict(signals=0,correct10=0,correct20=0));year['signals']+=1;year['correct10']+=s['hit10'];year['correct20']+=s['hit20']
    for method in counts:
        r=evaluation['results'][method];assert counts[method]['signals']==r['signals'] and counts[method]['point']==r['counts']['10']['correct'] and counts[method]['zone']==r['counts']['20']['correct'];assert r['n_days']==775
    run.save(run.OUT/'audit.json',dict(status='PASS_closed_pools_day_weights_quantiles_first_crossings_current_prices_labels_and_cap',monthly_side_method_pools=pools,signals_reconstructed=checked,validation_counts=counts,boundary_annotation_all_signals=annotation,years_descriptive_only=years,HGB_fit_not_independently_refitted=True,source_feature_and_truth_construction_shared=True,no2026_evaluation=True,run_sha256=run.digest(run.OUT/'run.py')))
    table='# P-SD01 : résultat pré2026\n\n775séances2021–2023, développement réutilisé. Les deux méthodes ont les mêmes candidats, poids parjour et procédures ; seules11colonnes de contexte supplémentaires sont masquées dansTIME.\n\n|Méthode|Signaux|Corrects±10|Précision±10|Corrects/semaine|Joint /775|Union /775|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for method,r in evaluation['results'].items():
        p=r['counts']['10'];table+=f"|{method}|{r['signals']}|{p['correct']}|{p['precision']}|{p['correct_per_week']}|{p['joint']}|{p['union']}|\n"
    table+='\nGate avant2026 : '+str(evaluation['gate_passed'])+'. Écart précision PATH−TIME, IC95semaines : '+str(evaluation['precision_delta_CI95'])+'. Aucun réglage du percentile99 après score. Ce percentile est une rareté passée, pas99 %de confiance et pas une probabilité calibrée.\n\nAnnotations temporelles (tous signaux, pas uniquement corrects) : '+json.dumps(annotation)+'. Boundary= premièrebarreminute commençant exactement àémission, pas preuve que le tickextrême était déjàpassé. Les comptes near du résuméhistorique incluent cesboundary ; cetteannotation les distingue sans modifier les décisions.\n\nAnnées descriptives, aucune sélection : '+json.dumps(years)+'. AuditPASS :'+str(pools)+'pools/seuils mensuels et'+str(checked)+'signaux reconstruits depuisraws préquentiels ; aucunrefitHGB indépendant ni certification fournisseur. Source2020–23 seulement ; aucunscore2026.\n'
    with (run.OUT/'REPORT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(table)
    print('Selective audit PASS',counts,'gate',evaluation['gate_passed'],flush=True)


if __name__=='__main__':main()
