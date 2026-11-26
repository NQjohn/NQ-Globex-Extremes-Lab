"""Local LOO severity transport: primary all-session contrasts and limitations."""
import json,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-051';STEM='MIDNIGHT_LOCAL_TRANSPORT_V43'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Local leave-one-out positive-severity transport — v43',refs,report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_LOCAL_VERIFICATION.json')
    published=[r for r in read(f'data/processed/{EXP}_midnight_local_loo__deviations_W1_journal.json')
               if r['hod_zone'] is not None]
    diagnostic_summary=dict(publications=len(published),shared_across_caps=True,
        max_abs_log_shift_quantiles=np.quantile([r['local_transport_max_abs_log_shift'] for r in published],[0,.5,.95,1]).tolist(),
        max_abs_displacement_atr_quantiles=np.quantile([r['local_transport_max_abs_displacement_atr'] for r in published],[0,.5,.95,1]).tolist(),
        adjusted_rows_per_publication_quantiles=np.quantile([r['local_transport_adjusted_rows'] for r in published],[0,.5,.95,1]).tolist(),
        query_outside_coordinate_range=sum(r['local_transport_query_outside_support_range'] is True for r in published),
        state_numeric_fallback_publications={str(s):sum(bool(r['local_transport_state_diagnostics'].get(str(s),{}).get('identity_fallback_reason')) for r in published)
                                             for s in [1,2,3]})
    lines=['','## Matched local transport comparisons','',
        'The zero-slope method is an exact plumbing control, not an independent experiment.',
        'Active transport changes support positions. Historical row identities, weights and four-state masses remain fixed.',
        'Conditioning uses the states of closed historical scenarios, never the realized state of the current session.',
        'Positive severities use local ridge slopes estimated without the individual response being adjusted.',
        'This exclusion concerns the numeric log-response within its historical state; original state membership and forest weights still depend on historical targets.',
        'This does not make the original forest honest: its partitions still use historical targets.',
        'The monthly support rows, rather than the rolling query history, define the geometry scaler and support alignment.','',
        '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---:|---:|---:|---|']
    comparisons=[];annual=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_local_{k}__deviations_{wm}_journal.json')
              for k in ['baseline','zero','loo']}
        for a,b in [('zero','baseline'),('loo','zero')]:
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
    lines+=['','## Transport diagnostics — distinct from primary coverage','',
        f'Published queries: {len(published)}; the same transport serves both caps.',
        '| Diagnostic per publication | Min | Median | P95 | Max |','|---|---:|---:|---:|---:|']
    for label,key in [('Maximum absolute log shift','max_abs_log_shift_quantiles'),
                      ('Maximum support displacement / ATR','max_abs_displacement_atr_quantiles'),
                      ('Adjusted support rows','adjusted_rows_per_publication_quantiles')]:
        lines.append('| '+label+' | '+' | '.join(f'{x:.6g}' for x in diagnostic_summary[key])+' |')
    lines += ['',f'Queries outside the support coordinate range: {diagnostic_summary["query_outside_coordinate_range"]}.',
        f'Whole-state numerical fallback publications: {json.dumps(diagnostic_summary["state_numeric_fallback_publications"])}.',
        'Repeated support rows and LOO solves across publications are not independent new observations.',
        '','## Interpretation and limits','',
        'This belongs to the residual-transport family already explored in021; novelty is restricted to local weighted state-specific LOO correction preserving022state masses.',
        'Adjusted pairs are model scenarios, not new observed historical pairs. Scott bandwidth, weighted candidate grid and severity dependence may change.',
        'Positivity preserves the observed prefix and H>=L, but does not guarantee all physical constraints or prevent extrapolation.',
        'Insufficient remaining LOO support leaves that point unchanged; numerical or state-changing transformations revert at the whole-state level without clipping.',
        'All1551eligible sessions remain in the primary denominator. Missing forecasts and unknown targets fail.',
        'Validation repeatedly reused; intervals do not adjust selection. Calendar, ATR, vintage and receipt limits remain.',
        'FinalNQ2025+closed, W1/W2 unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons,annual_all_methods=annual,
                   primary_coverage_denominator=1551,local_transport_verification=audit,
                   transport_diagnostic_summary=diagnostic_summary)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
