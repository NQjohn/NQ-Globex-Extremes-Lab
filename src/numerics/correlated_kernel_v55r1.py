"""Synthetic-only Mehler prototype R1: explicit Gaussian tail-event proxies.

Analytic bounds exclude floating-point errors. No predictor, rho estimator,
market data access, fit, zone selector, or change to V0 lives in this module.
"""
from dataclasses import dataclass
import math

import numpy as np
from scipy.special import ndtr

from src.numerics import correlated_kernel_v55 as v0


TAIL_CUTOFF = 12.
# Mills' inequality: P(Z>T) < phi(T)/T, a real-arithmetic bound.
ONE_TAIL_BOUND = math.exp(-TAIL_CUTOFF**2/2)/(TAIL_CUTOFF*math.sqrt(2*math.pi))


@dataclass(frozen=True)
class Estimate:
    value: float
    series_error_bound: float
    tail_error_bound: float
    order: int

    @property
    def total_analytic_error_bound(self):
        return self.series_error_bound+self.tail_error_bound


@dataclass(frozen=True)
class GridEstimate:
    values: np.ndarray
    series_error_bound: np.ndarray
    tail_error_bound: np.ndarray
    order: int

    @property
    def total_analytic_error_bound(self):
        return self.series_error_bound+self.tail_error_bound


def proxy_interval(lower, upper):
    """Map remote endpoints to signed infinities and bound event difference.

    This changes an EVENT, not merely polynomial coefficients. Each replaced
    finite endpoint contributes at most ONE_TAIL_BOUND to symmetric difference.
    Two endpoints on the same remote side become an explicitly empty proxy.
    """
    lower, upper = np.broadcast_arrays(np.asarray(lower, float), np.asarray(upper, float))
    if np.any(np.isnan(lower) | np.isnan(upper) | (lower > upper)):
        raise ValueError('Invalid interval')
    changed_lower = np.isfinite(lower) & (np.abs(lower) > TAIL_CUTOFF)
    changed_upper = np.isfinite(upper) & (np.abs(upper) > TAIL_CUTOFF)
    pl = np.where(lower < -TAIL_CUTOFF, -np.inf, np.where(lower > TAIL_CUTOFF, np.inf, lower))
    pu = np.where(upper < -TAIL_CUTOFF, -np.inf, np.where(upper > TAIL_CUTOFF, np.inf, upper))
    error = (changed_lower.astype(int)+changed_upper.astype(int))*ONE_TAIL_BOUND
    # Identical endpoints define an exactly empty event, including infinities.
    error = np.where(lower == upper, 0., error)
    return pl, pu, error


def _coefficients(lower, upper, order):
    lo, hi, event_error = proxy_interval(lower, upper)
    coeff = v0.interval_coefficients(lo, hi, order)
    # Compute complement directly, not 1-p: broad finite intervals can have
    # p rounded to 1 while their complement remains representable.
    complement = ndtr(lo)+ndtr(-hi)
    variance_root = np.sqrt(coeff[0])*np.sqrt(complement)
    return coeff, variance_root, event_error


def rectangle_series(x_interval, y_interval, rho, order=512):
    """Unconditional original-event mass via its explicit tail proxy."""
    v0._validate(rho, order)
    if rho == 0:
        # No endpoint replacement on exact-zero route.
        value = float(v0.normal_interval(*x_interval)*v0.normal_interval(*y_interval))
        return Estimate(value, 0., 0., 0)
    ax, vx, tx = _coefficients(*x_interval, order)
    ay, vy, ty = _coefficients(*y_interval, order)
    powers = np.power(float(rho), np.arange(order+1))
    value = float(np.dot(powers, ax*ay))
    return Estimate(value, float(abs(rho)**(order+1)*vx*vy), float(tx+ty), order)


