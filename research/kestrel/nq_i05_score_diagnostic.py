"""Read-only pre2026 discrimination/calibration diagnostic; no model selection."""
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
from . import nq_i05 as run
from . import nq_n01 as core


def describe(values):
    a=np.asarray(values,float)
    return dict(n=len(a),min=float(a.min()),median=float(np.median(a)),q90=float(np.quantile(a,.9)),max=float(a.max()),std=float(a.std())) if len(a) else dict(n=0)


def metric(y,p,w):
    p=np.clip(p,1e-9,1-1e-9)
    return dict(Brier=float(np.average((p-y)**2,weights=w)),logloss=float(np.average(-y*np.log(p)-(1-y)*np.log(1-p),weights=w)),day_weighted_AUC=float(roc_auc_score(y,p,sample_weight=w)) if len(np.unique(y))==2 else None)


def main():
    run.verify();days=json.loads((run.PRIVATE/'prequential_scores.json').read_text());assert all(d['day']<'2026-01-01' for d in days)
    cohorts={'2020_warmup':('2020-01-01','2021-01-01'),'2021_2023_selection_reused':('2021-01-01','2024-01-01'),'2024_descriptive_reused':('2024-01-01','2025-01-01'),'2025_initialization':('2025-01-01','2026-01-01')};results={}
    for cohort,(start,end) in cohorts.items():
        for side in ['H','L']:
            selected=[d for d in days if start<=d['day']<end];yy=[];raw=[];cal=[];baseline=[];weights=[];maxraw=[];maxcal=[];fit_days=positive_days=negative_days=0;raw_only_days=0
            for day in selected:
                rr=[r for r in day['candidates'] if r['side']==side and r.get('raw') is not None]
                raw_only_days+=bool(rr)
                if not day['target_known']:continue
                rr=[r for r in rr if r['y'] is not None and r['probability'] is not None and r['baseline_probability'] is not None]
                if not rr:continue
                fit_days+=1;positive_days+=any(r['y']==1 for r in rr);negative_days+=any(r['y']==0 for r in rr)
                yy.extend(r['y'] for r in rr);raw.extend(r['raw'] for r in rr);cal.extend(r['probability'] for r in rr);baseline.extend(r['baseline_probability'] for r in rr);weights.extend([1/len(rr)]*len(rr));maxraw.append(max(r['raw'] for r in rr));maxcal.append(max(r['probability'] for r in rr))
            y=np.asarray(yy,float);w=np.asarray(weights,float)
            results[cohort+'/'+side]=dict(scheduled_days=len(selected),raw_available_days=raw_only_days,common_known_days=fit_days,positive_days=positive_days,negative_days=negative_days,event_rows=len(y),sum_day_weights=float(w.sum()),metrics=None if not len(y) else dict(raw=metric(y,np.asarray(raw),w),calibrated=metric(y,np.asarray(cal),w),past_frequency=metric(y,np.asarray(baseline),w)),raw_distribution=describe(raw),calibrated_distribution=describe(cal),daily_max_raw=describe(maxraw),daily_max_calibrated=describe(maxcal))
    final=json.loads((run.PRIVATE/'final_models.json').read_text());state={}
    for side in ['H','L']:
        model=final['models'][side];bm=final['meta'][side]['base'];cm=final['meta'][side]['calibration'];beta=np.asarray(model['base']['beta'])
        state[side]=dict(base_ready=bm['ready'],calibration_ready=cm['ready'],base_fit_days=len(bm['fit_days']),calibration_fit_days=len(cm['fit_days']),base_latest_end=bm['latest_end'],calibration_latest_end=cm['latest_end'],base_positive_days=bm['positive_days'],base_negative_days=bm['negative_days'],calibration_positive_days=cm['positive_days'],calibration_negative_days=cm['negative_days'],base_slope_l2=float(np.linalg.norm(beta[1:])),nonzero_base_slopes=int(np.count_nonzero(abs(beta[1:])>1e-12)),calibration_slope_is_zero=bool(abs(model['calibration']['beta'][1])<=1e-12),calibration_monotone=bool(model['calibration']['beta'][1]>=0),full_coefficients_private='final_models.json',final_model_sha256=core.digest(run.PRIVATE/'final_models.json'))
    output=dict(status='post_results_descriptive_pre2026_only_no_fit_or_threshold_change',results=results,final_state=state,unit='day-balanced event prediction of final-price persistence, not strict anticipation or cap2 policy value',caution='pooled AUC mixes dates and monthly fits; event rows dependent; common known/calibratable rows only; not independently confirmatory',code_sha256=core.digest(Path(__file__)),prequential_sha256=core.digest(run.PRIVATE/'prequential_scores.json'))
    core.save(run.OUT/'pre2026_score_diagnostic.json',output)
    text='# I05 : diagnostic préquentiel avant2026, pas un nouveau modèle\n\nComparaisons raw/calibré/fréquence passée sur EXACTEMENT les mêmes candidats à label connu et probabilités disponibles. Chaque journée/côté a poids total1. Étiquette = persistance du prix final dans±20, pas anticipation stricte. Les journées non calibratables sont comptées à part ; les abstentions des politiques restent en échec dans le rapport I05.\n\n| Cohorte/côté | Jours communs | Candidats | AUC raw / calibré | Brier raw / calibré / fréquence | Logloss raw / calibré / fréquence | Maximum calibré |\n|---|---:|---:|---|---|---|---:|\n'
    for name,r in results.items():
        m=r['metrics']
        if m is None:text+=f'|{name}|0|0|indéfini|indéfini|indéfini|indéfini|\n';continue
        text+='|'+name+'|'+str(r['common_known_days'])+'|'+str(r['event_rows'])+'|'+('/'.join(f"{m[k]['day_weighted_AUC']:.3f}" for k in ['raw','calibrated']))+'|'+('/'.join(f"{m[k]['Brier']:.4f}" for k in ['raw','calibrated','past_frequency']))+'|'+('/'.join(f"{m[k]['logloss']:.4f}" for k in ['raw','calibrated','past_frequency']))+'|'+f"{r['calibrated_distribution']['max']:.4f}"+'|\n'
    text+='\nLes distributions complètes de scores, maxima par jour, états et effectifs sont archivés en JSON. Les maxima journaliers sont une description des scores, pas une sélection oracle de l’événement gagnant. AUC agrégée mélange dates/fits mensuels et candidats dépendants ; elle ne mesure pas directement la capacité de choisir un seul événement par côté. Les coefficients complets restent privés dans l’état final déjà gelé. Aucune nouvelle lecture de prix ou étiquette2026 dans ce diagnostic, aucun fit et aucun nouveau seuil. Une compression n’est pas à elle seule une erreur : une probabilité inférieure à0,50 peut être correcte tout en imposant l’abstention à cette politique.\n'
    with (core.ROOT/'docs/NQ_I05_PRE2026_SCORE_DIAGNOSTIC.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({k:dict(days=v['common_known_days'],rows=v['event_rows'],metrics=v['metrics'],calibrated=v['calibrated_distribution']) for k,v in results.items()},flush=True)


if __name__=='__main__':main()
