"""Synthetic-only Mehler rectangle prototype; no predictor or data access.

Reported bounds concern real-arithmetic series truncation, NOT floating point.
The oracle is an independent conditional-normal integral, never an MVN CDF.
"""
from dataclasses import dataclass
import math

import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr


MAX_ORDER = 1024
MAX_ABS_RHO = 0.95


@dataclass(frozen=True)
class Estimate:
    value: float
    series_error_bound: float
    order: int


def _validate(rho, order):
    if not np.isfinite(rho) or abs(rho) > MAX_ABS_RHO:
        raise ValueError('Synthetic domain requires abs(rho)<=0.95')
    if isinstance(order, bool) or not isinstance(order, (int, np.integer)) or not 0 <= order <= MAX_ORDER:
        raise ValueError('Order must be integer in [0,1024]')


def normal_interval(lower, upper):
    """Stable normal-CDF difference; no subtraction near positive-tail one."""
    lower, upper = np.broadcast_arrays(np.asarray(lower, float), np.asarray(upper, float))
    if np.any(np.isnan(lower) | np.isnan(upper) | (lower > upper)):
        raise ValueError('Invalid interval')
    return np.where(lower >= 0, ndtr(-lower)-ndtr(-upper), ndtr(upper)-ndtr(lower))


def interval_coefficients(lower, upper, order):
    """Return a_0..a_N for standard-normal interval indicators.

    Recur on normalized He_k(x)/sqrt(k!), with a separately tracked density
    exponent and dynamic mantissa rescaling. No raw factorial/polynomials and
    no reliance on Windows longdouble having more than 64 bits. Coefficients
    and matrix products remain ordinary float64, not certified.
    Finite standardized endpoints outside +/-100 are deliberately rejected.
    """
    _validate(0., order)
    lower, upper = np.broadcast_arrays(np.asarray(lower, float), np.asarray(upper, float))
    p = normal_interval(lower, upper)
    for endpoint in (lower, upper):
        if np.any(np.isfinite(endpoint) & (np.abs(endpoint) > 100)):
            raise ValueError('Finite standardized endpoint outside synthetic domain')
    result = np.empty((order+1,)+p.shape)
    result[0] = p
    if order == 0:
        return result
    endpoints = np.stack([lower, upper])
    finite = np.isfinite(endpoints)
    x = np.where(finite, endpoints, 0.)
    exponent = -x*x/2-.5*math.log(2*math.pi)
    previous = finite.astype(float)

    def density_weighted(mantissa):
        nonzero = mantissa != 0
        logged = np.log(np.where(nonzero, np.abs(mantissa), 1.))+exponent
        return np.where(nonzero, np.sign(mantissa)*np.exp(logged), 0.)

    weighted = density_weighted(previous)
    result[1] = weighted[0]-weighted[1]
    current = x*previous
    for n in range(2, order+1):
        weighted = density_weighted(current)
        result[n] = (weighted[0]-weighted[1])/math.sqrt(n)
        previous, current = current, (x*current/math.sqrt(n)
                                     - math.sqrt((n-1)/n)*previous)
        large = np.maximum(np.abs(previous), np.abs(current)) > 1e100
        previous = np.where(large, previous*1e-100, previous)
        current = np.where(large, current*1e-100, current)
        exponent += np.where(large, math.log(1e100), 0.)
    if not np.all(np.isfinite(result)):
        raise ArithmeticError('Nonfinite Hermite coefficients')
    return result


def truncation_bound(px, py, rho, order):
    """Cauchy/Parseval real-arithmetic absolute remainder, no FP guarantee."""
    _validate(rho, order)
    px, py = np.broadcast_arrays(np.asarray(px, float), np.asarray(py, float))
    if np.any((px < 0) | (px > 1) | (py < 0) | (py > 1)):
        raise ValueError('Probabilities outside [0,1]')
    # Factor square roots to avoid an avoidable intermediate underflow when
    # both marginal probabilities are tiny but the final bound is representable.
    return abs(rho)**(order+1)*np.sqrt(px)*np.sqrt(1-px)*np.sqrt(py)*np.sqrt(1-py)


def rectangle_series(x_interval, y_interval, rho, order=512):
    """Unconditional standardized rectangle. No clipping of numerical output."""
    _validate(rho, order)
    ax = interval_coefficients(*x_interval, order)
    ay = interval_coefficients(*y_interval, order)
    for interval, coefficients in ((x_interval, ax), (y_interval, ay)):
        if interval[0] < interval[1] and coefficients[0] == 0:
            raise ArithmeticError('Interval probability underflow; series bound unavailable')
    powers = np.power(float(rho), np.arange(order+1))
    value = float(np.dot(powers, ax*ay)) if rho else float(ax[0]*ay[0])
    return Estimate(value, float(truncation_bound(ax[0], ay[0], rho, order)), order)


