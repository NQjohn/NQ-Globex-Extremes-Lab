"""Chronological versus fixed scrambled adjacency with matched architecture."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-044';STEM='MIDNIGHT_TEMPORAL_COVERAGE_V36'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Supervised temporal coverage filters — v36',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_TEMPORAL_VERIFICATION.json')
    lines=['','## Matched adjacency comparison','',
        'Chronological and permuted models share all 24 values, architecture, initialization, labels and optimizer.',
        'The fixed permutation is invertible; it changes filter adjacency rather than removing information.',
        'The contrast tests this chronological inductive bias, not the value of all possible sequence models.',
        'Comparisons with Scott additionally change context, renderer and objective. Active scores are uncalibrated, not density masses.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    comparisons=[];diagnostics=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_temporal_{k}__deviations_{wm}_journal.json')
            for k in ['baseline','chronological','permuted']}
        for kind,ref in [('chronological','permuted'),('chronological','baseline'),('permuted','baseline')]:
            a,b=rows[kind],rows[ref]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for kind in ['chronological','permuted']:
            published=[p for p in rows[kind] if p['hod_zone'] is not None]
            fits={p['temporal_fit_cutoff']:p for p in published}
            statuses={str(status):sum(p['temporal_optimizer_status']==status for p in fits.values())
                for status in sorted({p['temporal_optimizer_status'] for p in fits.values()},key=str)}
            diagnostics.append(dict(method=kind,width_model=wm,monthly_fits=len(fits),optimizer_status_counts=statuses,
                successful_fits=sum(p['temporal_optimizer_success'] for p in fits.values()),
                finite_nonconverged_fits=sum(p['temporal_nonconverged_parameters_usable'] for p in fits.values()),
                fallback_publications=sum(p['temporal_fallback'] for p in published)))
    lines+=['','## Optimizer diagnostics','',
        '| Method | Cap | Fits | Successful | Finite nonconverged | Fallback publications | Status counts |',
        '|---|---|---:|---:|---:|---:|---|']
    for d in diagnostics:
        lines.append(f'| {d["method"]} | {d["width_model"]} | {d["monthly_fits"]} | {d["successful_fits"]} | {d["finite_nonconverged_fits"]} | {d["fallback_publications"]} | {json.dumps(d["optimizer_status_counts"])} |')
    lines+=[
        'Finite nonconverged outputs are usable under the frozen rule, including abnormal terminations; this is not a convergence claim.',
        'Reconstructed audit: EXP-20261125-044_TEMPORAL_VERIFICATION.json.',
        '722 parameters and correlated action labels do not create more independent sessions.',
        'All 1551 sessions retained; missing forecasts and unknown targets fail. No optimizer/seed/architecture retuning after scores.',
        'Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/receipts/vintage limits inherited.',
        'Final 2025+ closed; caps unchanged; no production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(temporal_comparisons=comparisons,temporal_verification=audit,optimizer_diagnostics=diagnostics,
        chronological_control_removes_information=False,custom_active_scores_are_calibrated=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
