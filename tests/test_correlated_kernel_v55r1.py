"""R1 synthetic-only event proxies, normalization, and deterministic oracle."""
import math

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import ndtr

from src.numerics import correlated_kernel_v55 as v0
from src.numerics import correlated_kernel_v55r1 as r1


def independent_integral(x_interval, y_interval, rho):
    """Original event, not R1 proxy. Split at zero; truncate oracle at14sigma.

    Any omitted original-event probability is <=2*Phi(-14). QUADPACK's
    reported error remains an estimate, explicitly separate from that bound.
    Clipping the integration range avoids QUADPACK missing a peak inside a
    million-sigma interval. The oracle never invokes Hermite coefficients.
    """
    lo, hi = max(x_interval[0], -14.), min(x_interval[1], 14.)
    c, d = y_interval
    if lo >= hi:
        return 0., 2*ndtr(-14.)
    s = math.sqrt(1-rho*rho)

    def integrand(z):
        a, b = (c-rho*z)/s, (d-rho*z)/s
        probability = ndtr(-a)-ndtr(-b) if a >= 0 else ndtr(b)-ndtr(a)
        return math.exp(-z*z/2)/math.sqrt(2*math.pi)*probability

    cuts = sorted(set([lo, hi]+([0.] if lo < 0 < hi else [])))
    total, error = 0., 2*ndtr(-14.)
    for a, b in zip(cuts[:-1], cuts[1:]):
        result = quad(integrand, a, b, epsabs=2e-13, epsrel=2e-12, limit=300, full_output=1)
        assert len(result) == 3, result[3:]
        total += result[0]
        error += result[1]
    return total, error


@pytest.mark.parametrize('interval,proxy,replacements', [
    ((-1e6, 1e6), (-np.inf, np.inf), 2),
    ((1e6, 1e6+1), (np.inf, np.inf), 2),
    ((-1e6, -1e6+1), (-np.inf, -np.inf), 2),
    ((-1e6, .3), (-np.inf, .3), 1),
    ((.3, 1e6), (.3, np.inf), 1),
    ((-12., 12.), (-12., 12.), 0),
    ((12., 12.), (12., 12.), 0),
    ((1e6, 1e6), (np.inf, np.inf), 0),
    ((-np.inf, np.inf), (-np.inf, np.inf), 0),
])
def test_proxy_is_explicit_event_change(interval, proxy, replacements):
    lower, upper, tail = r1.proxy_interval(*interval)
    assert (lower, upper) == proxy
    assert tail == replacements*r1.ONE_TAIL_BOUND


@pytest.mark.parametrize('rho', [-.95, -.4, 0., .4, .95])
@pytest.mark.parametrize('intervals', [
    ((-1e6, 1e6), (-1e6, 1e6)),
    ((-1e6, .3), (-1e6, .7)),
    ((1e6, 1e6+1), (-1., 2.)),
    ((-1e6, -1e6+1), (1e6, 1e6+1)),
    ((13., 13.000001), (0., 1.)),
    ((-12., 12.), (-.2, .5)),
    ((-.000001, .000001), (.3, .300001)),
])
def test_original_event_absolute_bound_against_independent_integral(rho, intervals):
    result = r1.rectangle_series(*intervals, rho, 512)
    oracle, error = independent_integral(*intervals, rho)
    assert abs(result.value-oracle) <= result.total_analytic_error_bound+error+3e-14
    assert result.tail_error_bound <= 4*r1.ONE_TAIL_BOUND
    assert -3e-14 <= result.value <= 1+3e-14


