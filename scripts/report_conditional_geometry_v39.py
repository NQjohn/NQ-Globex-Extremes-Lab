"""Single conditional-bias experiment, matched masks and immutable references."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-047';STEM='MIDNIGHT_CONDITIONAL_GEOMETRY_V39'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Known geometry as conditional bias before tanh — v39',refs,report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_CONDITIONAL_VERIFICATION.json')
    incident=read('results/CONDITIONAL_GEOMETRY_V39_AUDIT_INCIDENT.json')
    lines=['','## Matched conditional-bias comparison','',
        'Both models have 728 parameters, original 722 indices and six zero-initialized conditional weights.',
        'Physical geometry adds a shared bias before tanh, not a multiplicative gate or a physical constraint.',
        'The primary contrast physical versus blank holds parameter count, inputs, scalers and fitting rules fixed.',
        'Comparison with additive 914 also changes parameter count and function class; it cannot isolate only interaction.',
        'Two combinations of geometry are shared across five positions; saturation and identifiability limits remain.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    comparisons=[];diagnostics=[];year_lines=['','## Annual matched coverage','',
        '| Cap | Year | Sessions | Blank joint % | Physical joint % |','|---|---|---:|---:|---:|']
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_conditional_{k}__deviations_{wm}_journal.json')
            for k in ['baseline','blank','physical']}
        rows['original722']=read(f'data/processed/EXP-20261125-045_midnight_budget_chronological__deviations_{wm}_journal.json')
        rows['additive914']=read(f'data/processed/EXP-20261126-046_midnight_geometry_physical__deviations_{wm}_journal.json')
        for kind,ref in [('physical','blank'),('blank','original722'),('physical','original722'),('physical','additive914'),('physical','baseline')]:
            a,b=rows[kind],rows[ref]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for year in range(2019,2025):
            metrics={k:evaluate([p for p in rows[k] if p['session'].startswith(str(year))]) for k in ['blank','physical']}
            assert metrics['blank']['sessions']==metrics['physical']['sessions']
            year_lines.append(f'| {wm} | {year} | {metrics["blank"]["sessions"]} | {100*metrics["blank"]["joint_accuracy"]:.4f} | {100*metrics["physical"]["joint_accuracy"]:.4f} |')
        for kind in ['blank','physical']:
            published=[p for p in rows[kind] if p['hod_zone'] is not None]
            fits={p['temporal_fit_cutoff']:p for p in published}
            diagnostics.append(dict(method=kind,width_model=wm,fits=len(fits),
                optimizer_reported_success=sum(p['temporal_optimizer_success'] for p in fits.values()),
                finite_nonconverged_fits=sum(p['temporal_nonconverged_parameters_usable'] for p in fits.values()),
                iteration_quantiles=np.quantile([p['temporal_optimizer_iterations'] for p in fits.values()],[0,.5,1]).tolist(),
                fallback_publications=sum(p['temporal_fallback'] for p in published)))
    lines+=year_lines+['','## Numerical diagnostics','',
        '| Method | Cap | Fits | Reported success | Finite nonconverged | Iterations min / median / max | Fallback publications |',
        '|---|---|---:|---:|---:|---|---:|']
    for d in diagnostics:
        its=' / '.join(f'{v:.0f}' for v in d['iteration_quantiles'])
        lines.append(f'| {d["method"]} | {d["width_model"]} | {d["fits"]} | {d["optimizer_reported_success"]} | {d["finite_nonconverged_fits"]} | {its} | {d["fallback_publications"]} |')
    lines+=['','Audit: EXP-20261126-047_CONDITIONAL_VERIFICATION.json. Shared fitting implementation is disclosed; forward and geometry checked separately.',
        'Audit-reader incident: a wrong input-manifest key failed before replay. The reader was corrected and the full audit rerun; models/configuration/journals were unchanged.',
        'No original 045/046 model was refitted. No follow-up bias/gate-placement or architecture grid under 047.',
        'All 1551 sessions retained; missing predictions and unknown targets fail. Scores are uncalibrated, not density masses.',
        'Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/receipt/vintage limits inherited.',
        'Final 2025+ closed; widths unchanged; no production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(conditional_context_comparisons=comparisons,conditional_context_verification=audit,
        numerical_diagnostics=diagnostics,original045_or046_models_refitted=False,audit_reader_incident=incident)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