def order_for_tolerance(rho, absolute_tolerance=1e-10, state_mass=1.):
    """Allocate worst-case tail error first, then solve series degree exactly.

    For each original numerator at most four endpoints change; a quadrant
    denominator changes at most two. These are engineering bounds, not a
    statistical choice of rho. Rho zero uses the preserved original route.
    """
    v0._validate(rho, 0)
    if not np.isfinite(absolute_tolerance) or absolute_tolerance <= 0:
        raise ValueError('Positive finite absolute tolerance required')
    if not np.isfinite(state_mass) or not 0 <= state_mass <= 1+1e-14:
        raise ValueError('State mass outside [0,1]')
    if rho == 0 or state_mass == 0:
        return 0
    m = v0.quadrant_lower_bound(rho)
    denominator_tail = 2*ONE_TAIL_BOUND
    tail_budget = state_mass*6*ONE_TAIL_BOUND/(m-denominator_tail)
    remaining = absolute_tolerance-tail_budget
    if remaining <= 0:
        raise ArithmeticError('Requested tolerance is below conservative tail-event budget')
    target = remaining*(m-denominator_tail)/(state_mass/2+remaining/4)
    if target <= 0:
        raise ArithmeticError('Requested tolerance is not representable')
    order = max(0, math.ceil(math.log(target)/math.log(abs(rho)))-1)
    if order > v0.MAX_ORDER:
        raise ArithmeticError('Requested series tolerance exceeds supported degree')
    while abs(rho)**(order+1) > target:
        order += 1
    v0._validate(rho, order)
    return order


def _conditional_errors(ne, de, nt, dt, minimum):
    """Separate original-to-proxy event error and proxy-to-series error."""
    if np.any(np.asarray(dt)+np.asarray(de) >= minimum):
        raise ArithmeticError('Insufficient positive normalization bound')
    tail = (np.asarray(nt)+np.asarray(dt))/(minimum-np.asarray(dt))
    series = (np.asarray(ne)+np.asarray(de))/(minimum-np.asarray(dt)-np.asarray(de))
    return series, tail


def conditional_rectangle(x_interval, y_interval, means, scales, rho, order=None, absolute_tolerance=1e-10):
    """Both-positive continuous donor, with per-center normalization."""
    order = order_for_tolerance(rho, absolute_tolerance) if order is None else order
    v0._validate(rho, order)
    mu, bands = np.asarray(means, float), np.asarray(scales, float)
    if mu.shape != (2,) or bands.shape != (2,) or np.any(~np.isfinite(mu)) or np.any(mu < 0):
        raise ValueError('Two nonnegative finite means required')
    if np.any(~np.isfinite(bands)) or np.any(bands <= 0):
        raise ValueError('Two positive finite diagonal scales required')
    for lo, hi in (x_interval, y_interval):
        if lo < 0 or np.isnan(lo) or np.isnan(hi) or hi < lo:
            raise ValueError('Rectangle must be in positive quadrant')
    if rho == 0:
        original = v0.conditional_rectangle(x_interval, y_interval, mu, bands, 0., 0)
        return Estimate(original.value, 0., 0., 0)
    xs = tuple((np.asarray(x_interval)-mu[0])/bands[0])
    ys = tuple((np.asarray(y_interval)-mu[1])/bands[1])
    numerator = rectangle_series(xs, ys, rho, order)
    denominator = rectangle_series((-mu[0]/bands[0], np.inf), (-mu[1]/bands[1], np.inf), rho, order)
    if denominator.value <= 0:
        raise ArithmeticError('Nonpositive approximate denominator')
    se, te = _conditional_errors(numerator.series_error_bound, denominator.series_error_bound,
                                 numerator.tail_error_bound, denominator.tail_error_bound,
                                 v0.quadrant_lower_bound(rho))
    return Estimate(numerator.value/denominator.value, float(se), float(te), order)


