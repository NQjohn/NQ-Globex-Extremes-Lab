"""Last closed session variance-shape experiment, all-session comparisons."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-050';STEM='MIDNIGHT_PRIOR_PHASE_V42'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Last closed session variance shares — v42',refs,report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_PHASE_VERIFICATION.json')
    lines=['','## Matched phase-profile comparisons','',
        'The main contrast values minus availability preserves source missingness and model dimension.',
        'Blank minus baseline measures the effect of added blank columns; availability minus blank adds source availability.',
        'Three shares describe the last closed session, normalized by its total realized variance. The remaining share is implicit.',
        'No current-session target or completed midnight-start bar is an input.','',
        '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---:|---:|---:|---|']
    comparisons=[];annual=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_phase_{k}__prior_context_{wm}_journal.json')
              for k in ['baseline','blank','availability','values']}
        for a,b in [('blank','baseline'),('availability','blank'),('values','availability'),('values','baseline')]:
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
        'All 1551 eligible sessions remain in the primary denominator; missing forecasts and unknown targets fail.',
        'Calendar windows and coverage checks inherit the product-calendar certification limits. These clock phases are not a claim about official cash-session trading hours.',
        'Only the immediately previous actual calendar session may supply a profile; an invalid or different-contract source remains missing.',
        'Source feature availability is distinct from current target eligibility. No dates are dropped or recertified.',
        'Validation was repeatedly reused, and intervals do not correct selection. ATR, source vintages and receipt limitations remain.',
        'Final NQ2025+ closed, widths unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons,annual_all_methods=annual,
                   primary_coverage_denominator=1551,phase_verification=audit)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
