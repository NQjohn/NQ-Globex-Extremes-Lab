"""Synthetic gate tests: no market files, model fit or statistical estimator."""
from dataclasses import FrozenInstanceError, replace
import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import ndtr

from src.numerics import correlated_selection_v55 as selection
from src.numerics import correlated_kernel_v55r1 as r1


def fixture(span=.3):
    means = np.array([[.1, .2], [.7, .4], [1e6, 1e6]])
    other = np.zeros((3, 3))
    other[0, 0] = .3  # Invented unchanged other-state contribution.
    return selection.CapInput([0., .5, 1.], [0., .6, 1.2], span,
        means, (.4, .6), [.1, .15, .1], other)


def original_event_quad(xinterval, yinterval, rho):
    """Independent conditional integral, with14sigma omitted-tail bound."""
    a, b = max(xinterval[0], -14.), min(xinterval[1], 14.)
    if a >= b:
        return 0., 2*ndtr(-14.)
    s = math.sqrt(1-rho*rho)

    def density(z):
        c, d = (yinterval[0]-rho*z)/s, (yinterval[1]-rho*z)/s
        mass = ndtr(-c)-ndtr(-d) if c >= 0 else ndtr(d)-ndtr(c)
        return math.exp(-z*z/2)/math.sqrt(2*math.pi)*mass

    points = sorted(set([a, b]+([0.] if a < 0 < b else [])))
    value, error = 0., 2*ndtr(-14.)
    for lo, hi in zip(points[:-1], points[1:]):
        result = quad(density, lo, hi, epsabs=2e-13, epsrel=2e-12, limit=300, full_output=1)
        assert len(result) == 3
        value += result[0]
        error += result[1]
    return value, error


def quad_full_grid(spec, rho):
    result = np.asarray(spec.other_state_scores).copy()
    errors = np.zeros_like(result)
    for i, x in enumerate(spec.x_starts):
        for j, y in enumerate(spec.y_starts):
            for mean, weight in zip(spec.means, spec.weights):
                xinterval = ((x-mean[0])/spec.scales[0], (x+spec.span-mean[0])/spec.scales[0])
                yinterval = ((y-mean[1])/spec.scales[1], (y+spec.span-mean[1])/spec.scales[1])
                numerator, numerator_error = original_event_quad(xinterval, yinterval, rho)
                denominator, denominator_error = original_event_quad((-mean[0]/spec.scales[0], np.inf), (-mean[1]/spec.scales[1], np.inf), rho)
                assert denominator > denominator_error
                result[i, j] += weight*numerator/denominator
                errors[i, j] += weight*(numerator_error+denominator_error)/(denominator-denominator_error)
    return result, errors


@pytest.mark.parametrize('rho', [-.95, -.6, .6, .95])
@pytest.mark.parametrize('span', [.01, .3, 1.])
def test_independent_full_grid_direct_recurrence_and_quad(rho, span):
    spec = fixture(span)
    scores, estimate = selection.evaluate_cap(spec, rho)
    independent = selection.independent_full_grid(spec, rho, estimate.order)
    oracle, oracle_errors = quad_full_grid(spec, rho)
    assert np.max(np.abs(scores-independent)) < 3e-14
    assert np.all(np.abs(scores-oracle) <= estimate.total_analytic_error_bound+oracle_errors+selection.FP_ALLOWANCE)
    winner = selection.all_contender_winner(scores, estimate.total_analytic_error_bound)
    assert winner.resolved
    assert winner.index == (0, 0)
    assert np.unravel_index(np.argmax(oracle), oracle.shape) == winner.index
    assert selection.all_contender_winner(oracle, oracle_errors).index == winner.index
    assert abs(scores[winner.index]-oracle[winner.index]) <= selection.FP_ALLOWANCE+oracle_errors[winner.index]


@pytest.mark.parametrize('rho', [-.95, .6, .95])
def test_both_caps_resolve_before_either_publication_request(rho):
    publication = selection.evaluate_publication({'W1': fixture(.3), 'W2': fixture(.5)}, rho)
    assert publication.correlated_publication_requested
    assert not publication.use_original022_for_both
    assert publication.reason == 'both_caps_resolved'
    assert [cap.cap for cap in publication.caps] == ['W1', 'W2']
    assert all(cap.winner.resolved for cap in publication.caps)


@pytest.mark.parametrize('rho', [-.95, .6, .95])
def test_unresolved_cap_forces_original_for_both_and_quad_confirms_tie(rho):
    resolved = fixture()
    tied = replace(resolved, x_starts=[0., 0., 0.], y_starts=[0., 0., 0.], other_state_scores=np.full((3, 3), .1))
    scores, estimate = selection.evaluate_cap(tied, rho)
    oracle, oracle_errors = quad_full_grid(tied, rho)
    assert np.max(oracle)-np.min(oracle) == 0
    assert np.all(np.abs(scores-oracle) <= estimate.total_analytic_error_bound+oracle_errors+selection.FP_ALLOWANCE)
    assert not selection.all_contender_winner(oracle, oracle_errors).resolved
    for caps in ({'W1': resolved, 'W2': tied}, {'W2': resolved, 'W1': tied}):
        decision = selection.evaluate_publication(caps, rho)
        assert decision.use_original022_for_both
        assert not decision.correlated_publication_requested
        assert decision.reason == 'unresolved_cap'


