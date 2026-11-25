"""Report030 with matched shrinkage control and prior unregularized reference."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-030';STEM='MIDNIGHT_DENSITY_POOL_V21'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-027','smooth_scott__native_compact')}
    base_report(EXP,STEM,'Pooled conditional mass before zone placement — v21',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    lines=['','## Combinaison face au contrôle de régularisation identique','',
        'La masse discrète est combinée sur les mêmes paires historiques, puis lissée une seule fois par Scott.',
        'Ce calcul ne moyenne pas les zones et ne choisit pas un expert après réalisation.','',
        '| Modèle | Cap | Δ joint vs contrôle pp | IC95 Δ pp |','|---|---|---:|---|']
    comparisons=[]
    for r in run['results']:
        wm=r['width_model'];model=r['model']
        if r['method']=='pool_reference':continue
        rows=read(f'data/processed/{EXP}_midnight_{model}_{wm}_journal.json')
        control=read(f'data/processed/{EXP}_midnight_pool_reference__fixed_context_pool_{wm}_journal.json')
        assert [(p['session'],p['hod'],p['lod']) for p in rows]==[(p['session'],p['hod'],p['lod']) for p in control]
        delta=hits(rows)-hits(control);ci=block_ci(delta)
        comparisons.append(dict(model=model,width_model=wm,control_model='pool_reference__fixed_context_pool',
            joint_delta=float(delta.mean()),ci95=ci))
        lines.append(f'| {model} | {wm} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    lines+=['','La référence est elle-même modifiée par le5 %de masse uniforme : comparer aussi au modèle022 non régularisé.',
        'Toutes les règles de pool et les trois contextes ont été figés avant030 ; aucun poids ajusté sur ces scores.',
        'Les supports et dates de fit sont identiques entre membres. Le contrôle utilise uniquement le contexte de référence.',
        'La concentration du pool logarithmique ne constitue pas une calibration de la probabilité de réussite.',
        'Sources v8 et leurs limites inchangées ; aucun nouvel achat, aucune donnée native ni géométrie Powell ajoutée.',
        'Validation réutilisée : résultats exploratoires, sans activation en production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(versus_matched_shrinkage_control=comparisons,prior_share=.05,
        members=['deviations','compact','volatility_path'],pool_applied_to_discrete_mass_before_smoothing=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
