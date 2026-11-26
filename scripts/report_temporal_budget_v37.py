"""Separate training-optimization diagnostics from primary joint coverage."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-045';STEM='MIDNIGHT_TEMPORAL_BUDGET_V37'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Bounded temporal optimizer-budget follow-up — v37',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_BUDGET_VERIFICATION.json')
    lines=['','## Paired comparison with immutable 200-iteration controls','',
        'Only maxiter changes from 200 to 2000; no warm start, multistart or validation-selected extension.',
        'The original 200-iteration models are not refitted. Training-risk changes do not replace joint coverage.',
        'Active scores remain uncalibrated, not density masses.','',
        '| Method | Cap | Gained / lost successes | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---|']
    comparisons=[];numerical=[]
    for kind in ['chronological','permuted']:
        for wm in ['W1','W2']:
            a=read(f'data/processed/{EXP}_midnight_budget_{kind}__deviations_{wm}_journal.json')
            b=read(f'data/processed/EXP-20261125-044_midnight_temporal_{kind}__deviations_{wm}_journal.json')
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            comparisons.append(dict(method=kind,width_model=wm,reference_experiment='EXP-20261125-044',
                gained_successes=gained,lost_successes=lost,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} | {wm} | {gained} / {lost} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
            old={p['temporal_fit_cutoff']:p for p in b if p['hod_zone'] is not None}
            new={p['temporal_fit_cutoff']:p for p in a if p['hod_zone'] is not None}
            assert set(new)==set(old)
            pairs=[(n,old[k]) for k,n in new.items() if n.get('temporal_optimizer_objective') is not None]
            d=np.array([n['temporal_optimizer_objective']-o['temporal_optimizer_objective'] for n,o in pairs])
            tol=np.array([1e-9*(1+abs(o['temporal_optimizer_objective'])) for _,o in pairs])
            numerical.append(dict(method=kind,width_model=wm,fits=len(new),comparable_objectives=len(pairs),
                objective_decreased=int((d < -tol).sum()),objective_equal_within_tolerance=int((abs(d)<=tol).sum()),
                objective_increased=int((d>tol).sum()),
                objective_delta_quantiles=dict(zip(['min','q25','median','q75','max'],np.quantile(d,[0,.25,.5,.75,1]).tolist())) if len(d) else None,
                old_reported_success_fits=sum(p['temporal_optimizer_success'] for p in old.values()),
                new_reported_success_fits=sum(p['temporal_optimizer_success'] for p in new.values()),
                old_function_evaluations=sum(p['temporal_optimizer_function_evaluations'] for p in old.values()),
                new_function_evaluations=sum(p['temporal_optimizer_function_evaluations'] for p in new.values()),
                fallback_publications=sum(p['temporal_fallback'] for p in a if p['hod_zone'] is not None)))
    lines+=['','## Training objective diagnostics','',
        '| Method | Cap | Compared fits | Lower / equal / higher objective | Median objective delta | Reported success 200 / 2000 | Function evaluations 200 / 2000 |',
        '|---|---|---:|---|---:|---|---|']
    for d in numerical:
        median=d['objective_delta_quantiles']['median'] if d['objective_delta_quantiles'] else float('nan')
        lines.append(f'| {d["method"]} | {d["width_model"]} | {d["comparable_objectives"]} | {d["objective_decreased"]} / {d["objective_equal_within_tolerance"]} / {d["objective_increased"]} | {median:+.8g} | {d["old_reported_success_fits"]} / {d["new_reported_success_fits"]} | {d["old_function_evaluations"]} / {d["new_function_evaluations"]} |')
    lines+=['','Roundoff tolerance: 1e-9*(1+abs(objective200)); descriptive only, not a model-selection rule.',
        'Reported optimizer success is not a global-optimum certificate. Other unchanged limits can stop fits.',
        'Audit: EXP-20261125-045_BUDGET_VERIFICATION.json. Natural controls are the original already-successful fits.',
        'All 1551 sessions retained; missing forecasts and unknown targets fail. No further budget extension under 045.',
        'Validation repeatedly reused; intervals do not correct selection. Final 2025+ closed, caps unchanged, no production.']
    incident=read('results/TEMPORAL_BUDGET_V37_RESUME_INCIDENT.json')
    resume=read('results/TEMPORAL_BUDGET_V37_RESUME_VERIFICATION.json')
    assert resume['all_existing_journals_unchanged'] and len(resume['existing_journals_verified'])==5
    lines+=['',f'Results finalized after the {incident["observed_on"]} interruption: the missing process handle and incomplete journal pair were recorded.',
        'Same frozen config resumed; five pre-existing journals retained identical hashes. Only the incomplete method was reproduced.',
        'The reporting script gained this interruption note after scores; models and configuration were unchanged.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(budget_coverage_comparisons=comparisons,budget_numerical_diagnostics=numerical,
        budget_verification=audit,original200_models_refitted=False,resume_incident=incident,resume_verification=resume)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
