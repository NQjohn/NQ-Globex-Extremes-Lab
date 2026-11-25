"""Frozen variance-clock scaling results, matched control and factor diagnostics."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-032';STEM='MIDNIGHT_VARIANCE_CLOCK_V24'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Publication-time variance-clock normalization — v24',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    lines=['','## Contrôle apparié et facteurs disponibles à publication','',
        'Le contrôle ATR reproduit les zones, masses et probabilités Scott022 sur chaque séance.',
        'Les variantes changent uniquement la normalisation des cibles, puis reviennent en unités ATR originales.',
        'Les caps et le contexte restent identiques ; la variance restante est estimée, jamais fournie après réalisation.','',
        '| Méthode | Cap | Δ joint vs contrôle pp | IC95 pp | Facteur min / médiane / max | Facteurs courants manquants |',
        '|---|---|---:|---|---|---:|']
    comparisons=[]
    for r in run['results']:
        wm=r['width_model'];model=r['model']
        rows=read(f'data/processed/{EXP}_midnight_{model}_{wm}_journal.json')
        control=read(f'data/processed/{EXP}_midnight_clock_atr__deviations_{wm}_journal.json')
        assert [(p['session'],p['hod'],p['lod']) for p in rows]==[(p['session'],p['hod'],p['lod']) for p in control]
        delta=hits(rows)-hits(control);ci=block_ci(delta)
        pub=[p for p in rows if p.get('hod_zone') is not None]
        factors=np.array([p['variance_clock_factor'] for p in pub])
        q=np.quantile(factors,[0,.5,1]).tolist()
        missing=sum(p['variance_clock_missing_current'] for p in pub)
        comparisons.append(dict(model=model,width_model=wm,joint_delta=float(delta.mean()),ci95=ci,
            publication_factor_quantiles=dict(zip(['min','median','max'],q)),
            current_missing=missing,publications=len(pub)))
        lines.append(f'| {model} | {wm} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] | '+
            ' / '.join(f'{v:.4f}' for v in q)+f' | {missing} |')
    lines+=['','Les facteurs combinent une horloge apprise sur séances closes et, pour updated, la surprise préfixe.',
        'Lissage variance50/50 et clips fixés avant scores ; aucun coefficient appris sur cette validation.',
        'Les variables de contexte restent en unités ATR originales pour isoler la normalisation des cibles.',
        'Comparaison014 distincte : celle-ci utilisait des échelles quotidiennes et un autre placement.',
        'Calendrier partiellement certifié, proxy ATR et vintages/réceptions historiques hérités.',
        'Validation répétée : maxima exploratoires sans confirmation indépendante. Test2025+ fermé, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(versus_matched_atr_control=comparisons,original_atr_units_restored_before_placement=True,
        context_features_unchanged=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