def weighted_positive_grid(x_starts, y_starts, span, means, scales, weights, rho, order=None, absolute_tolerance=1e-10):
    """Invented state-3 score grid; no selection or source/forest integration."""
    v0._validate(rho, 0)
    means, weights, bands = np.asarray(means, float), np.asarray(weights, float), np.asarray(scales, float)
    xs, ys = np.asarray(x_starts, float), np.asarray(y_starts, float)
    if means.ndim != 2 or means.shape[1] != 2 or weights.shape != (len(means),):
        raise ValueError('Invalid donor shapes')
    if np.any(~np.isfinite(means)) or np.any(means < 0) or np.any(~np.isfinite(weights)) or np.any(weights < 0) or weights.sum() > 1+1e-14:
        raise ValueError('Invalid means/weights')
    if bands.shape != (2,) or np.any(~np.isfinite(bands)) or np.any(bands <= 0):
        raise ValueError('Invalid scales')
    if xs.ndim != 1 or ys.ndim != 1 or np.any(~np.isfinite(xs)) or np.any(~np.isfinite(ys)) or np.any(xs < 0) or np.any(ys < 0) or not np.isfinite(span) or span < 0:
        raise ValueError('Invalid grid')
    order = order_for_tolerance(rho, absolute_tolerance, float(weights.sum())) if order is None else order
    v0._validate(rho, order)
    shape = (len(xs), len(ys))
    if not np.any(weights):
        return GridEstimate(np.zeros(shape), np.zeros(shape), np.zeros(shape), order)
    if rho == 0:
        original, _ = v0.weighted_positive_grid(xs, ys, span, means, bands, weights, 0., 0)
        return GridEstimate(original, np.zeros(shape), np.zeros(shape), 0)
    ax, vx, tx = _coefficients((xs[:, None]-means[:, 0])/bands[0], (xs[:, None]+span-means[:, 0])/bands[0], order)
    ay, vy, ty = _coefficients((ys[:, None]-means[:, 1])/bands[1], (ys[:, None]+span-means[:, 1])/bands[1], order)
    dx, vdx, tdx = _coefficients(-means[:, 0]/bands[0], np.full(len(means), np.inf), order)
    dy, vdy, tdy = _coefficients(-means[:, 1]/bands[1], np.full(len(means), np.inf), order)
    powers = np.power(float(rho), np.arange(order+1))
    denominator = np.sum(powers[:, None]*dx*dy, axis=0)
    de = abs(rho)**(order+1)*vdx*vdy
    dt = tdx+tdy
    minimum = v0.quadrant_lower_bound(rho)
    if np.any(dt+de >= minimum) or np.any(denominator <= 0):
        raise ArithmeticError('Insufficient normalization bound')
    multiplier = powers[:, None]*(weights/denominator)[None, :]
    left = (ax*multiplier[:, None, :]).transpose(1, 0, 2).reshape(len(xs), -1)
    right = ay.transpose(1, 0, 2).reshape(len(ys), -1)
    values = left@right.T
    series = (vx*(abs(rho)**(order+1)*weights/(minimum-dt-de)))@vy.T
    series += np.sum(weights*de/(minimum-dt-de))
    # The numerator event change is tx[i,d]+ty[j,d]; sum separably.
    tail = np.sum(tx*(weights/(minimum-dt)), axis=1)[:, None]+np.sum(ty*(weights/(minimum-dt)), axis=1)[None, :]
    tail += np.sum(weights*dt/(minimum-dt))
    return GridEstimate(values, series, tail, order)


def benchmark_synthetic():
    """Invented ordinary and mixed-remote 49x49/504-donor workloads."""
    import time
    from threadpoolctl import threadpool_limits

    rng = np.random.default_rng(551)
    ordinary = rng.uniform(0, 3, (504, 2))
    remote = ordinary.copy()
    remote[:168] = 1e6
    weights = rng.uniform(.1, 1, 504)
    weights = weights/weights.sum()*.65
    starts = np.linspace(0, 3, 49)
    rows = []
    with threadpool_limits(limits=1):
        for name, means in (('ordinary', ordinary), ('mixed_remote', remote)):
            for rho in (-.95, 0., .95):
                start = time.perf_counter()
                estimate = weighted_positive_grid(starts, starts, .3, means, (.4, .6), weights, rho)
                rows.append(dict(case=name, rho=rho, order=estimate.order, seconds=time.perf_counter()-start,
                                 shape=list(estimate.values.shape), donors=len(means),
                                 max_series_bound=float(estimate.series_error_bound.max()),
                                 max_tail_bound=float(estimate.tail_error_bound.max()),
                                 max_total_analytic_bound=float(estimate.total_analytic_error_bound.max())))
    return rows


if __name__ == '__main__':
    import json
    print(json.dumps(benchmark_synthetic(), indent=2))
