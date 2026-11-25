"""Frozen036 coverage, age/shift comparisons and effective-support diagnostics."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-036';STEM='MIDNIGHT_REGIME_REWEIGHT_V28'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Closed-history regime mass weighting — v28',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');audit=read('results/REGIME_REWEIGHT_V28_MASS_AUDIT.json')
    journals={(k,w):read(f'data/processed/{EXP}_midnight_regime_{k}__deviations_{w}_journal.json')
        for k in ['control','recency','ratio'] for w in ['W1','W2']}
    lines=['','## Âge et changement de distribution des entrées','',
        'Les poids sont appris/figés sur le passé clos au fit mensuel, jamais sur les résultats de la séance courante.',
        'La forêt et ses paires restent identiques ; seule leur masse est réallouée puis le bandwidth Scott recalculé.',
        'Le ratio vise la distribution récente des variables observables, pas une probabilité de réussite calibrée.','',
        '| Comparaison | Cap | Succès gagnés / perdus | Δ joint pp | IC95 pp |',
        '|---|---|---|---:|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        for kind,reference in [('recency','control'),('ratio','control'),('ratio','recency')]:
            a=journals[(kind,wm)];b=journals[(reference,wm)]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((x['hod_zone'],x['lod_zone'])!=(y['hod_zone'],y['lod_zone']) for x,y in zip(a,b))
            comparisons.append(dict(method=kind,reference=reference,width_model=wm,gained_successes=gained,lost_successes=lost,
                changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {reference} | {wm} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    lines+=['','## Support et facteurs','',
        '| Méthode | Cap | Support effectif min / médiane / max | Facteur min / max | Fits de pondération |',
        '|---|---|---|---|---:|']
    diagnostics=[]
    for (kind,wm),rows in journals.items():
        pub=[r for r in rows if r['hod_zone'] is not None]
        neff=np.quantile([r['effective_support'] for r in pub],[0,.5,1]).tolist()
        applied=[r for r in pub if r.get('regime_weights_applied')]
        low=min((r['regime_factor_min'] for r in applied),default=1.)
        high=max((r['regime_factor_max'] for r in applied),default=1.)
        fits=len({r['reweight_fit_cutoff'] for r in applied})
        diagnostics.append(dict(method=kind,width_model=wm,effective_support=dict(zip(['min','median','max'],neff)),
            factor_min=low,factor_max=high,reweight_fit_count=fits,weighted_publications=len(applied)))
        lines.append(f'| {kind} | {wm} | '+ ' / '.join(f'{v:.2f}' for v in neff)+f' | {low:.6f} / {high:.6f} | {fits} |')
    lines+=['',f'Recalcul séparé : {audit["zone_masses_recomputed"]} masses de zones et vecteurs des quatre états,72fits de pondération.',
        f'Formule CDF indépendante de la sélection ; erreur de masse maximale {audit["max_absolute_zone_mass_error"]:.3g}.',
        'Le calcul des facteurs réutilise les règles de production figées ; il ne constitue pas une validation externe du ratio.',
        'Un petit support effectif peut augmenter la variance des estimations ; les probabilités de modèle restent non calibrées.',
        '63séances, clips et régularisation ont été fixés avant scores. Pas de recherche de demi-vie après résultat.',
        'Un changement de variables ne prouve pas la stabilité conditionnelle des extrêmes ; ratio ajusté sur ses propres entrées passées.',
        'Toutes1551séances restent au dénominateur, absences et23cibles non certifiables en échecs.',
        'Le contrôle reproduit022 exactement, sans nouvelles données, ni raffinement034 ou transformation035.',
        'Validation réutilisée et IC sans correction de sélection ; limites calendrier/ATR/vintages héritées.',
        'Final2025+ fermé, caps inchangés, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_reweighting_comparisons=comparisons,reweighting_diagnostics=diagnostics,
        separate_mass_audit=audit,
        original_paired_support_preserved=True,weight_factors_use_outcomes=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
