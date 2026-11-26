"""Preserve the fixed contrast and mark any failed audit globally unranked."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.metrics import block_ci, evaluate

EXP = 'EXP-20261126-062'
FREEZE = '46eccb2f04931fbc9d2ad4d355dd4a465bfacd93'


def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8'))


def hits(rows):
    return np.array([int(r.get('hod_zone') is not None and r.get('lod_zone') is not None
        and r.get('hod') is not None and r.get('lod') is not None
        and r['hod_zone'][0] <= r['hod'] <= r['hod_zone'][1]
        and r['lod_zone'][0] <= r['lod'] <= r['lod_zone'][1]) for r in rows])


def main():
    result = read(f'results/{EXP}.json')
    numerical = read('results/CORRELATED_RENDERER_V55_INDEPENDENT_AUDIT.json')
    generic = read(f'results/{EXP}_VERIFICATION.json')
    assert result['code_commit'] == numerical['freeze_commit'] == FREEZE
    numerical_passed = numerical['audit_passed'] is True and not numerical['failures']
    assert numerical['attempted'] == 1551
    assert generic['metric_and_state_recomputation'] == generic['sha256'] == 'passed'
    assert generic['rows_verified'] == 6204 and generic['forecasts_verified'] == 6180
    assert generic['holdout_price_rows_read'] == 0
    manifest = read(f'data/manifests/{EXP}.json')
    rows = {}
    for item in manifest['journals']:
        path = item['file'].replace('\\', '/')
        raw = (ROOT/path).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == item['sha256']
        journal = json.loads(raw)
        key = (journal[0]['model_family'], path.rsplit('_', 2)[-2])
        assert key not in rows and len(journal) == 1551
        rows[key] = journal
    results = []
    comparisons = []
    for cap in ('W1', 'W2'):
        baseline = rows['original022_identity', cap]
        challenger = rows['correlated_pearson', cap]
        assert [r['session'] for r in baseline] == [r['session'] for r in challenger]
        for method in ('original022_identity', 'correlated_pearson'):
            metrics = evaluate(rows[method, cap])
            assert metrics['missing_predictions'] == 6 and metrics['unscorable_targets'] == 23
            saved = next(r['metrics'] for r in result['results'] if r['method'] == method and r['width_model'] == cap)
            assert metrics == saved
            results.append({'method': method, 'width_model': cap, 'metrics': metrics})
        delta = hits(challenger)-hits(baseline)
        comparisons.append({'width_model': cap, 'paired_joint_delta': float(delta.mean()),
            'paired_ci95': block_ci(delta, block=10, repetitions=2000, seed=271828),
            'gained_sessions': int((delta == 1).sum()), 'lost_sessions': int((delta == -1).sum())})
    decisions = Counter()
    with (ROOT/'data/processed'/f'{EXP}_correlated_pearson_numerical_audit.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            decision = json.loads(line)['audit']['decision']
            decisions[decision if isinstance(decision, str) else decision['reason']] += 1
    assert sum(decisions.values()) == 1545
    summary = {'experiment_id': EXP, 'freeze_commit': FREEZE, 'results': results,
        'primary_comparison': 'correlated Pearson minus original022 identity', 'comparisons': comparisons,
        'publication_decisions': dict(decisions), 'eligible_sessions': 1551, 'published_sessions': 1545,
        'bootstrap': {'circular_block_sessions': 10, 'repetitions': 2000, 'seed': 271828},
        'prior_verified_best': {'W1': 291/1551, 'W2': 96/1551},
        'diagnostic_observed_target30_reached': {r['width_model']: r['metrics']['joint_accuracy'] >= .3
            for r in results if r['method'] == 'correlated_pearson'},
        'validated_target30_reached': {r['width_model']: numerical_passed and r['metrics']['joint_accuracy'] >= .3
            for r in results if r['method'] == 'correlated_pearson'},
        'final_test_opened': False, 'width_caps_unchanged': True, 'production_allowed': False,
        'validation_reused_exploratory': True, 'numerical_audit_passed': numerical_passed,
        'rank_eligible': numerical_passed, 'numerical_audit_failures': numerical['failures'],
        'formal_floating_point_certificate': False, 'fixed_contrast_closed_after_evaluation': True}
    lines = ['# Midnight correlated renderer v55', '',
        f'Frozen experiment `{EXP}`, source commit `{FREEZE}`.', '',
        ('Both independent audits passed.' if numerical_passed else
         '**GLOBAL INVALID / UNRANKED.** Generic audit passed; the frozen independent numerical audit failed on9 sessions. The strict failure policy is retained. No repair, tolerance change or rerun occurred.'), '',
        '| Diagnostic method | Cap | Joint successes / ALL1551 | Diagnostic joint coverage |',
        '|---|---|---:|---:|']
    for item in results:
        m = item['metrics']
        lines.append(f"| {item['method']} | {item['width_model']} | {m['fully_successful']}/1551 | {100*m['joint_accuracy']:.6f}% |")
    lines += ['', 'Validated30% target by cap: '+str(summary['validated_target30_reached'])+'.']
    lines += ['', 'Descriptive paired changes only when globally invalid; circular ten-session blocks,2000 repetitions,seed271828:', '']
    for item in comparisons:
        ci = item['paired_ci95']
        lines.append(f"- {item['width_model']}: {100*item['paired_joint_delta']:+.6f} percentage points;95% interval [{100*ci[0]:+.6f},{100*ci[1]:+.6f}].")
    lines += ['', f'Publication decisions on1545 available forecasts: `{dict(decisions)}`. Six missing forecasts remain failures;23 unknown targets remain failures in ALL1551.', '',
        'The numerical audit completed1536 both-method published-query checks and6 missing-query diagnostics. Nine control-first failures prevented the corresponding correlated checks. The readonly incident identifies only9 control mass scalars differing by1–2ULP (maximum1.3877787807814457e-17); all3102 control-cap zones, widths, probabilities, Scott scales, effective supports and lineage metadata match. The underlying floating-point mechanism is unproven. See `results/CORRELATED_RENDERER_V55_PARITY_INCIDENT.json`.', '',
        'Both caps fall back together to intact original022 on an unresolved/numerical decision. Correlated positive-quadrant truncation changes marginal laws; Scott diagonal scales remain fixed. Numerical agreement uses disclosed engineering padding and independent grids/quadrature, not a formal IEEE certificate.', '',
        'This fixed contrast is complete; no rho, bandwidth, window, seed, cap or subgroup tuning follows these results. Validation has been reused and remains exploratory. Inherited closed-session ATR proxy, partly certified calendar and uncertified IV vintages remain limitations. Final NQ2025+ stays closed; production remains prohibited.30% is a target, never an assumed result.', '']
    targets = [(ROOT/'reports/MIDNIGHT_CORRELATED_RENDERER_V55.md', '\n'.join(lines)),
               (ROOT/'results/MIDNIGHT_CORRELATED_RENDERER_V55_SUMMARY.json', json.dumps(summary, indent=2)+'\n')]
    assert all(not path.exists() for path, _ in targets)
    for path, text in targets:
        with path.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(text)
    print(json.dumps({'results': [{'method': r['method'], 'cap': r['width_model'], 'joint': r['metrics']['joint_accuracy']} for r in results], 'decisions': dict(decisions)}))


if __name__ == '__main__':
    main()
