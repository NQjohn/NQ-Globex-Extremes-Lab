"""Matched kernel-mixture comparisons; every eligible session remains in scope."""
import json,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-049';STEM='MIDNIGHT_KERNEL_MIXTURE_V41'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Separate-kernel archived likelihood mixture — v41',refs,
                report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_KERNEL_VERIFICATION.json')
    archive=read('data/manifests/kernel_likelihood_archive_v41.json')
    fits=list(audit['monthly_fits'].values());alphas=np.array([r['alpha'] for r in fits])
    fit_summary=dict(monthly_fits=len(fits),alpha_min_median_max=np.quantile(alphas,[0,.5,1]).tolist(),
        endpoint_zero=int((alphas==0).sum()),endpoint_one=int((alphas==1).sum()),
        fallbacks=sum(r['fallback'] is not None for r in fits),
        optimizer_successes=sum(r['optimizer_success'] for r in fits),
        overlapping_double_zero_fit_rows=sum(r['double_zero_rows'] for r in fits))
    lines=['','## Matched comparisons','',
        'Each source keeps its original weights and Scott bandwidths. Mixtures use the union of both candidate grids.',
        'A mixture endpoint therefore need not select the original source zone. Learned versus fixed isolates the scalar weight.',
        'The scalar is shared across caps and fitted only to closed archived source forecasts.',
        'A better density score need not improve fixed-width coverage.','',
        '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---:|---:|---:|---|']
    comparisons=[];annual=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_mixture_{k}__mixture_context_{wm}_journal.json')
              for k in ['reference','native','fixed','learned']}
        for a,b in [('native','reference'),('fixed','reference'),('learned','fixed'),('learned','reference')]:
            assert [r['session'] for r in rows[a]]==[r['session'] for r in rows[b]]
            delta=hits(rows[a])-hits(rows[b]);ci=block_ci(delta)
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone'])
                        for p,q in zip(rows[a],rows[b]))
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            comparisons.append(dict(method=a,reference=b,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {a} vs {b} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for year in range(2019,2025):
            for kind,rr in rows.items():
                annual.append(dict(width_model=wm,year=year,method=kind,
                    **evaluate([r for r in rr if r['session'].startswith(str(year))])))
    lines+=['','## Annual joint coverage on all eligible sessions','',
        '| Cap | Year | Method | Sessions | Joint % |','|---|---|---|---:|---:|']
    for r in annual:
        lines.append(f'| {r["width_model"]} | {r["year"]} | {r["method"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines+=['','## Interpretation and limits','',
        f'Monthly fits: {len(fits)}; alpha min / median / max: '+
            ' / '.join(f'{v:.6f}' for v in fit_summary['alpha_min_median_max'])+'.',
        f'Endpoint alpha=0: {fit_summary["endpoint_zero"]}; alpha=1: {fit_summary["endpoint_one"]}; fallbacks: {fit_summary["fallbacks"]}; reported optimizer successes: {fit_summary["optimizer_successes"]}.',
        f'Double-zero fitting rows summed across windows: {fit_summary["overlapping_double_zero_fit_rows"]}.',
        'Double-zero fitting counts sum overlapping monthly windows and are not unique sessions.',
        f'Independent arithmetic audit rebuilt {audit["mixture_outputs_recomputed"]} mixture outputs and checked {audit["closed_monthly_fits_verified"]} closed monthly fits.',
        audit['disclosure'],
        f'Source archive contains {archive["rows"]} rows; its public manifest preserves source parity and zero-density counts.',
        'All 1551 eligible sessions remain in the primary denominator. Missing forecasts and unknown targets fail.',
        'Source kernels combine atomic zero extensions with continuous positive extensions on a common mixed measure.',
        'Rows with structural zero likelihood under both sources cannot inform alpha. Their constant numerical penalty is a surrogate, not finite true log likelihood or invented support.',
        'Finite very small likelihoods are evaluated in the log domain without clipping.',
        'Nominal publication and closure timestamps are not certified receipt times.',
        'Calendar, ATR and source-vintage limitations remain. Validation was repeatedly reused; intervals do not adjust for selection.',
        'Final NQ2025+ remains closed, W1/W2 unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons,annual_all_methods=annual,primary_coverage_denominator=1551,
                   kernel_verification=audit,source_archive_manifest=archive,alpha_fit_summary=fit_summary)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