def quadrant_lower_bound(rho):
    _validate(rho, 0)
    return 0.25+math.asin(rho)/(2*math.pi)


def conditional_ratio_bound(numerator_error, denominator_error, denominator_lower):
    """For 0<=N<=D, D>=m, |N-Nhat|<=eN, |D-Dhat|<=eD:

    |Nhat/Dhat-N/D| <= (eN+eD)/(m-eD), provided eD<m.
    Does not certify rounding in inputs, coefficients, sums or division.
    """
    if min(numerator_error, denominator_error) < 0 or denominator_error >= denominator_lower:
        raise ArithmeticError('Insufficient positive normalization bound')
    return (numerator_error+denominator_error)/(denominator_lower-denominator_error)


def order_for_tolerance(rho, absolute_tolerance=1e-10, state_mass=1.):
    """Analytic worst-case series degree, independent of data/outcomes.

    With t=abs(rho)**(N+1), eN,eD<=t/4 and m=quadrant lower bound,
    weighted conditional error <= state_mass*(t/2)/(m-t/4).
    Solve this inequality for t; floating-point errors remain excluded.
    """
    _validate(rho, 0)
    if not np.isfinite(absolute_tolerance) or absolute_tolerance <= 0:
        raise ValueError('Positive finite absolute tolerance required')
    if not np.isfinite(state_mass) or not 0 <= state_mass <= 1+1e-14:
        raise ValueError('State mass outside [0,1]')
    if rho == 0 or state_mass == 0:
        return 0
    target = absolute_tolerance*quadrant_lower_bound(rho)/(state_mass/2+absolute_tolerance/4)
    order = max(0, math.ceil(math.log(target)/math.log(abs(rho)))-1)
    if order > MAX_ORDER:
        raise ArithmeticError('Requested series tolerance exceeds supported degree')
    # Guard rounding of the logarithm at an integer degree transition.
    while abs(rho)**(order+1) > target:
        order += 1
    _validate(rho, order)
    return order


def conditional_rectangle(x_interval, y_interval, means, scales, rho, order=None, absolute_tolerance=1e-10):
    """Single both-positive donor; raw intervals must be inside positive quadrant."""
    order = order_for_tolerance(rho, absolute_tolerance) if order is None else order
    _validate(rho, order)
    mu = np.asarray(means, float)
    bands = np.asarray(scales, float)
    if mu.shape != (2,) or bands.shape != (2,) or np.any(~np.isfinite(mu)) or np.any(mu < 0):
        raise ValueError('Two nonnegative finite means required')
    if np.any(~np.isfinite(bands)) or np.any(bands <= 0):
        raise ValueError('Two positive finite diagonal scales required')
    for lo, hi in (x_interval, y_interval):
        if lo < 0 or np.isnan(lo) or np.isnan(hi) or hi < lo:
            raise ValueError('Rectangle must be in positive quadrant')
    xs = tuple((np.asarray(x_interval)-mu[0])/bands[0])
    ys = tuple((np.asarray(y_interval)-mu[1])/bands[1])
    if rho == 0:
        # Legacy both-positive product operations, including its tail rounding.
        # Synthetic means==0 denotes a continuous boundary limit, NOT an atom.
        mx = np.clip((ndtr(xs[1])-ndtr(xs[0]))/np.maximum(ndtr(mu[0]/bands[0]), 1e-15), 0, 1)
        my = np.clip((ndtr(ys[1])-ndtr(ys[0]))/np.maximum(ndtr(mu[1]/bands[1]), 1e-15), 0, 1)
        value = float(mx*my)
        return Estimate(value, 0., 0)
    numerator = rectangle_series(xs, ys, rho, order)
    denominator = rectangle_series((-mu[0]/bands[0], np.inf), (-mu[1]/bands[1], np.inf), rho, order)
    if denominator.value <= 0:
        raise ArithmeticError('Nonpositive approximate denominator')
    error = conditional_ratio_bound(numerator.series_error_bound, denominator.series_error_bound,
                                    quadrant_lower_bound(rho))
    return Estimate(numerator.value/denominator.value, error, order)


def rectangle_quad(x_interval, y_interval, rho, epsabs=2e-13):
    """Independent deterministic conditional integral on invented parameters.

    Returned error is QUADPACK's estimate, not a rigorous enclosure.
    """
    _validate(rho, 0)
    lo, hi = x_interval
    c, d = y_interval
    normal_interval(lo, hi)
    normal_interval(c, d)
    s = math.sqrt(1-rho*rho)

    def integrand(z):
        return math.exp(-z*z/2)/math.sqrt(2*math.pi)*float(normal_interval((c-rho*z)/s, (d-rho*z)/s))

    result = quad(integrand, lo, hi, epsabs=epsabs, epsrel=2e-12, limit=300, full_output=1)
    if len(result) != 3:
        raise ArithmeticError('Quadrature did not converge: '+str(result[3]))
    return result[0], result[1]


