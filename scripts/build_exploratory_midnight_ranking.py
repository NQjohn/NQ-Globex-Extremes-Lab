"""Rank saved aggregate evaluations; never read prices or prediction journals."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'results/EXPLORATORY_MIDNIGHT_RANKING'
CODE = 'scripts/build_exploratory_midnight_ranking.py'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(through):
    assert re.fullmatch(r'EXP-\d{8}-\d{3}', through)
    rows, sources, excluded = [], [], []
    for path in sorted((ROOT/'results').glob('EXP-*.json')):
        if not re.fullmatch(r'EXP-\d{8}-\d{3}', path.stem) or path.stem > through:
            continue
        source = json.loads(path.read_text(encoding='utf-8'))
        cfg = source.get('config', {})
        if (cfg.get('evaluation_start'), cfg.get('evaluation_end')) != ('2019-01-01', '2024-12-31'):
            excluded.append(dict(file=path.name, reason='Different or unspecified evaluation bounds'))
            continue
        included = 0
        for result in source.get('results', []):
            metrics = result['metrics']
            if result['mode'] != 'midnight' or result['width_model'] not in ('W1', 'W2') or metrics['sessions'] != 1551:
                continue
            successes = metrics['fully_successful']
            assert isinstance(successes, int) and 0 <= successes <= 1551
            assert abs(successes/1551-metrics['joint_accuracy']) < 1e-12
            assert 0 <= metrics['joint_accuracy'] <= min(metrics['hod_accuracy'], metrics['lod_accuracy'])+1e-12
            valid, missing = metrics.get('valid_predictions'), metrics.get('missing_predictions')
            if valid is not None and missing is not None:
                assert valid+missing == 1551
            rows.append(dict(experiment_id=path.stem, model=result['model'], width_model=result['width_model'],
                sessions=1551, joint_successes=successes, joint_accuracy=metrics['joint_accuracy'],
                hod_accuracy=metrics['hod_accuracy'], lod_accuracy=metrics['lod_accuracy'],
                valid_predictions=valid, missing_predictions=missing,
                unscorable_targets=metrics.get('unscorable_targets'), mean_width=metrics.get('mean_width'),
                frozen_code_commit=source.get('code_commit'),
                source_result=str(path.relative_to(ROOT)).replace('\\', '/'), source_sha256=sha(path),
                verification_file=(f'results/{path.stem}_VERIFICATION.json'
                    if (ROOT/f'results/{path.stem}_VERIFICATION.json').exists() else None),
                status='exploratory_repeatedly_consulted_validation'))
            included += 1
        if included:
            sources.append(dict(file=str(path.relative_to(ROOT)).replace('\\', '/'), sha256=sha(path), evaluations=included))
    rows.sort(key=lambda r: (r['width_model'], -r['joint_successes'], r['experiment_id'], r['model']))
    assert rows and sum(s['evaluations'] for s in sources) == len(rows)
    best = {wm: next(r for r in rows if r['width_model'] == wm) for wm in ['W1', 'W2']}
    with (ROOT/f'{PREFIX}.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(through_experiment=through, eligible_sessions=1551,
        evaluation_start='2019-01-01', evaluation_end='2024-12-31', mode='midnight', width_models=['W1', 'W2'],
        evaluations=len(rows), source_experiments=len(sources), best=best,
        target30_observed=any(r['joint_accuracy'] >= .3 for r in rows),
        controls_and_repeated_models_included=True,
        caveats=['Rows are saved evaluations, not independent experiments or confirmations.',
            'Identical controls remain listed; ranking does not establish distinct sources of predictive information.',
            'This aggregates saved all-session metrics; source cohorts and widths are not independently reaudited here.',
            'Earlier source files without this verification filename can have separate historical audits.',
            'Repeated validation and unadjusted selection remain exploratory; no production activation.'],
        source_results=sources, excluded_source_files=excluded,
        code=CODE, code_sha256=sha(ROOT/CODE), price_rows_read=0, prediction_journals_read=0,
        holdout_price_rows_read=0, production_allowed=False)
    (ROOT/f'{PREFIX}.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    lines = ['# Saved exploratory midnight evaluations', '',
        f'Through {through}: {len(rows)} evaluations from {len(sources)} saved experiment files, each with1551sessions and2019–2024bounds.',
        'This is a permanent aggregate ranking, including controls and repeated models. Evaluations are not independent experiments.',
        'Only saved aggregate results were read; no price, forecast journal or final-test data was opened.',
        'Missing forecasts and unknown targets remain failures in the saved all-session metrics. Widths and cohorts inherit each source audit.',
        'The ranking does not correct adaptive selection or replace independent/prospective validation.', '',
        '| Cap | Experiment | Model | Joint successes /1551 | Joint % | HOD % | LOD % |',
        '|---|---|---|---:|---:|---:|---:|']
    for wm in ['W1', 'W2']:
        for row in [r for r in rows if r['width_model'] == wm][:10]:
            lines.append(f'| {wm} | {row["experiment_id"]} | {row["model"]} | {row["joint_successes"]} | {100*row["joint_accuracy"]:.4f} | {100*row["hod_accuracy"]:.4f} | {100*row["lod_accuracy"]:.4f} |')
    lines += ['', '[All evaluations](../results/EXPLORATORY_MIDNIGHT_RANKING.csv).',
              '[Source identities and caveats](../results/EXPLORATORY_MIDNIGHT_RANKING.json).', '',
              '30% observed: '+str(summary['target30_observed'])+'. Final2025+closed; no production activation.']
    (ROOT/'reports/EXPLORATORY_MIDNIGHT_RANKING.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(json.dumps(dict(evaluations=len(rows), experiments=len(sources), best=best,
                         target30_observed=summary['target30_observed']), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--through', required=True)
    main(parser.parse_args().through)
