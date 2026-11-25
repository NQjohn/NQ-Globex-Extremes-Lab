"""034 empirical coverage versus predicted-mass optimization diagnostics."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-034';STEM='MIDNIGHT_REFINED_RECTANGLE_V26'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Numerical refinement of unchanged Scott mass — v26',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');audit=read('results/REFINED_RECTANGLE_V26_DENSITY_AUDIT.json')
    lines=['','## Couverture réelle et objectif prédit','',
        'Même distribution Scott022, mêmes probabilités et même largeur. Le raffinement ne consulte jamais les cibles courantes.',
        'L’objectif reste une masse de modèle non calibrée ; une hausse ne garantit aucun gain de couverture.',
        'Incumbent préservé et faces zéro explicites, sans garantie de maximum global.','',
        '| Cap | Zones changées | Masse gagnée médiane / max | Succès gagnés / perdus | Δ joint pp | IC95 pp |',
        '|---|---:|---|---|---:|---|']
    comparisons=[];movement_lines=[]
    for wm in ['W1','W2']:
        a=read(f'data/processed/{EXP}_midnight_selector_refined__deviations_{wm}_journal.json')
        b=read(f'data/processed/{EXP}_midnight_selector_control__deviations_{wm}_journal.json')
        assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
        delta=hits(a)-hits(b);ci=block_ci(delta)
        pub=[p for p in a if p['hod_zone'] is not None]
        gain=np.array([p['selector_mass_gain'] for p in pub]);q=np.quantile(gain,[0,.5,1]).tolist()
        changed=sum((x['hod_zone'],x['lod_zone'])!=(y['hod_zone'],y['lod_zone']) for x,y in zip(a,b))
        moves=[max(abs(x['hod_zone'][0]-y['hod_zone'][0]),abs(x['lod_zone'][1]-y['lod_zone'][1]))
            for x,y in zip(a,b) if x['hod_zone'] is not None and
            (x['hod_zone'],x['lod_zone'])!=(y['hod_zone'],y['lod_zone'])]
        displacement=np.quantile(moves,[.5,.9,1]).tolist() if moves else [0.,0.,0.]
        gained=int((delta==1).sum());lost=int((delta==-1).sum())
        comparisons.append(dict(width_model=wm,changed_zones=changed,gained_successes=gained,lost_successes=lost,
            joint_delta=float(delta.mean()),ci95=ci,predicted_mass_gain=dict(zip(['min','median','max'],q)),
            mean_function_calls=float(np.mean([p['refinement_function_calls'] for p in pub])),
            max_function_calls=max(p['refinement_function_calls'] for p in pub),
            changed_zone_max_side_displacement_points=dict(zip(['median','p90','max'],displacement)),
            zero_converged_runs=sum(p['refinement_converged_runs']==0 for p in pub)))
        lines.append(f'| {wm} | {changed} | {q[1]:.6f} / {q[2]:.6f} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
        movement_lines+=['',f'Déplacement maximal des deux côtés, sur zones changées {wm} : médiane {displacement[0]:.2f}, p90 {displacement[1]:.2f}, maximum {displacement[2]:.2f} points.']
    lines+=movement_lines
    lines+=['',f'Audit numérique séparé : {audit["zone_masses_recomputed"]} masses recalculées depuis les échantillons conditionnels figés,',
        f'sans optimiseur de raffinement ; erreur maximale {audit["max_absolute_mass_error"]:.3g}.',
        'La masse du contrôle et les probabilités correspondent à022, les caps et ticks sont vérifiés sur chaque journal.',
        'Une convergence manquante conserve les candidats/incumbent disponibles, jamais une suppression de séance.',
        'Tous1551dénominateurs restent inchangés,23cibles non certifiables pénalisées. Final2025+ fermé.',
        'Validation répétée, IC non corrigés de sélection, limites calendrier/ATR/vintages héritées ; aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(versus_exact_scott_control=comparisons,independent_density_audit=audit)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
