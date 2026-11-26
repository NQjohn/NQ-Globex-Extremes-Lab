"""Record-count activity comparisons with every eligible session retained."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report, read, hits
from src.evaluation.metrics import block_ci, evaluate

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-056'
STEM = 'MIDNIGHT_RECORD_ACTIVITY_V48'


def main():
    refs = {'W1': ('EXP-20261125-022', 'smooth_scott__deviations'),
            'W2': ('EXP-20261126-054', 'residual_curve_values__fixed_curve_context')}
    base_report(EXP, STEM, 'Observed OHLCV1s record activity — v48', refs,
                report_date='26 novembre 2026')
    summary = read(f'results/{STEM}_SUMMARY.json')
    audit = read(f'results/{EXP}_ACTIVITY_VERIFICATION.json')
    features = read('data/manifests/record_activity_features_v48.json')
    examples = [r for r in read(features['output']) if r['mode'] == 'midnight'
                and '2019-01-01' <= r['session'] <= '2024-12-31']
    assert len(examples) == 1551
    available = sum(r['features']['record_activity_available'] == 1 for r in examples)
    lines = ['', '## Matched record-activity comparisons', '',
             'These are retained OHLCV1s record counts, not transactions, aggressor flow, quotes or certified unique seconds.',
             'A complete72-bar prefix is required for mean activity and temporal concentration. Absent bars are never filled with zero.',
             'Values minus quality preserves availability, observed coverage and every missingness bit.',
             f'Activity context is available on {available}/1551validation sessions. All1551 remain in every metric.',
             'W1 is the declared priority; W2 and all annual results are also reported.', '',
             '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
             '|---|---|---:|---:|---:|---|']
    comparisons = []
    annual = []
    for wm in ['W1', 'W2']:
        rows = {k: read(f'data/processed/{EXP}_midnight_activity_{k}__activity_context_{wm}_journal.json')
                for k in ['baseline', 'blank', 'quality', 'values']}
        for a, b in [('blank', 'baseline'), ('quality', 'blank'), ('values', 'quality'), ('values', 'baseline')]:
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
        for year in range(2019, 2025):
            for kind, rr in rows.items():
                annual.append(dict(width_model=wm, year=year, method=kind,
                    **evaluate([r for r in rr if r['session'].startswith(str(year))])))
    lines += ['', '## Annual coverage on all eligible sessions', '',
              '| Cap | Year | Method | Sessions | Joint % |', '|---|---|---|---:|---:|']
    for r in annual:
        lines.append(f'| {r["width_model"]} | {r["year"]} | {r["method"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines += ['', '## Interpretation and limits', '',
              'The feature builder decodes timestamps, availability, contract and record counts only. Original target and feature rows remain unchanged.',
              'Counts can overlap information in volume and native5s coverage. A gain would not establish a causal participation mechanism or independence from027.',
              'No window, threshold, ratio, year, cap or model-stage search follows a negative result in this branch.',
              'Repeated validation and unadjusted temporal intervals remain exploratory. Calendar, ATR, vintage and receipt limits persist.',
              'FinalNQ2025+closed, W1/W2 unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a', encoding='utf-8') as f:
        f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons, annual_all_methods=annual,
        primary_coverage_denominator=1551, activity_available_validation_sessions=available,
        activity_verification=audit, source_feature_manifest=features)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
