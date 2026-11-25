"""038 L1/L2 split effect under identical full context and historical support."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-038';STEM='MIDNIGHT_ROBUST_SPLIT_V30'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Robust forest split impurity with unchanged paired support — v30',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');audit=read(f'results/{EXP}_VERIFICATION.json')
    lines=['','## Critère absolu face au contrôle quadratique','',
        'Même contexte complet022, mêmes log-extensions, mêmes paires historiques ; seul le critère de découpe change.',
        'Aucun poids explicite de difficulté, aucune suppression de label ni de séance à évaluer.',
        'La perte L1 n’est pas une fonction de couverture conjointe ; son effet doit être mesuré sur les résultats.','',
        '| Cap | Zones changées | Succès gagnés / perdus | Δ joint pp | IC95 pp | Support effectif médian L2 / L1 |',
        '|---|---:|---|---:|---|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        a=read(f'data/processed/{EXP}_midnight_split_absolute_error__deviations_{wm}_journal.json')
        b=read(f'data/processed/{EXP}_midnight_split_squared_error__deviations_{wm}_journal.json')
        assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
        delta=hits(a)-hits(b);ci=block_ci(delta)
        changed=sum((x['hod_zone'],x['lod_zone'])!=(y['hod_zone'],y['lod_zone']) for x,y in zip(a,b))
        medians=[float(np.median([p['effective_support'] for p in rows if p['hod_zone'] is not None])) for rows in [b,a]]
        tv=[.5*float(np.abs(np.asarray(x['state_probabilities'])-np.asarray(y['state_probabilities'])).sum())
            for x,y in zip(a,b) if x['hod_zone'] is not None]
        gained=int((delta==1).sum());lost=int((delta==-1).sum())
        comparisons.append(dict(width_model=wm,changed_zones=changed,gained_successes=gained,lost_successes=lost,
            joint_delta=float(delta.mean()),ci95=ci,median_effective_support_L2=medians[0],
            median_effective_support_L1=medians[1],mean_state_mass_total_variation=float(np.mean(tv))))
        lines.append(f'| {wm} | {changed} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] | {medians[0]:.2f} / {medians[1]:.2f} |')
    lines+=['',f'Audit indépendant des journaux : {audit["rows_verified"]} lignes, {audit["forecasts_verified"]} prévisions,',
        'métriques globales/années/états/futur recalculées, dates/sources/caps/ticks et nombre de paires vérifiés.',
        'Les gardes de support et le test de poison portent directement sur le sampler, sans cache du sélecteur.',
        'Le contrôle reproduit022 exactement. Les labels de grande amplitude sont conservés, mais leur masse conditionnelle',
        'peut différer parce que les feuilles ont changé. Aucun courant/futur HOD/LOD ne sélectionne ces feuilles.',
        'Toutes1551séances au dénominateur, absences et23cibles non certifiables pénalisées.',
        'Validation réutilisée et IC sans correction de sélection ; calendrier/ATR/vintages hérités.',
        'Final2025+ fermé, caps inchangés, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(versus_exact_L2_control=comparisons,
        original_paired_support_preserved=True,full022context_preserved=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
