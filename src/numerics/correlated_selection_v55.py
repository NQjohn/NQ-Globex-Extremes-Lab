"""Synthetic selection gate only: no source data, estimator or predictor.

The fixed FP allowance is engineering padding, not an IEEE error certificate.
Only an all-contender strict winner on BOTH caps permits a correlated request.
"""
from dataclasses import dataclass
import math

import numpy as np
from scipy.special import ndtr

from src.numerics import correlated_kernel_v55r1 as kernel


SERIES_EPSILON = 1e-10
FP_ALLOWANCE = 1e-8
TAIL_CUTOFF = 12.
MAX_ABS_RHO = .95
CAPS = ('W1', 'W2')


class SchemaError(ValueError):
    """Invalid input contract: caller error, never a fallback justification."""


class RecoverableNumericalError(ArithmeticError):
    """Valid finite inputs could not be evaluated under frozen numerics."""


@dataclass(frozen=True)
class CapInput:
    x_starts: object
    y_starts: object
    span: float
    means: object
    scales: object
    weights: object
    other_state_scores: object


@dataclass(frozen=True)
class Winner:
    resolved: bool
    index: tuple | None
    lower: float | None
    upper: float | None
    rival_upper: float | None
    reason: str


@dataclass(frozen=True)
class CapDecision:
    cap: str
    winner: Winner | None
    numerical_error: str | None
    max_series_bound: float | None
    max_tail_bound: float | None
    order: int | None


@dataclass(frozen=True)
class PublicationDecision:
    use_original022_for_both: bool
    correlated_publication_requested: bool
    reason: str
    caps: tuple


def _array(value, name, ndim):
    try:
        array = np.array(value, dtype=float, copy=True)
    except (TypeError, ValueError, OverflowError) as exc:
        raise SchemaError(name+' must be numeric') from exc
    if array.ndim != ndim or np.any(~np.isfinite(array)):
        raise SchemaError(name+' must have finite entries and correct dimensions')
    return array


def validate_cap(spec):
    """Snapshot arrays so external later mutation cannot change the decision."""
    if not isinstance(spec, CapInput):
        raise SchemaError('Expected CapInput')
    xs, ys = _array(spec.x_starts, 'x_starts', 1), _array(spec.y_starts, 'y_starts', 1)
    means, scales = _array(spec.means, 'means', 2), _array(spec.scales, 'scales', 1)
    weights, other = _array(spec.weights, 'weights', 1), _array(spec.other_state_scores, 'other_state_scores', 2)
    try:
        span = float(spec.span)
    except (TypeError, ValueError, OverflowError) as exc:
        raise SchemaError('span must be numeric') from exc
    if not len(xs) or not len(ys) or len(xs) > 49 or len(ys) > 49 or len(means) > 504:
        raise SchemaError('Synthetic candidate/donor budget exceeded or empty candidate grid')
    if means.shape != (len(weights), 2) or scales.shape != (2,) or other.shape != (len(xs), len(ys)):
        raise SchemaError('Inconsistent shapes')
    if np.any(xs < 0) or np.any(ys < 0) or np.any(means < 0) or np.any(scales <= 0) or np.any(weights < 0):
        raise SchemaError('Invalid positive-state domain')
    if not np.isfinite(span) or span < 0 or np.any(other < 0) or np.any(other > 1):
        raise SchemaError('Invalid span or other-state scores')
    try:
        with np.errstate(over='raise', invalid='raise'):
            mass = float(weights.sum())
    except FloatingPointError as exc:
        raise SchemaError('Invalid total weight') from exc
    if mass > 1+1e-14 or np.any(other > 1-mass+1e-14):
        raise SchemaError('Other-state scores exceed their remaining probability mass')
    return CapInput(xs, ys, span, means, scales, weights, other)


def _validate_rho(rho):
    try:
        value = float(rho)
    except (TypeError, ValueError, OverflowError) as exc:
        raise SchemaError('rho must be finite') from exc
    if not np.isfinite(value) or abs(value) > MAX_ABS_RHO:
        raise SchemaError('rho outside fixed numerical domain')
    return value


def _check_standardization(spec):
    """All finite original inputs must yield finite standardized endpoints.

    True quadrant upper infinities are added only AFTER these checks. An
    overflow-generated infinity must never masquerade as an uncharged bound.
    """
    try:
        with np.errstate(over='raise', divide='raise', invalid='raise'):
            for starts, means, scale in zip((spec.x_starts, spec.y_starts), spec.means.T, spec.scales):
                upper = starts+spec.span
                lo = (starts[:, None]-means)/scale
                hi = (upper[:, None]-means)/scale
                quadrant = -means/scale
                if any(np.any(~np.isfinite(item)) for item in (upper, lo, hi, quadrant)):
                    raise FloatingPointError('Nonfinite standardized finite input')
    except FloatingPointError as exc:
        raise RecoverableNumericalError('Finite input overflow during standardization') from exc


