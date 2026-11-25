"""Matched policy split objective report; scores are not density masses."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-043';STEM='MIDNIGHT_COVERAGE_POLICY_V35'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Direct joint coverage split objective — v35',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_POLICY_VERIFICATION.json')
    lines=['','## Matched split objectives','',
        'Decision versus custom L2 changes only split gain. Same 64-action menu, cap-specific fits and leaf outputs.',
        'Path RNG uniforms match; subsequent node ranges and thresholds may differ after splits diverge.',
        'Contrasts with Scott additionally change rendering and learning targets.',
        'Custom scores are uncalibrated finite-menu coverage estimates, not density or state probabilities.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_policy_{k}__deviations_{wm}_journal.json')
            for k in ['baseline','l2','decision']}
        for kind,ref in [('decision','l2'),('l2','baseline'),('decision','baseline')]:
            a,b=rows[kind],rows[ref]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
    lines+=['','Audit: EXP-20261125-043_POLICY_VERIFICATION.json.',
        'The menu is fixed from 025; no post-score grid or stopping changes under 043.',
        'Greedy positive-gain stopping can miss multi-step policies; maxima of training frequencies can be optimistic.',
        'All 1551 sessions remain in the denominator, including missing forecasts and unknown targets.',
        'Validation repeatedly reused; intervals do not adjust for selection. Calendar/ATR/receipts/vintage limitations inherited.',
        'Final 2025+ closed; widths unchanged; no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(policy_comparisons=comparisons,policy_verification=audit,
        custom_scores_are_density_masses=False,custom_scores_are_calibrated=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
