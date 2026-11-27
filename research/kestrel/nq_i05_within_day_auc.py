"""Supplement requested after pooled diagnostic: within-day ranks, no tuning."""
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
from . import nq_i05 as run
from . import nq_n01 as core


def main():
    run.verify();days=json.loads((run.PRIVATE/'prequential_scores.json').read_text());assert all(d['day']<'2026-01-01' for d in days)
    result={}
    for name,start,end in [('2021_2023','2021-01-01','2024-01-01'),('2024','2024-01-01','2025-01-01'),('2025','2025-01-01','2026-01-01')]:
        for side in ['H','L']:
            values=[];constant=unavailable=0
            selected=[d for d in days if start<=d['day']<end]
            for d in selected:
                rr=[r for r in d['candidates'] if d['target_known'] and r['side']==side and r['y'] is not None and r['raw'] is not None and r['probability'] is not None and r['baseline_probability'] is not None]
                if not rr:unavailable+=1;continue
                y=np.asarray([r['y'] for r in rr]);
                if len(np.unique(y))<2:constant+=1;continue
                values.append([float(roc_auc_score(y,[r[k] for r in rr])) for k in ['raw','probability','baseline_probability']])
            a=np.asarray(values);result[name+'/'+side]=dict(scheduled_days=len(selected),variable_label_days=len(values),constant_label_days_excluded=constant,unavailable_or_unknown_days=unavailable,mean_daily_AUC=None if not len(values) else dict(zip(['raw','calibrated','past_frequency'],np.mean(a,axis=0).tolist())),median_daily_AUC=None if not len(values) else dict(zip(['raw','calibrated','past_frequency'],np.median(a,axis=0).tolist())))
    core.save(run.OUT/'within_day_auc_supplement.json',dict(status='descriptive_supplement_after_pooled_diagnostic_no_fit',results=result,pre2026_only=True,no_new_threshold=True,code_sha256=core.digest(Path(__file__))))
    text='# Complément I05 : classement au sein des journées\n\nDemandé après exécution du diagnostic poolé ; pas préenregistré comme test indépendant, aucun fit ni seuilnouveau. Moyenne d’AUC par journée/côté à deux classes, mêmes candidats raw/calibré/fréquence. Journées à labels constants exclues de ce seul diagnostic de rang, jamais retirées des métriques de politique.\n\n| Cohorte/côté | Journées à2classes | Constantes exclues | Inconnues/indisponibles | AUCjournalière raw / calibré / fréquence |\n|---|---:|---:|---:|---|\n'
    for name,r in result.items():text+='|'+name+'|'+str(r['variable_label_days'])+'|'+str(r['constant_label_days_excluded'])+'|'+str(r['unavailable_or_unknown_days'])+'|'+('/'.join(f'{x:.4f}' for x in r['mean_daily_AUC'].values()) if r['mean_daily_AUC'] else 'indéfinie')+'|\n'
    text+='\nUne transformation monotone strictement croissante conserve le classement intra-journée ; un écart poolé peut venir des niveaux différents entre fits mensuels. Ni cette AUC ni la compression des scores ne disent quand émettre de façon optimale, et une faible probabilité absolue n’est pas une preuve de bug.\n'
    with (core.ROOT/'docs/NQ_I05_WITHIN_DAY_AUC_SUPPLEMENT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(result,flush=True)


if __name__=='__main__':main()
