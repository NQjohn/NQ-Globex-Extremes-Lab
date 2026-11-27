"""Post-score explanatory annotations, no decision or threshold change."""
import json
import numpy as np
from . import run


def main():
    rows=[r for r in json.loads((run.PRIVATE/'signals_pre2026.json').read_text()) if r['day']>='2021-01-01'];months=json.loads((run.OUT/'monthly_audit.json').read_text());days=json.loads((run.PRIVATE/'days.json').read_text());annotation={}
    for year in ['2021','2022','2023']:
        annotation[year]={}
        for method in ['TIME','PATH']:
            rr=[r for r in rows if r['day'].startswith(year) and r['method']==method];ss=[s for r in rr for s in r['signals']];queries=[q for r in rr for q in r['score_range'] if q['threshold'] is not None];diff=[q['raw_max']-q['threshold'] for q in queries]
            annotation[year][method]=dict(days=len(rr),signals=len(ss),correct10=sum(s['hit10'] for s in ss),correct20=sum(s['hit20'] for s in ss),no_signal_days=sum(not r['signals'] for r in rr),side_day_queries_with_threshold=len(queries),side_day_queries_exceeding_threshold=sum(v>0 for v in diff),median_maxscore_minus_threshold=float(np.median(diff)) if diff else None,median_raw_max=float(np.median([q['raw_max'] for q in queries])) if queries else None,median_threshold=float(np.median([q['threshold'] for q in queries])) if queries else None)
    ready2022=[sum(m['ready'] for m in r['models'].values()) for r in months if r['month'].startswith('2022')];thresholds2022=[sum(m['ready'] for m in r['thresholds'].values()) for r in months if r['month'].startswith('2022')]
    run.save(run.OUT/'post_score_annotation.json',dict(status='descriptive_no_decision_or_gate_change',years=annotation,year2022_model_ready_counts=ready2022,year2022_threshold_ready_counts=thresholds2022,market_fits=sum(m['ready'] for r in months for m in r['models'].values()),new_level_methods=2,validation_known_targets=sum(d['known'] for d in days if d['day']>='2021-01-01'),validation_minute_certified=sum(d['first1m'] is not None for d in days if d['day']>='2021-01-01'),validation_prefix_broken=sum(d['quality']['prefix_broken'] for d in days if d['day']>='2021-01-01'),rank_does_not_calibrate_cross_refit_probability=True,no2026_evaluation=True))
    with (run.OUT/'REPORT.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Complément : année2022 et dérive des scores\n\nLes775dates comprennent749cibles connues et26inconnues enéchec ;682horlogesminute certifiables.78préfixesrompus restentdanslescohortes. **2022 : zéro signal pourTIME etPATH**, malgré quatre modèles etquatre seuils prêts à chaque mois. Ce n\'est pas un échauffement supprimé du rapport. Les maxima de score courants restent sous les seuils appris sur les modèles passés ; une rareté99 %historique ne normalise donc pas les niveaux de score entre refits/régimes. Cela confirme une limite de CETTE règle, pas une raison de baisser le percentile après coup.\n\n')
        f.write(json.dumps(annotation,ensure_ascii=False)+'\n\nLe pilote a noté une différence de taille du brouillon run.py : le fichier de13490octets SHA38911b8b8e03d325e5cd7a8e4c12724772e5b49e8542e2ea8441cae8bee202fb est EXACTEMENT celui du gel exécuté. Ajout des hashes de sorties réalisé avantgel ; aucune modification du runner aprèsgel ni nouveauprepare.\n')
    run.save(run.OUT/'resume.json',dict(status='closed_failed_pre2026_gate',methods=2,n=775,TIME_signals=357,TIME_correct10=32,PATH_signals=154,PATH_correct10=8,PATH_correct20=17,audit='PASS',tests=5,no2026_evaluation=True,active_workers=[],no_postscore_tuning=True,next='do not retune this quantile or model; new information or explicitly separate decision hypothesis required'))
    print(json.dumps(annotation),flush=True)


if __name__=='__main__':main()
