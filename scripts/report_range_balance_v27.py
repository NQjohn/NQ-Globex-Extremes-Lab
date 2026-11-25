"""035 partition-coordinate effect with unchanged historical paired support."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-035';STEM='MIDNIGHT_RANGE_BALANCE_V27'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Range and balance forest partitions — v27',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    lines=['','## Représentation face au contrôle exact','',
        'Les nouvelles coordonnées changent la géométrie et le poids relatif des erreurs de partitionnement.',
        'Elles ne fournissent aucune information supplémentaire ; seules des cibles de séances closes servent à apprendre.',
        'Le support retourné reste constitué des paires H/L originales, avec leurs zéros et dépendance.',
        'Aucune inversion des prédictions centrales en pseudo-observations. Scott022 et les caps restent inchangés.','',
        '| Cap | Zones changées | Succès gagnés / perdus | Δ joint pp | IC95 pp | TV moyenne des masses des quatre états |',
        '|---|---:|---|---:|---|---:|']
    comparisons=[]
    for wm in ['W1','W2']:
        a=read(f'data/processed/{EXP}_midnight_partition_range_balance__deviations_{wm}_journal.json')
        b=read(f'data/processed/{EXP}_midnight_partition_sides__deviations_{wm}_journal.json')
        assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
        delta=hits(a)-hits(b);ci=block_ci(delta)
        changed=sum((x['hod_zone'],x['lod_zone'])!=(y['hod_zone'],y['lod_zone']) for x,y in zip(a,b))
        tv=[.5*float(np.abs(np.asarray(x['state_probabilities'])-np.asarray(y['state_probabilities'])).sum())
            for x,y in zip(a,b) if x['hod_zone'] is not None]
        gained=int((delta==1).sum());lost=int((delta==-1).sum())
        comparisons.append(dict(width_model=wm,changed_zones=changed,gained_successes=gained,lost_successes=lost,
            joint_delta=float(delta.mean()),ci95=ci,mean_state_mass_total_variation=float(np.mean(tv)),
            max_state_mass_total_variation=max(tv)))
        lines.append(f'| {wm} | {changed} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] | {np.mean(tv):.6f} |')
    lines+=['','TV=demi-somme des écarts absolus entre masses conditionnelles des quatre états ; diagnostic de distribution,',
        'pas une mesure d’amélioration ou une calibration de probabilité. Le contrôle reproduit022 exactement.',
        'L’inversibilité des coordonnées ne rend pas la forêt invariante au changement de représentation.',
        'Aucun poids relatif, normalisation cible ou hyperparamètre sélectionné après scores.',
        'Toutes1551séances restent au dénominateur, absences et23cibles inconnues en échecs.',
        'Validation répétée, IC non corrigés de sélection et limites sources/calendrier/ATR/vintages héritées.',
        'Final2025+ fermé, aucune activation, aucun choix par année.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(versus_exact_side_coordinate_control=comparisons,original_paired_support_preserved=True,
        extra_information_added=False,numerical_refinement_v26_included=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
