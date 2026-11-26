"""One bounded exploratory residual-stage interaction with frozen curve inputs."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-054';STEM='MIDNIGHT_RESIDUAL_CURVE_V46'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Frozen curve context at the archived forecast-error stage — v46',refs,
                report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_RESIDUAL_CURVE_VERIFICATION.json')
    lines=['','## Matched residual-stage comparisons','',
        'This crosses two already consulted experiments. It is a bounded exploratory interaction, not new market information or independent confirmation.',
        'The original031 engine conditions archived paired forecast errors, rather than the raw extension targets partitioned in053.',
        'Sources stay022forW1and027forW2. No031output becomes a recursive source and no pre2019publication is invented.',
        'Every historical curve context is joined to its own source publication metadata and availability, then its truth is accessed only after closure.',
        'Baseline retains the original12raw dimensions. The three other methods use19, with values minus quality preserving all quality fields and missingness.',
        'All1551sessions remain in the primary denominator; missing forecasts and unknown targets fail.','',
        '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---:|---:|---:|---|']
    comparisons=[];annual=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_residual_curve_{k}__fixed_curve_context_{wm}_journal.json')
              for k in ['baseline','blank','quality','values']}
        for a,b in [('blank','baseline'),('quality','blank'),('values','quality'),('values','baseline')]:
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
    lines+=['','## Annual coverage on all eligible sessions','',
        '| Cap | Year | Method | Sessions | Joint % |','|---|---|---|---:|---:|']
    for r in annual:
        lines.append(f'| {r["width_model"]} | {r["year"]} | {r["method"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines+=['','## Interpretation and limits','',
        audit['disclosure'],
        'The252closed-error history, min60warmup, forest threshold180, monthly cadence and original tree/Scott parameters are unchanged.',
        'Scenario dates, source centres and normalized historical error labels remain the original031 ones before context weighting.',
        'Curve values retain the same sparse same5s-bucket proxy and assumed60second delay from053; receipts and security master remain uncertified.',
        'No new source, frequency, lag, field, cap, year or threshold search follows under054. A negative result closes this bounded interaction branch.',
        'Validation was repeatedly reused. Intervals are not adjusted for adaptive hypothesis selection.',
        'Calendar/ATR/vintage/receipt limits remain. FinalNQ2025+closed, widths unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons,annual_all_methods=annual,
        primary_coverage_denominator=1551,residual_curve_verification=audit,
        adaptive_crossing_of_consulted_experiments=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
