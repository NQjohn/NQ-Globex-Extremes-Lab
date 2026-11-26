"""Archived closed-state correction: primary coverage and separate state scores."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-048';STEM='MIDNIGHT_STATE_CALIBRATION_V40'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Closed archived-forecast state calibration for Scott — v40',refs,report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    audit=read(f'results/{EXP}_STATE_VERIFICATION.json')
    archive=read('data/manifests/state_probability_archive_v40.json')
    lines=['','## Matched archived-state corrections','',
        'Baseline retains original Scott. Bias-only and log-probability matrix corrections use the same 252 closed source forecasts.',
        'The three-parameter and fifteen-parameter corrections are frozen before scores, with ridge toward identity.',
        'One calibrator serves both caps. No current or unclosed realized state is an input.',
        'Original pairs, dates and empirical intra-state weight ratios remain; bandwidth, effective support and weighted grid change.',
        'States with zero original weighted mass receive no invented support. Projection can undo part of the learned correction.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    comparisons=[];year_lines=['','## Annual coverage on all eligible sessions','',
        '| Cap | Year | Sessions | Baseline joint % | Bias joint % | Matrix joint % |',
        '|---|---|---:|---:|---:|---:|'];numerical=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_state_{k}__deviations_{wm}_journal.json')
            for k in ['baseline','bias','matrix']}
        for kind,ref in [('matrix','bias'),('bias','baseline'),('matrix','baseline')]:
            a,b=rows[kind],rows[ref]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for year in range(2019,2025):
            m={k:evaluate([p for p in rows[k] if p['session'].startswith(str(year))]) for k in rows}
            assert len({v['sessions'] for v in m.values()})==1
            year_lines.append(f'| {wm} | {year} | {m["baseline"]["sessions"]} | {100*m["baseline"]["joint_accuracy"]:.4f} | {100*m["bias"]["joint_accuracy"]:.4f} | {100*m["matrix"]["joint_accuracy"]:.4f} |')
        if wm=='W1':
            for kind in ['bias','matrix']:
                pub=[p for p in rows[kind] if p['hod_zone'] is not None]
                fits={p['state_calibration_fit_cutoff']:p for p in pub}
                numerical.append(dict(method=kind,monthly_fits=len(fits),shared_across_caps=True,
                    optimizer_reported_success=sum(p['state_calibration_optimizer_success'] for p in fits.values()),
                    finite_nonconverged=sum(p['state_calibration_nonconverged_parameters_usable'] for p in fits.values()),
                    fallback_publications=sum(p['state_calibration_fallback'] for p in pub),
                    iteration_quantiles=np.quantile([p['state_calibration_optimizer_iterations'] for p in fits.values()],[0,.5,1]).tolist()))
    for kind in ['baseline','bias','matrix']:
        reports=[r['formation_probability_metrics'] for r in run['results'] if r['method']=='state_'+kind]
        assert len(reports)==2 and reports[0]==reports[1], 'Cap-independent state predictions required'
    lines+=year_lines+['','## State diagnostics — 1528 known targets, distinct from primary 1551','',
        '| Correction | Stage | Known sessions | Brier multiclass | Log-loss |',
        '|---|---|---:|---:|---:|']
    for kind,stages in audit['state_metrics_on_known_sessions'].items():
        for stage,m in stages.items():
            lines.append(f'| {kind} | {stage} | {m["known_sessions"]} | {m["brier_multiclass"]:.8f} | {m["log_loss"]:.8f} |')
    lines+=['','The state-score table is a diagnostic on known labels, not a replacement coverage denominator.',
        'An unsupported realized state does not necessarily imply a zone miss: a finite interval can include its boundary.',
        'See audit counts for unsupported realized states, covered cases and removed probability mass.','',
        '## Numerical diagnostics','',
        '| Correction | Monthly fits | Reported success | Finite nonconverged | Iterations min / median / max | Fallback publications |',
        '|---|---:|---:|---:|---|---:|']
    for d in numerical:
        its=' / '.join(f'{v:.0f}' for v in d['iteration_quantiles'])
        lines.append(f'| {d["method"]} | {d["monthly_fits"]} | {d["optimizer_reported_success"]} | {d["finite_nonconverged"]} | {its} | {d["fallback_publications"]} |')
    lines+=['','## Source archive and interpretation','',
        f'Archive: {archive["rows"]} rows; {archive["phase_counts"]["generated_pre2019"]["forecasts_available"]} generated pre-2019 probabilities, then immutable 022 validation probabilities.',
        'Missing forecasts remain absent. Labels and features/ATR availability are separate; no raw prices or zones are exported in the private source archive.',
        'Forecast and label timing are nominal assumptions, not certified historical receipts.',
        'Audit: EXP-20261126-048_STATE_VERIFICATION.json. Shared calibration fitting and Scott selection are disclosed; source selection, probability transforms and CDF checked separately.',
        'Baseline state scores were already useful; this is not evidence that they were grossly miscalibrated.',
        'All 1551 eligible sessions retained; missing forecasts and 23 unknown targets fail. No correction chosen or retuned after scores.',
        'Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/vintage/receipt limits remain.',
        'Final 2025+ closed; caps unchanged; no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(state_calibration_comparisons=comparisons,state_calibration_verification=audit,
        source_archive_manifest=archive,calibration_numerical_diagnostics=numerical,
        primary_coverage_denominator=1551,state_diagnostic_known_denominator=1528)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
