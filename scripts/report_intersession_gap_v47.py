"""Signed same-contract gap: matched comparisons on every eligible session."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report, read, hits
from src.evaluation.metrics import block_ci, evaluate

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-055'
STEM = 'MIDNIGHT_INTERSESSION_GAP_V47'


def main():
    refs = {'W1': ('EXP-20261125-022', 'smooth_scott__deviations'),
            'W2': ('EXP-20261125-031', 'residual_conditional__fixed_residual_context')}
    base_report(EXP, STEM, 'Signed same-contract intersession gap — v47', refs,
                report_date='26 novembre 2026')
    summary = read(f'results/{STEM}_SUMMARY.json')
    audit = read(f'results/{EXP}_GAP_VERIFICATION.json')
    lines = ['', '## Matched gap comparisons', '',
             'The signed gap uses exact calendar-boundary bar prices on the same contract, not an official settlement.',
             'The immediately previous open session is selected before checking its quality. No older valid session substitutes for it.',
             'Values minus quality preserves availability, elapsed closed hours and every missingness bit.',
             'All1551eligible sessions remain; missing forecasts and unknown targets count as failures.', '',
             '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
             '|---|---|---:|---:|---:|---|']
    comparisons = []
    annual = []
    for wm in ['W1', 'W2']:
        rows = {k: read(f'data/processed/{EXP}_midnight_gap_{k}__gap_context_{wm}_journal.json')
                for k in ['baseline', 'blank', 'quality', 'values']}
        for a, b in [('blank', 'baseline'), ('quality', 'blank'), ('values', 'quality'), ('values', 'baseline')]:
            assert [r['session'] for r in rows[a]] == [r['session'] for r in rows[b]]
            delta = hits(rows[a]) - hits(rows[b])
            ci = block_ci(delta)
            changed = sum((p['hod_zone'], p['lod_zone']) != (q['hod_zone'], q['lod_zone'])
                          for p, q in zip(rows[a], rows[b]))
            gained, lost = int((delta == 1).sum()), int((delta == -1).sum())
            comparisons.append(dict(method=a, reference=b, width_model=wm,
                gained_successes=gained, lost_successes=lost, changed_zones=changed,
                joint_delta=float(delta.mean()), ci95=ci))
            lines.append(f'| {a} vs {b} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for year in range(2019, 2025):
            for kind, rr in rows.items():
                annual.append(dict(width_model=wm, year=year, method=kind,
                    **evaluate([r for r in rr if r['session'].startswith(str(year))])))
    lines += ['', '## Annual joint coverage on all eligible sessions', '',
              '| Cap | Year | Method | Sessions | Joint % |', '|---|---|---|---:|---:|']
    for r in annual:
        lines.append(f'| {r["width_model"]} | {r["year"]} | {r["method"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines += ['', '## Interpretation and limits', '',
              'No gap-fill behavior or predictive improvement was assumed. After six hours the opening jump may already be absorbed by prefix prices.',
              'No subgroup, gap threshold, source frequency, cap or rollover adjustment search is introduced.',
              'Raw outright prices are used; no cross-roll True Range is computed and the ATR remains the inherited closed-session proxy.',
              'Calendar exceptions remain partly certified; bar availability is a historical aggregation convention, not a receipt-time certificate.',
              'Validation has been repeatedly consulted; temporal intervals do not correct for adaptive hypothesis selection.',
              'FinalNQ2025+closed, W1/W2 unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a', encoding='utf-8') as f:
        f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons, annual_all_methods=annual,
                   primary_coverage_denominator=1551, gap_verification=audit)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