def test_all_contenders_not_only_second_ranked_score():
    scores = [[.6, .599, .1]]
    errors = [[0., 0., .6]]
    result = selection.all_contender_winner(scores, errors)
    assert not result.resolved  # Low-ranked score has the largest rival upper.
    assert result.index is None


def test_strict_separation_and_fixed_allowance_on_every_candidate():
    fixed = selection.FP_ALLOWANCE
    assert fixed == 1e-8
    assert not selection.all_contender_winner([[.1, .1]], [[0., 0.]]).resolved
    assert not selection.all_contender_winner([[.1, .1+fixed]], [[0., 0.]]).resolved
    assert selection.all_contender_winner([[.1, .1+3*fixed]], [[0., 0.]]).index == (0, 1)
    assert selection.all_contender_winner([[.1]], [[0.]]).resolved


@pytest.mark.parametrize('scores,errors', [([[1e308]], [[1e308]]), ([[-1e308]], [[1e308]]), ([[1e308, .1]], [[1e308, 0.]])])
def test_standalone_contender_endpoint_overflow_never_resolves(scores, errors):
    with pytest.raises(selection.RecoverableNumericalError, match='endpoint overflow'):
        selection.all_contender_winner(scores, errors)


def test_quad_oracle_retains_weighted_numerator_and_denominator_uncertainty(monkeypatch):
    def invented_integral(xinterval, yinterval, rho):
        return (.5, .02) if np.isinf(xinterval[1]) else (.2, .01)
    monkeypatch.setattr(__import__(__name__, fromlist=['original_event_quad']), 'original_event_quad', invented_integral)
    spec = selection.CapInput([0.], [0.], .3, [[.2, .3]], (.4, .6), [.4], np.zeros((1, 1)))
    values, errors = quad_full_grid(spec, .6)
    assert values[0, 0] == pytest.approx(.4*.2/.5)
    assert errors[0, 0] == pytest.approx(.4*(.01+.02)/(.5-.02))


@pytest.mark.parametrize('rho', [-.95, .6, .95])
def test_distinct_close_contenders_unresolved_and_quad_probabilities_agree(rho):
    spec = selection.CapInput([0., 1e-10], [0.], .3, [[.2, .3]], (.4, .6), [.4], np.full((2, 1), .1))
    scores, estimate = selection.evaluate_cap(spec, rho)
    oracle, oracle_errors = quad_full_grid(spec, rho)
    assert np.all(np.abs(scores-oracle) < selection.FP_ALLOWANCE+oracle_errors)
    assert abs(oracle[0, 0]-oracle[1, 0]) < 2*selection.FP_ALLOWANCE
    assert not selection.all_contender_winner(scores, estimate.total_analytic_error_bound).resolved
    assert not selection.all_contender_winner(oracle, oracle_errors).resolved
    decision = selection.evaluate_publication({'W1': spec, 'W2': spec}, rho)
    assert decision.use_original022_for_both


def test_explicit_invented_four_state_contributions_stay_unchanged():
    xs, ys, span = np.array([0., .2]), np.array([0., .3]), .4
    zero_x, zero_y = (xs == 0).astype(float), (ys == 0).astype(float)
    mx = (ndtr((xs+span-.3)/.4)-ndtr((xs-.3)/.4))/ndtr(.3/.4)
    my = (ndtr((ys+span-.2)/.6)-ndtr((ys-.2)/.6))/ndtr(.2/.6)
    # States0,1,2: mass .1 at both atoms, .2 positiveX/zeroY, .15 zeroX/positiveY.
    other = .1*zero_x[:, None]*zero_y+.2*mx[:, None]*zero_y+.15*zero_x[:, None]*my
    spec = selection.CapInput(xs, ys, span, [[.2, .3], [.7, .8]], (.4, .6), [.3, .25], other)
    scores, estimate = selection.evaluate_cap(spec, .6)
    positive_only = r1.weighted_positive_grid(xs, ys, span, spec.means, spec.scales, spec.weights, .6)
    assert np.array_equal(scores, positive_only.values+other)
    oracle, oracle_errors = quad_full_grid(spec, .6)
    assert np.all(np.abs(scores-oracle) < selection.FP_ALLOWANCE+oracle_errors)
    assert np.all(np.abs(scores-selection.independent_full_grid(spec, .6, estimate.order)) < 3e-14)