def evaluate_cap(spec, rho):
    """Return a synthetic total grid; other three states supplied unchanged."""
    spec = validate_cap(spec)
    rho = _validate_rho(rho)
    _check_standardization(spec)
    try:
        with np.errstate(over='raise', divide='raise', invalid='raise'):
            estimate = kernel.weighted_positive_grid(spec.x_starts, spec.y_starts, spec.span,
                spec.means, spec.scales, spec.weights, rho, absolute_tolerance=SERIES_EPSILON)
            scores = estimate.values+spec.other_state_scores
    except (FloatingPointError, ArithmeticError, ValueError) as exc:
        raise RecoverableNumericalError('R1 numerical evaluation failed: '+str(exc)) from exc
    for array in (scores, estimate.series_error_bound, estimate.tail_error_bound):
        if np.any(~np.isfinite(array)):
            raise RecoverableNumericalError('Nonfinite numerical output')
    total_error = estimate.total_analytic_error_bound+FP_ALLOWANCE
    if np.any(estimate.series_error_bound < 0) or np.any(estimate.tail_error_bound < 0):
        raise RecoverableNumericalError('Negative numerical error bound')
    if np.any(scores < -total_error) or np.any(scores > 1+total_error):
        raise RecoverableNumericalError('Probability outside disclosed numerical allowance')
    return scores, estimate


def all_contender_winner(scores, analytic_errors):
    """Strictly separate one lower bound from EVERY rival upper bound.

    No ranking-only comparison and no post-outcome refinement. The fixed
    engineering allowance is applied to EACH candidate, not just the winner.
    """
    scores = _array(scores, 'scores', 2)
    errors = _array(analytic_errors, 'analytic_errors', 2)
    if errors.shape != scores.shape or not scores.size or np.any(errors < 0):
        raise SchemaError('Invalid contender/error grid')
    try:
        with np.errstate(over='raise', invalid='raise'):
            lower = scores-errors-FP_ALLOWANCE
            upper = scores+errors+FP_ALLOWANCE
    except FloatingPointError as exc:
        raise RecoverableNumericalError('Contender interval endpoint overflow') from exc
    if np.any(~np.isfinite(lower)) or np.any(~np.isfinite(upper)):
        raise RecoverableNumericalError('Nonfinite contender interval endpoint')
    candidate = int(np.argmax(lower))
    rivals = upper.ravel().copy()
    rivals[candidate] = -np.inf
    rival_upper = float(np.max(rivals)) if scores.size > 1 else None
    low, high = float(lower.ravel()[candidate]), float(upper.ravel()[candidate])
    resolved = rival_upper is None or low > rival_upper
    return Winner(resolved, tuple(int(i) for i in np.unravel_index(candidate, scores.shape)) if resolved else None,
                  low, high, rival_upper, 'strict_all_contender_separation' if resolved else 'overlapping_contenders')


def evaluate_publication(cap_inputs, rho):
    """Atomic prepublication policy: both resolve or original022 for BOTH.

    No predictions are published here. Return an immutable request only.
    Schema errors raise before any cap calculation; numerical failures are
    recoverable whole-publication decisions, never per-cap publication.
    """
    if not isinstance(cap_inputs, dict) or set(cap_inputs) != set(CAPS):
        raise SchemaError('Exactly W1 and W2 required')
    rho = _validate_rho(rho)
    validated = {cap: validate_cap(cap_inputs[cap]) for cap in CAPS}
    for name in ('means', 'scales', 'weights'):
        if not np.array_equal(getattr(validated['W1'], name), getattr(validated['W2'], name)):
            raise SchemaError('Both caps must share '+name)
    if rho == 0:
        # Request the intact original renderer. Do not select an altered grid
        # or reinterpret an original tie using the correlated gate.
        return PublicationDecision(True, False, 'rho_zero_original022_identity', ())
    decisions = []
    for cap in CAPS:
        try:
            scores, estimate = evaluate_cap(validated[cap], rho)
            winner = all_contender_winner(scores, estimate.total_analytic_error_bound)
            decisions.append(CapDecision(cap, winner, None, float(estimate.series_error_bound.max()),
                                         float(estimate.tail_error_bound.max()), estimate.order))
        except RecoverableNumericalError as exc:
            decisions.append(CapDecision(cap, None, str(exc), None, None, None))
    failed = any(item.numerical_error is not None for item in decisions)
    unresolved = any(item.winner is not None and not item.winner.resolved for item in decisions)
    fallback = failed or unresolved
    reason = 'recoverable_numerical_failure' if failed else ('unresolved_cap' if unresolved else 'both_caps_resolved')
    return PublicationDecision(fallback, not fallback, reason, tuple(decisions))


