"""Matched native-vs-control comparison; no row or forecast is selected by outcome."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import evaluate,block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-028';STEM='MIDNIGHT_NATIVE_ABLATION_V19'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-027','smooth_scott__native_compact')}
    base_report(EXP,STEM,'Matched compact control without native features — v19',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    lines=['','## Effet des seules variables natives dans le contexte compact','',
        'La différence ci-dessous est **natif027 moins contrôle028** ; positive signifie avantage natif.',
        'Même contexte compact, estimateur, graines, paramètres, séances, cibles et caps.','',
        '| Cap | Joint natif % | Joint contrôle % | Δ natif pp | IC95 Δ pp |',
        '|---|---:|---:|---:|---|']
    comparisons=[];references={}
    for wm in ['W1','W2']:
        native=read(f'data/processed/EXP-20261125-027_midnight_smooth_scott__native_compact_{wm}_journal.json')
        control=read(f'data/processed/{EXP}_midnight_smooth_scott__compact_control_{wm}_journal.json')
        assert [(r['session'],r['hod'],r['lod'],r['anchor'],r['atr'],r['observed']) for r in native]==[(r['session'],r['hod'],r['lod'],r['anchor'],r['atr'],r['observed']) for r in control]
        nm,cm=evaluate(native),evaluate(control);delta=hits(native)-hits(control);ci=block_ci(delta)
        comparisons.append(dict(width_model=wm,native_experiment='EXP-20261125-027',control_experiment=EXP,
            native_metrics=nm,control_metrics=cm,native_minus_control=float(delta.mean()),ci95=ci))
        lines.append(f'| {wm} | {100*nm["joint_accuracy"]:.2f} | {100*cm["joint_accuracy"]:.2f} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
        re,rm=refs[wm];old=evaluate(read(f'data/processed/{re}_midnight_{rm}_{wm}_journal.json'))
        use_control=cm['joint_accuracy']>old['joint_accuracy']
        references[wm]=dict(experiment_id=EXP if use_control else re,
            model='smooth_scott__compact_control' if use_control else rm,
            joint=cm['joint_accuracy'] if use_control else old['joint_accuracy'],
            selection_is_exploratory=True,production_allowed=False)
    lines+=['','Le contrôle a été spécifié après consultation027 ; ce résultat reste exploratoire.',
        'La différence appariée isole les colonnes natives dans cette configuration, pas une causalité économique.',
        'Le côté natif conserve le délai supposé60s sans réception historique certifiée.',
        'Aucune sélection du meilleur modèle par année ou séance ; aucune activation en production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_native_comparisons=comparisons,retained_research_references=references)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