@pytest.mark.parametrize('rho', [-.95, -.5, .5, .95])
@pytest.mark.parametrize('means,scales,intervals', [
    ((0., 0.), (1., 1.), ((1e6, 1e6+1), (0., 2.))),
    ((1e6, 1e6), (1., 1.), ((1e6-1, 1e6+1), (1e6-1, 1e6+1))),
    ((1e6, .1), (1., .01), ((0., 1e6), (0., .1))),
    ((0., 0.), (1., 1.), ((0., np.inf), (0., np.inf))),
    ((13., 0.), (1., 1.), ((0., np.inf), (0., np.inf))),
])
def test_conditional_original_numerator_and_denominator(rho, means, scales, intervals):
    result = r1.conditional_rectangle(*intervals, means, scales, rho)
    standardized = [tuple((np.asarray(interval)-mu)/band) for interval, mu, band in zip(intervals, means, scales)]
    numerator, ne = independent_integral(*standardized, rho)
    denominator, de = independent_integral((-means[0]/scales[0], np.inf), (-means[1]/scales[1], np.inf), rho)
    assert denominator+de >= v0.quadrant_lower_bound(rho)-3e-14
    assert abs(result.value-numerator/denominator) <= result.total_analytic_error_bound+(ne+de)/denominator+3e-14
    assert result.total_analytic_error_bound <= 1e-10


def test_normalizer_event_tail_is_recorded_separately():
    result = r1.conditional_rectangle((0., np.inf), (0., np.inf), (1e6, 1e6), (1., 1.), -.95)
    assert result.value == 1.
    assert result.tail_error_bound > 0
    assert result.tail_error_bound < 1e-30
    assert result.series_error_bound == 0


@pytest.mark.parametrize('rho', [-.95, .4, .95])
def test_mixed_remote_grid_matches_individual_donors_and_all_error_terms(rho):
    means = np.array([[.01, .02], [1e6, 1e6], [.1, 1e6], [13., .3]])
    weights = np.array([.1, .15, .2, .25])
    xs, ys, scales, span = np.array([0., .2, 1e6]), np.array([0., .7, 1e6]), (.4, .6), .3
    result = r1.weighted_positive_grid(xs, ys, span, means, scales, weights, rho, 512)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            donors = [r1.conditional_rectangle((x, x+span), (y, y+span), mu, scales, rho, 512) for mu in means]
            assert abs(result.values[i, j]-sum(w*d.value for w, d in zip(weights, donors))) < 3e-15
            assert result.series_error_bound[i, j] == pytest.approx(sum(w*d.series_error_bound for w, d in zip(weights, donors)), rel=2e-14, abs=1e-40)
            assert result.tail_error_bound[i, j] == pytest.approx(sum(w*d.tail_error_bound for w, d in zip(weights, donors)), rel=2e-14, abs=1e-45)


def test_zero_correlation_retains_original_operations_bitwise_including_remote_grid():
    means = np.array([[.01, .02], [1e6, 1e6], [.1, 1e6]])
    weights = np.array([.1, .2, .3])
    xs, ys = np.array([0., .3, 1e6]), np.array([0., .1, 1e6])
    original, _ = v0.weighted_positive_grid(xs, ys, .4, means, (.3, .8), weights, 0.)
    result = r1.weighted_positive_grid(xs, ys, .4, means, (.3, .8), weights, 0.)
    assert np.array_equal(original, result.values)
    assert not np.any(result.total_analytic_error_bound)
    assert result.order == 0
    for mu in means:
        old = v0.conditional_rectangle((0., 1e6), (0., 1e6), mu, (.3, .8), 0.)
        new = r1.conditional_rectangle((0., 1e6), (0., 1e6), mu, (.3, .8), 0.)
        assert new.value == old.value


@pytest.mark.parametrize('rho', [-.95, -.2, .2, .95])
@pytest.mark.parametrize('tolerance', [1e-6, 1e-10, 1e-14])
def test_adaptive_degree_covers_series_plus_conservative_tail(rho, tolerance):
    n = r1.order_for_tolerance(rho, tolerance)
    t = abs(rho)**(n+1)
    m, q = v0.quadrant_lower_bound(rho), r1.ONE_TAIL_BOUND
    worst_tail = 6*q/(m-2*q)
    worst_series = (t/2)/(m-2*q-t/4)
    assert worst_series+worst_tail <= tolerance
    actual = r1.conditional_rectangle((0., 1e6), (0., .3), (1e6, .1), (.4, .6), rho,
                                      absolute_tolerance=tolerance)
    assert actual.total_analytic_error_bound <= tolerance