def independent_full_grid(spec, rho, order):
    """Independent synthetic validator: direct weighted-Hermite recurrence.

    Independent proxy handling and per-degree matrix accumulation; no R1
    coefficient/proxy/grid calls or V0 recurrence. Standard-normal CDF and
    matrix-product libraries are shared and remain an explicit limitation.
    """
    spec, rho = validate_cap(spec), _validate_rho(rho)
    _check_standardization(spec)
    if isinstance(order, bool) or not isinstance(order, (int, np.integer)) or not 0 <= order <= 1024:
        raise SchemaError('Invalid independent degree')
    if rho == 0:
        # Independent spelling of the original both-positive product.
        axes = []
        for starts, mu, band in zip((spec.x_starts, spec.y_starts), spec.means.T, spec.scales):
            mass = (ndtr((starts[:, None]+spec.span-mu)/band)-ndtr((starts[:, None]-mu)/band))/np.maximum(ndtr(mu/band), 1e-15)
            axes.append(np.clip(mass, 0, 1))
        return (axes[0]*spec.weights)@axes[1].T+spec.other_state_scores

    def coefficients(lower, upper):
        lo, hi = (item.copy() for item in np.broadcast_arrays(np.array(lower, float, copy=True), np.array(upper, float, copy=True)))
        # Deliberately independent proxy implementation.
        for endpoint in (lo, hi):
            endpoint[endpoint < -12.] = -np.inf
            endpoint[endpoint > 12.] = np.inf
        probability = np.where(lo >= 0, ndtr(-lo)-ndtr(-hi), ndtr(hi)-ndtr(lo))
        yield probability
        endpoints = np.stack((lo, hi))
        finite = np.isfinite(endpoints)
        z = np.where(finite, endpoints, 0.)
        previous = np.zeros_like(z)
        current = np.where(finite, np.exp(-z*z/2)/math.sqrt(2*math.pi), 0.)
        for n in range(1, order+1):
            yield (current[0]-current[1])/math.sqrt(n)
            previous, current = current, z*current/math.sqrt(n)-math.sqrt((n-1)/n)*previous

    denominator = np.zeros(len(spec.weights))
    dx = coefficients(-spec.means[:, 0]/spec.scales[0], np.inf)
    dy = coefficients(-spec.means[:, 1]/spec.scales[1], np.inf)
    for n, (a, b) in enumerate(zip(dx, dy)):
        denominator += rho**n*a*b
    if np.any(denominator <= 0) or np.any(~np.isfinite(denominator)):
        raise RecoverableNumericalError('Independent normalization failed')
    ax = coefficients((spec.x_starts[:, None]-spec.means[:, 0])/spec.scales[0],
                      (spec.x_starts[:, None]+spec.span-spec.means[:, 0])/spec.scales[0])
    ay = coefficients((spec.y_starts[:, None]-spec.means[:, 1])/spec.scales[1],
                      (spec.y_starts[:, None]+spec.span-spec.means[:, 1])/spec.scales[1])
    scores = spec.other_state_scores.copy()
    for n, (a, b) in enumerate(zip(ax, ay)):
        scores += (a*(rho**n*spec.weights/denominator))@b.T
    return scores


def benchmark_synthetic():
    """Complete two-cap gate, invented maximum shape; tracked allocation peak."""
    import time
    import tracemalloc
    from threadpoolctl import threadpool_limits

    rng = np.random.default_rng(551)
    means = rng.uniform(0, 3, (504, 2))
    means[:168] = 1e6
    weights = rng.uniform(.1, 1, 504)
    weights = weights/weights.sum()*.65
    starts = np.linspace(0, 3, 49)
    specs = {cap: CapInput(starts, starts, span, means, (.4, .6), weights, np.zeros((49, 49)))
             for cap, span in zip(CAPS, (.3, .5))}
    rows = []
    with threadpool_limits(limits=1):
        for rho in (-.95, .6, .95):
            tracemalloc.start()
            start = time.perf_counter()
            decision = evaluate_publication(specs, rho)
            seconds = time.perf_counter()-start
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            validation_start = time.perf_counter()
            differences, independent_winners = [], []
            for cap in CAPS:
                scores, estimate = evaluate_cap(specs[cap], rho)
                independent = independent_full_grid(specs[cap], rho, estimate.order)
                differences.append(float(np.max(np.abs(scores-independent))))
                check = all_contender_winner(independent, estimate.total_analytic_error_bound)
                independent_winners.append(check.index)
            rows.append(dict(rho=rho, seconds=seconds, traced_peak_bytes=peak,
                             use_original022_for_both=decision.use_original022_for_both,
                             reason=decision.reason, orders=[cap.order for cap in decision.caps],
                             winners=[cap.winner.index if cap.winner else None for cap in decision.caps],
                             independent_max_differences=differences,
                             independent_winners=independent_winners,
                             validation_seconds=time.perf_counter()-validation_start))
    return rows


if __name__ == '__main__':
    import json
    print(json.dumps(benchmark_synthetic(), indent=2))