def weighted_positive_grid(x_starts, y_starts, span, means, scales, weights, rho, order=None, absolute_tolerance=1e-10):
    """Synthetic state-3 score grid; no forest, state selector or predictor.

    Weights may sum to less than one (retained state mass). Each donor has
    its own quadrant denominator. Error array is series-only and weighted.
    A term/donor flattened matrix factorization avoids per-cell quadrature.
    """
    _validate(rho, 0)
    means = np.asarray(means, float)
    weights = np.asarray(weights, float)
    bands = np.asarray(scales, float)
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
    _validate(rho, order)
    if not np.any(weights):
        return np.zeros((len(xs), len(ys))), np.zeros((len(xs), len(ys)))
    if rho == 0:
        ax = np.clip((ndtr((xs[:, None]+span-means[:, 0])/bands[0])-ndtr((xs[:, None]-means[:, 0])/bands[0]))/np.maximum(ndtr(means[:, 0]/bands[0]), 1e-15), 0, 1)
        ay = np.clip((ndtr((ys[:, None]+span-means[:, 1])/bands[1])-ndtr((ys[:, None]-means[:, 1])/bands[1]))/np.maximum(ndtr(means[:, 1]/bands[1]), 1e-15), 0, 1)
        return (ax*weights)@ay.T, np.zeros((len(xs), len(ys)))
    ax = interval_coefficients((xs[:, None]-means[:, 0])/bands[0], (xs[:, None]+span-means[:, 0])/bands[0], order)
    ay = interval_coefficients((ys[:, None]-means[:, 1])/bands[1], (ys[:, None]+span-means[:, 1])/bands[1], order)
    if span > 0 and (np.any(ax[0] == 0) or np.any(ay[0] == 0)):
        raise ArithmeticError('Grid interval probability underflow; series bound unavailable')
    dx = interval_coefficients(-means[:, 0]/bands[0], np.full(len(means), np.inf), order)
    dy = interval_coefficients(-means[:, 1]/bands[1], np.full(len(means), np.inf), order)
    powers = np.power(float(rho), np.arange(order+1))
    denominator = np.sum(powers[:, None]*dx*dy, axis=0)
    de = truncation_bound(dx[0], dy[0], rho, order)
    minimum = quadrant_lower_bound(rho)
    if np.any(de >= minimum) or np.any(denominator <= 0):
        raise ArithmeticError('Insufficient normalization bound')
    multiplier = powers[:, None]*(weights/denominator)[None, :]
    left = (ax*multiplier[:, None, :]).transpose(1, 0, 2).reshape(len(xs), -1)
    right = ay.transpose(1, 0, 2).reshape(len(ys), -1)
    scores = left@right.T
    # Numerator errors factor across axis probabilities; ratio denominator
    # lower bound is common, while each donor keeps its actual eD.
    qx = np.sqrt(ax[0]*(1-ax[0]))
    qy = np.sqrt(ay[0]*(1-ay[0]))
    errors = (qx*(abs(rho)**(order+1)*weights/(minimum-de)))@qy.T
    errors += np.sum(weights*de/(minimum-de))
    return scores, errors


def benchmark_synthetic(order=None, absolute_tolerance=1e-10):
    """Reproducible invented 49x49/504-donor benchmark; never source data."""
    import time
    from threadpoolctl import threadpool_limits

    rng = np.random.default_rng(551)
    means = rng.uniform(0, 3, (504, 2))
    weights = rng.uniform(.1, 1, 504)
    weights = weights/weights.sum()*.65
    starts = np.linspace(0, 3, 49)
    rows = []
    with threadpool_limits(limits=1):
        for rho in (-.95, 0., .95):
            start = time.perf_counter()
            degree = order_for_tolerance(rho, absolute_tolerance, float(weights.sum())) if order is None else order
            scores, errors = weighted_positive_grid(starts, starts, .3, means, (.4, .6), weights, rho, degree)
            rows.append(dict(rho=rho, order=degree, requested_series_tolerance=absolute_tolerance,
                             seconds=time.perf_counter()-start,
                             shape=list(scores.shape), donors=len(means),
                             max_series_error_bound=float(errors.max()),
                             score_min=float(scores.min()), score_max=float(scores.max())))
    return rows


if __name__ == '__main__':
    import json
    print(json.dumps(benchmark_synthetic(), indent=2))