def test_symmetry_additivity_full_and_empty_proxies():
    for rho in (-.95, .95):
        full = r1.rectangle_series((-1e6, 1e6), (-1e6, 1e6), rho)
        assert full.value == 1.
        assert full.tail_error_bound == 4*r1.ONE_TAIL_BOUND
        empty = r1.rectangle_series((1e6, 1e6+1), (-1., 2.), rho)
        assert empty.value == 0.
        assert empty.tail_error_bound > 0
        left = r1.rectangle_series((-1e6, 0.), (-1e6, .4), rho)
        right = r1.rectangle_series((0., 1e6), (-1e6, .4), rho)
        both = r1.rectangle_series((-1e6, 1e6), (-1e6, .4), rho)
        swapped = r1.rectangle_series((-1e6, .4), (-1e6, 1e6), rho)
        assert abs(left.value+right.value-both.value) < 3e-15
        assert abs(swapped.value-both.value) < 3e-15


def test_tail_event_bound_against_univariate_limiting_identity():
    # Independent truth is Phi(-13)-Phi(-13.000001), a tiny but nonzero event.
    exact = ndtr(-13.)-ndtr(-13.000001)
    result = r1.rectangle_series((13., 13.000001), (-np.inf, np.inf), .95)
    assert 0 < exact < 2*r1.ONE_TAIL_BOUND
    assert result.value == 0
    assert result.series_error_bound == 0
    assert abs(result.value-exact) <= result.tail_error_bound
    assert ndtr(-12.) < r1.ONE_TAIL_BOUND


def test_cutoff_crossing_narrow_event_has_absolute_not_relative_guarantee():
    for rho in (-.95, .95):
        lo, hi = 12.-1e-6, 12.+1e-6
        original = ndtr(-lo)-ndtr(-hi)
        proxy = r1.rectangle_series((lo, hi), (-np.inf, np.inf), rho)
        assert proxy.value == ndtr(-lo)
        assert proxy.tail_error_bound == r1.ONE_TAIL_BOUND
        assert 0 < original < proxy.value
        assert abs(proxy.value-original) <= proxy.tail_error_bound
        assert proxy.series_error_bound == 0


def test_complement_variance_does_not_use_rounded_one_minus_p():
    coeff, variance, tail = r1._coefficients(-12., 12., 512)
    assert coeff[0] == 1.
    assert variance > 0  # p is rounded to one; complement is still represented.
    assert tail == 0


def test_rejects_unresolved_cases_but_not_harmless_remote_events():
    with pytest.raises(ArithmeticError, match='tail-event'):
        r1.order_for_tolerance(-.95, 1e-40)
    with pytest.raises(ArithmeticError):
        r1.conditional_rectangle((0., 1.), (0., 1.), (0., 0.), (1., 1.), -.95, 0)
    with pytest.raises(ValueError):
        r1.rectangle_series((0., np.nan), (0., 1.), .5)
    with pytest.raises(ValueError):
        r1.conditional_rectangle((0., 1.), (0., 1.), (-1., 0.), (1., 1.), .5)
    with pytest.raises(ValueError):
        r1.conditional_rectangle((0., 1.), (0., 1.), (1., 0.), (0., 1.), .5)
    result = r1.weighted_positive_grid([0.], [0.], .3, np.empty((0, 2)), (1., 1.), [], -.95)
    assert result.values[0, 0] == result.total_analytic_error_bound[0, 0] == 0


def test_original_v0_source_hash_unchanged():
    import hashlib
    from pathlib import Path
    assert hashlib.sha256(Path(v0.__file__).read_bytes()).hexdigest() == '121aba0d62f5fcfd1fb9c608b1b12fd55e99bc33e92d6eb102382b847f225940'
