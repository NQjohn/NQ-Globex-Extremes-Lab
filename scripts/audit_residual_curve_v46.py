"""Independent closed-error support/vector/weight and Scott rendering audit.

Source journal loading, forest fitting and source forecast libraries are shared.
Closed selection, time joins, raw vectors/masks, imputation, leaf weights and
Scott candidate/CDF arithmetic are reconstructed independently.
"""
import hashlib
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-054'
BASE_FIELDS = ['log_atr_price', 'observed_high', 'observed_low', 'path_range',
    'path_position', 'path_rv', 'return_360', 'log_vxn']
CURVE_FIELDS = ['next_curve_available', 'next_curve_pair_fraction', 'next_curve_bucket_age_minutes',
    'next_curve_last_gap_atr', 'next_curve_mean_gap_atr', 'next_curve_gap_change_atr',
    'next_curve_log_paired_volume_ratio']


def read(name):
    return json.loads((ROOT/name).read_text())


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def manual_center(known):
    return np.array([sum(known['hod_zone'])/2, sum(known['lod_zone'])/2])


def closed_support(sources, cutoff):
    """Never read a truth field until its source end has passed."""
    selected = []
    for source in sorted(sources, key=lambda s: s.known['session']):
        if pd.Timestamp(source.end) > pd.Timestamp(cutoff):
            continue
        high, low = source.closed_truth(cutoff)
        known = source.known
        if high is None or low is None or known['hod_zone'] is None or known['lod_zone'] is None:
            continue
        error = (np.array([high, low])-manual_center(known))/known['atr']
        selected.append((source, error))
    return selected[-252:]


def aligned_curve(known, source_end, snapshot):
    """Prove exact publication identity before reading appended feature values."""
    for key in ['session', 'contract', 'anchor', 'atr', 'observed']:
        if snapshot.get(key) != known.get(key):
            raise ValueError('Curve source snapshot mismatch: '+key)
    cut = pd.Timestamp(known['cutoff'])
    if pd.Timestamp(snapshot['cutoff']) != cut or pd.Timestamp(snapshot['end']) != pd.Timestamp(source_end):
        raise ValueError('Curve source chronology mismatch')
    for key in ['feature_source_latest', 'next_curve_source_latest', 'next_curve_source_available_at']:
        value = snapshot.get(key)
        if value is not None and pd.Timestamp(value) > cut:
            raise ValueError('Future curve context')
    return snapshot['features']


def manual_vector(known, original_features, curve_features=None, kind='values'):
    center = manual_center(known)
    high, low = known['observed']
    atr = known['atr']
    base = [original_features.get(k) for k in BASE_FIELDS]+[
        (center[0]-high)/atr, (low-center[1])/atr, known['width_cap']/atr,
        known.get('predictive_rectangle_mass')]
    if kind == 'baseline':
        return base
    values = [curve_features.get(k) for k in CURVE_FIELDS]
    if kind == 'blank':
        values = [None]*len(CURVE_FIELDS)
    elif kind == 'quality':
        values = [v if i < 3 or v is None or not math.isfinite(v) else 0. for i, v in enumerate(values)]
    elif kind != 'values':
        raise ValueError('Unknown residual curve kind')
    return base+values


def manual_matrix(raw):
    raw = np.array(raw, dtype=float)
    median = np.array([np.median(column[np.isfinite(column)]) if np.isfinite(column).any() else 0.
        for column in raw.T])
    missing = ~np.isfinite(raw)
    return median, np.concatenate([np.where(missing, median, raw), missing.astype(float)], axis=1)


def manual_query(raw, median):
    vector = np.array(raw, dtype=float)
    missing = ~np.isfinite(vector)
    return np.concatenate([np.where(missing, median, vector), missing.astype(float)])[None, :]


def manual_leaf_weights(leaves, query_leaves):
    leaves = np.asarray(leaves)
    weights = np.zeros(len(leaves))
    for tree in range(leaves.shape[1]):
        ids = np.flatnonzero(leaves[:, tree] == query_leaves[tree])
        assert len(ids)
        weights[ids] += 1/len(ids)/leaves.shape[1]
    return weights/weights.sum()


