"""Matched physical input content versus blank, with fixed 914parameter design."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-046';STEM='MIDNIGHT_PHYSICAL_CONTEXT_V38'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Known physical decision context for temporal coverage — v38',refs,report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_PHYSICAL_VERIFICATION.json')
    lines=['','## Matched physical versus blank inputs','',
        'Both networks have 914 parameters, identical real-input scalers and zero-initialized 192 extra weights.',
        'Blank masks the three standardized inputs to zero. Physical retains known span/ATR and prefix barriers.',
        'This tests an omission specific to this CNN. Other project models already use width or prefix geometry.',
        'The addition is linear at the head; neither interactions nor width monotonicity are imposed.',
        'Scores remain uncalibrated; active state probabilities and density masses are absent.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    comparisons=[];diagnostics=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_geometry_{k}__deviations_{wm}_journal.json')
            for k in ['baseline','blank','physical']}
        rows['original722']=read(f'data/processed/EXP-20261125-045_midnight_budget_chronological__deviations_{wm}_journal.json')
        for kind,ref in [('physical','blank'),('blank','original722'),('physical','original722'),('physical','baseline')]:
            a,b=rows[kind],rows[ref]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for kind in ['blank','physical']:
            published=[p for p in rows[kind] if p['hod_zone'] is not None]
            fits={p['temporal_fit_cutoff']:p for p in published}
            diagnostics.append(dict(method=kind,width_model=wm,fits=len(fits),
                optimizer_reported_success=sum(p['temporal_optimizer_success'] for p in fits.values()),
                finite_nonconverged_fits=sum(p['temporal_nonconverged_parameters_usable'] for p in fits.values()),
                iteration_quantiles=np.quantile([p['temporal_optimizer_iterations'] for p in fits.values()],[0,.5,1]).tolist(),
                fallback_publications=sum(p['temporal_fallback'] for p in published)))
    lines+=['','## Numerical diagnostics','',
        '| Method | Cap | Fits | Reported success | Finite nonconverged | Iterations min / median / max | Fallback publications |',
        '|---|---|---:|---:|---:|---|---:|']
    for d in diagnostics:
        its=' / '.join(f'{v:.0f}' for v in d['iteration_quantiles'])
        lines.append(f'| {d["method"]} | {d["width_model"]} | {d["fits"]} | {d["optimizer_reported_success"]} | {d["finite_nonconverged_fits"]} | {its} | {d["fallback_publications"]} |')
    lines+=['','Audit: EXP-20261126-046_PHYSICAL_VERIFICATION.json. Same closed support and geometry scalers checked for both modes.',
        'Old 045 is an immutable secondary reference, not refitted. Blank need not reproduce every floating optimizer step of the smaller network.',
        'All 1551 eligible sessions retained; missing predictions and unknown targets fail.',
        'Validation repeatedly reused; intervals do not correct selection. No input/architecture/ridge/budget retuning under 046.',
        'Calendar/ATR/receipt/vintage limitations inherited. Final 2025+ closed, caps unchanged, no production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(physical_context_comparisons=comparisons,physical_context_verification=audit,
        numerical_diagnostics=diagnostics,reference045_models_refitted=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
