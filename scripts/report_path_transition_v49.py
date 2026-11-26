"""Controlled future-transition experiment, with causal fallbacks retained."""
import json
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report, read, hits
from src.evaluation.metrics import block_ci, evaluate

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-057'
STEM = 'MIDNIGHT_PATH_TRANSITION_V49'


def main():
    refs = {'W1': ('EXP-20261125-022', 'smooth_scott__deviations'),
            'W2': ('EXP-20261126-054', 'residual_curve_values__fixed_curve_context')}
    base_report(EXP, STEM, 'Sequential future-block transitions — v49', refs,
                report_date='26 novembre 2026')
    summary = read(f'results/{STEM}_SUMMARY.json')
    audit = read(f'results/{EXP}_PATH_VERIFICATION.json')
    lines = ['', '## Matched dependence comparison', '',
             'The primary contrast is Markov minus independent transitions from the same closed donor library.',
             'Each empirical block keeps opening jump, signed body, upper and lower excursions paired. No price is interpolated during a calendar pause.',
             'Conditional state is the previous block body and range. Signature pairs retain both clocks, durations and reopening gaps.',
             'The fixed512 scenarios are model predictions, never additional observed sessions. Common uniforms, canonical donor order and exact boundary ties constrain simulation artifacts.',
             'The source window is last504closed sessions before quality checks, without backfilling rejected dates. This differs from baseline022 training admission.',
             'Current future completeness never gates a forecast. Unsupported calendars, missing initial context or numerical failures copy the original022 publication.',
             'If numerical fallback counts differ between methods, the contrast includes that fallback effect; it is not evidence solely about fully active Markov paths.',
             'All1551sessions remain, including original missing forecasts and unknown targets as failures. W1 priority does not suppress W2.', '',
             '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
             '|---|---|---:|---:|---:|---|']
    comparisons = []
    annual = []
    fallbacks = []
    for wm in ['W1', 'W2']:
        rows = {k: read(f'data/processed/{EXP}_midnight_path_{k}__fixed_path_context_{wm}_journal.json')
                for k in ['baseline', 'independent', 'markov']}
        for a, b in [('independent', 'baseline'), ('markov', 'independent'), ('markov', 'baseline')]:
            assert [r['session'] for r in rows[a]] == [r['session'] for r in rows[b]]
            delta = hits(rows[a]) - hits(rows[b])
            ci = block_ci(delta)
            gained, lost = int((delta == 1).sum()), int((delta == -1).sum())
            changed = sum((p['hod_zone'], p['lod_zone']) != (q['hod_zone'], q['lod_zone'])
                          for p, q in zip(rows[a], rows[b]))
            comparisons.append(dict(method=a, reference=b, width_model=wm,
                gained_successes=gained, lost_successes=lost, changed_zones=changed,
                joint_delta=float(delta.mean()), ci95=ci))
            lines.append(f'| {a} vs {b} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for kind in ['independent', 'markov']:
            rr = rows[kind]
            published = [r for r in rr if r['hod_zone'] is not None]
            reasons = dict(Counter(r['path_fallback_reason'] for r in published if r.get('path_fallback_reason') is not None))
            fallbacks.append(dict(method=kind, width_model=wm, published=len(published),
                active=sum(r.get('path_fallback_reason') is None for r in published), reasons=reasons))
        for year in range(2019, 2025):
            for kind, rr in rows.items():
                annual.append(dict(width_model=wm, year=year, method=kind,
                    **evaluate([r for r in rr if r['session'].startswith(str(year))])))
    lines += ['', '## Causal fallback diagnostics', '', '```json', json.dumps(fallbacks, indent=2), '```', '',
              '## Annual coverage on all eligible sessions', '',
              '| Cap | Year | Method | Sessions | Joint % |', '|---|---|---|---:|---:|']
    for r in annual:
        lines.append(f'| {r["width_model"]} | {r["year"]} | {r["method"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines += ['', '## Limits', '',
              'The two-coordinate Markov state can omit persistent regimes and accumulate errors through artificial recombination.',
              'Finite512 simulation and Scott smoothing remain approximations. Scenario masses are not calibrated success probabilities.',
              'Blocks from a session are dependent, not independent days. Exact signature counts refer to distinct donor sessions.',
              'Repeated validation and unadjusted intervals do not provide independent confirmation. Calendar, ATR, vintage and receipt limitations remain.',
              'No state, K, seed, path-budget, signature, kernel or cap grid follows a negative result in this branch.',
              'FinalNQ2025+closed, W1/W2 unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a', encoding='utf-8') as f:
        f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons, annual_all_methods=annual,
        primary_coverage_denominator=1551, causal_fallbacks=fallbacks, path_verification=audit)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