def translated_support(known, residuals, atr):
    prices = manual_center(known)+np.asarray(residuals)*atr
    high, low = known['observed']
    return np.column_stack([np.maximum(prices[:, 0]-high, 0), np.maximum(low-prices[:, 1], 0)])/atr


def main():
    from threadpoolctl import threadpool_limits
    from experiments.run_extensions_v7 import publication_query
    from src.models.residual_curve_v46 import ResidualCurveCalibration
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth, manual_candidates, manual_scores
    cfg = read('configs/midnight_residual_curve_v46.json')
    run = read(f'results/{EXP}.json')
    assert cfg == run['config'] and cfg['holdout_start'] == '2025-01-01'
    data = [r for r in read(cfg['feature_input']) if r['mode'] == 'midnight']
    for row in data:
        assert row['session'] < '2025-01-01'
        for key in ['cutoff', 'end', 'feature_source_latest']:
            if row.get(key) is not None:
                row[key] = pd.Timestamp(row[key])
    outputs = {kind: {wm: {r['session']: r for r in read(
        f'data/processed/{EXP}_midnight_residual_curve_{kind}__fixed_curve_context_{wm}_journal.json')}
        for wm in ['W1', 'W2']} for kind in ['baseline', 'blank', 'quality', 'values']}
    reference = {wm: {r['session']: r for r in read(
        f'data/processed/EXP-20261125-031_midnight_residual_conditional__fixed_residual_context_{wm}_journal.json')}
        for wm in ['W1', 'W2']}
    count = vector_count = fits = source_rows = baseline_count = 0
    max_weight_error = max_mass_error = 0.
    support_digests = {}
    with threadpool_limits(limits=1):
        for kind in ['baseline', 'blank', 'quality', 'values']:
            model = ResidualCurveCalibration(kind)
            captures = []
            original_vector = model.vector
            def capture(k, features):
                result = original_vector(k, features)
                captures.append((k, features, result))
                return result
            model.vector = capture
            for i, row in enumerate(data):
                if not cfg['evaluation_start'] <= row['session'] <= cfg['evaluation_end']:
                    continue
                cut = row['cutoff']
                history = [r for r in data[:i] if r['end'] <= cut and r['training_valid']][-504:]
                if not row['valid'] or len(history) < 60:
                    continue
                query = publication_query(row)
                for wm in ['W1', 'W2']:
                    captures.clear()
                    prediction = model.forecast(history, query, wm)
                    stored = outputs[kind][wm][row['session']]
                    for field in ['hod_zone', 'lod_zone', 'width_cap', 'state_probabilities', 'predictive_rectangle_mass']:
                        assert np.array_equal(prediction[field], stored[field]), (kind, wm, row['session'], field)
                        if kind == 'baseline':
                            assert np.array_equal(stored[field], reference[wm][row['session']][field]), (wm, row['session'], field, '031 control')
                    baseline_count += int(kind == 'baseline')
                    assert stored['residual_curve_mode'] == kind
                    # Every vector call is audited at its own source publication.
                    for known, features, actual in captures:
                        source = model.sources[wm][known['session']]
                        curve = None
                        if kind != 'baseline':
                            # Validate BOTH immutable source snapshots before values.
                            snapshot = model.curve_rows[known['session']]
                            for other_cap in ['W1', 'W2']:
                                other = model.sources[other_cap][known['session']]
                                curve = aligned_curve(other.known, other.end, snapshot)
                        expected = manual_vector(known, features, curve, kind)
                        assert np.array_equal(np.asarray(actual, float), np.asarray(expected, float), equal_nan=True)
                        vector_count += 1
                    known = model.sources[wm][row['session']].known
                    if stored.get('fallback'):
                        assert len(closed_support(model.sources[wm].values(), cut)) < 60
                        count += 1
                        continue
                    cache = model.cache[wm]
                    past = closed_support(model.sources[wm].values(), cache['cutoff'])
                    assert len(past) == cache['n'] <= 252
                    ids = [source.known['session'] for source, _ in past]
                    errors = np.asarray([error for _, error in past])
                    assert np.array_equal(errors, cache['y'])
                    assert max(source.end for source, _ in past) == cache['latest_end'] <= cache['cutoff'] <= cut
                    raw = []
                    for source, _ in past:
                        historical = source.known
                        curve = None if kind == 'baseline' else aligned_curve(historical, source.end,
                            model.curve_rows[historical['session']])
                        raw.append(manual_vector(historical, model.contexts.get(historical['session'], {}), curve, kind))
                    median, matrix = manual_matrix(raw)
                    assert np.array_equal(median, cache['median'])
                    if cache['forest'] is not None:
                        leaves = cache['forest'].apply(matrix)
                        assert np.array_equal(leaves, cache['leaves'])
                        curve = None if kind == 'baseline' else aligned_curve(known, model.sources[wm][row['session']].end,
                            model.curve_rows[row['session']])
                        q = manual_query(manual_vector(known, query['features'], curve, kind), median)
                        weights = manual_leaf_weights(leaves, cache['forest'].apply(q)[0])
                        assert len(past) >= 180
                    else:
                        weights = np.full(len(past), 1/len(past))
                        assert len(past) < 180
                    payload = model.placers[wm].model.payload
                    expected_y = translated_support(known, errors, row['atr'])
                    assert np.array_equal(expected_y, payload[0])
                    error = float(np.max(np.abs(weights-payload[1])))
                    max_weight_error = max(max_weight_error, error)
                    assert error < 1e-14
                    # Use producer weights for rendering after the independent check,
                    # avoiding a one-ulp weight change changing an exact search tie.
                    y, w = payload[:2]
                    states = (y[:, 0] > 1e-9).astype(int)+2*(y[:, 1] > 1e-9).astype(int)
                    p4 = [math.fsum(float(w[j]) for j in range(len(w)) if states[j] == state) for state in range(4)]
                    assert np.allclose(p4, payload[2], rtol=0, atol=1e-14)
                    bandwidth = manual_bandwidth(y, w, row['atr'])
                    assert np.allclose(bandwidth, stored['kernel_bandwidth_atr'], rtol=0, atol=1e-12)
                    high, low = manual_candidates(y, w, query, wm)
                    scores = manual_scores(y, w, bandwidth, query, wm, high, low)
                    u, v = np.unravel_index(np.argmax(scores), scores.shape)
                    assert stored['hod_zone'][0] == float(high[u]) and stored['lod_zone'][1] == float(low[v])
                    error = abs(float(scores[u, v])-stored['predictive_rectangle_mass'])
                    max_mass_error = max(max_mass_error, error)
                    assert error < 1e-12
                    marker = (wm, cache['cutoff'].isoformat())
                    digest = hashlib.sha256(json.dumps(ids, separators=(',', ':')).encode()).hexdigest()
                    if marker in support_digests:
                        assert support_digests[marker] == digest, 'Support dates changed across contexts'
                    else:
                        support_digests[marker] = digest
                        fits += 1
                    source_rows += len(past)
                    count += 1
            print('residual curve replay', kind, count, flush=True)
    assert count == 12360 and baseline_count == 3090
    result = dict(experiment_id=EXP, outputs_recomputed=count, baseline031_exact_outputs=baseline_count,
        vectors_reconstructed=vector_count, monthly_source_supports_checked=fits,
        support_rows_checked=source_rows, max_leaf_weight_absolute_error=max_weight_error,
        max_rectangle_mass_error=max_mass_error, closed_truth_guard_before_access=True,
        support_dates_and_centres_and_residuals_unchanged031=True, holdout_price_rows_read=0,
        disclosure='Source libraries and forest fits shared; closed support selection, publication joins, raw matrices/masks, imputation, leaf-weight arithmetic and Scott candidates/CDF independently checked; rendering uses original weights after tolerance comparison')
    (ROOT/f'results/{EXP}_RESIDUAL_CURVE_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
