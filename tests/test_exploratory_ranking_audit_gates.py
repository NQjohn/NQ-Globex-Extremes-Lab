"""Synthetic aggregate files only; no forecast or price data."""
import json

import pytest

from scripts import build_exploratory_midnight_ranking as ranking


@pytest.mark.parametrize('gate_state', ['failed', 'pending'])
@pytest.mark.parametrize('candidate', ['EXP-20261126-061', 'EXP-20261126-062'])
def test_failed_or_pending_high_score_is_retained_but_never_ranked(tmp_path, monkeypatch, gate_state, candidate):
    monkeypatch.setattr(ranking, 'ROOT', tmp_path)
    (tmp_path/'results').mkdir()
    (tmp_path/'reports').mkdir()
    code = tmp_path/ranking.CODE
    code.parent.mkdir()
    code.write_text('synthetic code identity', encoding='utf-8')
    for experiment, wins, commit in [('EXP-20261125-022', 100, 'a'*40), (candidate, 1000, 'b'*40)]:
        results = []
        for cap in ('W1', 'W2'):
            results.append({'mode': 'midnight', 'width_model': cap, 'model': 'invented',
                'metrics': {'sessions': 1551, 'fully_successful': wins, 'joint_accuracy': wins/1551,
                    'hod_accuracy': 1., 'lod_accuracy': 1., 'valid_predictions': 1545,
                    'missing_predictions': 6, 'unscorable_targets': 23}})
        source = {'config': {'evaluation_start': '2019-01-01', 'evaluation_end': '2024-12-31'},
                  'code_commit': commit, 'results': results}
        (tmp_path/'results'/f'{experiment}.json').write_text(json.dumps(source), encoding='utf-8')
    if gate_state == 'failed':
        gate = ({'schema': 'FED_POLICY_PREDICTIONS_V54_INDEPENDENT_AUDIT',
                 'final_freeze': 'b'*40, 'audit_passed': False, 'errors': [{'error': 'invented'}]}
                if candidate.endswith('061') else
                {'freeze_commit': 'b'*40, 'audit_passed': False, 'failures': [{'error': 'invented'}]})
        (tmp_path/ranking.ADDITIONAL_AUDIT_GATES[candidate]).write_text(json.dumps(gate), encoding='utf-8')
    ranking.main('EXP-20261126-062')
    summary = json.loads((tmp_path/(ranking.PREFIX+'.json')).read_text(encoding='utf-8'))
    assert summary['evaluations'] == 4 and summary['ranked_evaluations'] == summary['unranked_evaluations'] == 2
    assert summary['target30_observed'] is False
    assert all(row['experiment_id'] == 'EXP-20261125-022' for row in summary['best'].values())
    csv = (tmp_path/(ranking.PREFIX+'.csv')).read_text(encoding='utf-8')
    assert candidate in csv and 'not_ranked' in csv
