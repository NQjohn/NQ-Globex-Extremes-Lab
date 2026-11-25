"""037 density-family comparison, scenario/fallback diagnostics, no data claims."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-037';STEM='MIDNIGHT_CONDITIONAL_MIXTURE_V29'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Conditional hurdle Gaussian-mixture scenarios — v29',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');audit=read('results/CONDITIONAL_MIXTURE_V29_MASS_AUDIT.json')
    journals={(k,w):read(f'data/processed/{EXP}_midnight_conditional_{k}__deviations_{w}_journal.json')
        for k in ['baseline','compact','mixture'] for w in ['W1','W2']}
    lines=['','## Densité paramétrique face aux contrôles','',
        'Le contrôle compact et le mélange utilisent les mêmes six variables ; le baseline reproduit022.',
        'Comparer le mélange au compact pour distinguer la famille de densité du choix de contexte.',
        'Les points Sobol transformés sont des scénarios prédictifs du modèle, jamais des observations de marché.',
        'Les états rares/non convergés gardent leurs paires historiques closes, sans retirer de date.','',
        '| Comparaison | Cap | Succès gagnés / perdus | Δ joint pp | IC95 pp |',
        '|---|---|---|---:|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        for kind,reference in [('mixture','compact'),('mixture','baseline'),('compact','baseline')]:
            a=journals[(kind,wm)];b=journals[(reference,wm)]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            comparisons.append(dict(method=kind,reference=reference,width_model=wm,
                gained_successes=gained,lost_successes=lost,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {reference} | {wm} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    diagnostics=[]
    lines+=['','## Scénarios et replis','',
        'Les comptes ci-dessous portent sur les prévisions publiées ; ils ne filtrent aucun score.','',
        '| Cap | Nombre de points min / médiane / max | Dates avec repli empirique | Dates GMM non convergée | Valeurs log saturées |',
        '|---|---|---:|---:|---:|']
    for wm in ['W1','W2']:
        rows=[p for p in journals[('mixture',wm)] if p['hod_zone'] is not None and not p.get('fallback')]
        n=np.quantile([p['mixture_scenario_nodes'] for p in rows],[0,.5,1]).tolist()
        empirical=sum(bool(p['mixture_empirical_states']) for p in rows)
        unconverged=sum(bool(p['mixture_unconverged_states']) for p in rows)
        clipped=sum(p['mixture_log_clip_count'] for p in rows)
        diagnostics.append(dict(width_model=wm,scenario_nodes=dict(zip(['min','median','max'],n)),
            dates_with_empirical_states=empirical,dates_with_unconverged_states=unconverged,
            log_scenario_values_clipped=clipped,publications=len(rows)))
        lines.append(f'| {wm} | '+ ' / '.join(f'{v:.0f}' for v in n)+f' | {empirical} | {unconverged} | {clipped} |')
    lines+=['',f'Reconstruction séparée des scénarios et du contrôle compact : {audit["new_density_and_compact_zone_masses_recomputed"]} masses et vecteurs d’états.',
        f'CDF indépendante de la sélection ; erreur maximale {audit["max_absolute_zone_mass_error"]:.3g}. Les générateurs de production sont réutilisés.',
        'Cette reconstruction vérifie les calculs, pas la pertinence statistique externe des hypothèses.',
        'Hypothèses gaussiennes/lognormales et probabilités de classes non calibrées ; Sobol64points par composante,',
        'régularisation et seuils fixés avant scores. Le noyau Scott ajoute une approximation de lissage.',
        'Aucun coefficient, seuil ou nombre de composantes choisi après scores, aucune donnée supplémentaire.',
        'Toutes1551séances au dénominateur, absences et23cibles inconnues en échecs.',
        'Validation réutilisée et IC sans correction de sélection ; limites calendrier/ATR/vintages héritées.',
        'Final2025+ fermé, caps inchangés, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_density_comparisons=comparisons,scenario_diagnostics=diagnostics,
        separate_scenario_mass_audit=audit,
        scenarios_are_market_observations=False,historical_or_final_test_data_fabricated=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