@pytest.mark.parametrize('cap', ['W1', 'W2'])
@pytest.mark.parametrize('kind', ['upper_addition', 'standardization', 'quadrant_standardization'])
def test_finite_overflow_is_recoverable_whole_publication_failure(cap, kind):
    spec = fixture()
    if kind == 'upper_addition':
        broken = replace(spec, x_starts=[1e308]*3, span=1e308)
    elif kind == 'standardization':
        broken = replace(spec, x_starts=[1e308]*3, scales=[1e-308, .6])
    else:
        broken = replace(spec, means=np.array([[1e308, .2], [.7, .4], [1e6, 1e6]]), scales=[1e-308, .6])
    # Shared means/scales/weights remain identical on both caps. Only one cap
    # overflows for the first two cases; the third correctly fails both.
    other = replace(spec, means=broken.means, scales=broken.scales)
    with pytest.raises(selection.RecoverableNumericalError):
        selection.evaluate_cap(broken, .6)
    decision = selection.evaluate_publication({cap: broken, ('W2' if cap == 'W1' else 'W1'): other}, .6)
    assert decision.use_original022_for_both
    assert decision.reason == 'recoverable_numerical_failure'
    assert any(item.numerical_error for item in decision.caps)


@pytest.mark.parametrize('field,value', [
    ('x_starts', [np.inf, .5, 1.]), ('y_starts', [0., np.nan, 1.]),
    ('span', np.inf), ('means', [[-.1, 0.]]), ('scales', [0., 1.]),
    ('weights', [.5, .5, .5]), ('other_state_scores', np.full((3, 3), .9)),
])
def test_schema_errors_are_not_silent_fallbacks(field, value):
    spec = replace(fixture(), **{field: value})
    with pytest.raises(selection.SchemaError):
        selection.evaluate_publication({'W1': spec, 'W2': fixture()}, .6)


def test_invalid_cap_set_and_inconsistent_shared_donors():
    with pytest.raises(selection.SchemaError):
        selection.evaluate_publication({'W1': fixture()}, .6)
    with pytest.raises(selection.SchemaError):
        selection.evaluate_publication({'W1': fixture(), 'W2': replace(fixture(), scales=[.3, .6])}, .6)
    for rho in (np.nan, np.inf, 1., -.951):
        with pytest.raises(selection.SchemaError):
            selection.evaluate_publication({'W1': fixture(), 'W2': fixture()}, rho)


def test_numerical_r1_failure_is_typed_and_atomic(monkeypatch):
    def fail(*args, **kwargs):
        raise ArithmeticError('Invented failure')
    monkeypatch.setattr(r1, 'weighted_positive_grid', fail)
    with pytest.raises(selection.RecoverableNumericalError):
        selection.evaluate_cap(fixture(), .6)
    decision = selection.evaluate_publication({'W1': fixture(), 'W2': fixture()}, .6)
    assert decision.use_original022_for_both
    assert len(decision.caps) == 2
    assert all(cap.numerical_error for cap in decision.caps)


def test_rho_zero_requests_intact_original_without_correlated_calls(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Zero route must not call correlated grid')
    monkeypatch.setattr(r1, 'weighted_positive_grid', forbidden)
    decision = selection.evaluate_publication({'W1': fixture(), 'W2': fixture()}, 0.)
    assert decision.use_original022_for_both
    assert not decision.correlated_publication_requested
    assert decision.reason == 'rho_zero_original022_identity'
    assert decision.caps == ()


def test_zero_grid_independent_identity_and_immutable_decision():
    spec = fixture()
    score, _ = selection.evaluate_cap(spec, 0.)
    independent = selection.independent_full_grid(spec, 0., 0)
    assert np.array_equal(score, independent)
    decision = selection.evaluate_publication({'W1': spec, 'W2': spec}, .6)
    with pytest.raises(FrozenInstanceError):
        decision.reason = 'changed_after_publication'
    # Returned decision contains scalar/tuple snapshots, no mutable input grids.
    before = repr(decision)
    spec.means[:] = 0
    spec.other_state_scores[:] = 0
    assert repr(decision) == before


def test_schema_snapshot_and_no_state_truth_selector():
    original = fixture()
    snapshot = selection.validate_cap(original)
    original.means[:] = 1
    assert not np.array_equal(snapshot.means, original.means)
    import inspect
    source = inspect.getsource(selection)
    for forbidden in ('read_parquet', 'read_csv', 'read_json', 'MonthlyDistribution', 'forecast(', 'realized_state'):
        assert forbidden not in source


def test_frozen_r1_source_unchanged():
    import hashlib
    from pathlib import Path
    assert hashlib.sha256(Path(r1.__file__).read_bytes()).hexdigest() == '6e7d00aed4f57017fbff0037170271611dd697c25ad6fa6cc6f904d6ddcb8ac0'
