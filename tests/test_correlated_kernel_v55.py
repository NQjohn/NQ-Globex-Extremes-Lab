"""Invented numerical fixtures only. No market/source cache imports or reads."""
import math

import numpy as np
import pytest
from scipy.special import eval_hermitenorm, ndtr

from src.numerics.correlated_kernel_v55 import (
    conditional_rectangle, conditional_ratio_bound, interval_coefficients,
    normal_interval, quadrant_lower_bound, rectangle_quad, rectangle_series,
    truncation_bound, weighted_positive_grid, order_for_tolerance,
)


@pytest.mark.parametrize('rho', [-.95, -.7, -.1, 0., .1, .7, .95])
@pytest.mark.parametrize('intervals', [((-np.inf, np.inf), (-np.inf, np.inf)),
    ((0., np.inf), (0., np.inf)), ((-.001, .001), (1., 1.0001)),
    ((-2., .3), (-.1, 3.)), ((7., 8.), (6., 9.)),
    ((0., 0.), (-np.inf, 0.))])
def test_series_vs_independent_quadrature(rho, intervals):
    result = rectangle_series(*intervals, rho, 512)
    oracle, error = rectangle_quad(*intervals, rho)
    # Engineering floating-point allowance separate from analytic remainder.
    assert abs(result.value-oracle) <= result.series_error_bound+error+3e-14
    assert -3e-14 <= result.value <= 1+3e-14


@pytest.mark.parametrize('rho', [-.95, -.4, .4, .95])
def test_quadrant_analytic_normalization(rho):
    result = rectangle_series((0., np.inf), (0., np.inf), rho)
    truth = .25+math.asin(rho)/(2*math.pi)
    assert abs(result.value-truth) <= result.series_error_bound+2e-14
    assert quadrant_lower_bound(rho) == truth


@pytest.mark.parametrize('rho', [-.95, -.2, 0., .3, .95])
@pytest.mark.parametrize('means', [(0., 0.), (1e-9, .1), (.7, 2.)])
def test_conditional_ratio_and_normalization(rho, means):
    scales = (.4, .8)
    result = conditional_rectangle((0., .5), (.2, 1.5), means, scales, rho)
    numerator, ne = rectangle_quad(((0-means[0])/.4, (.5-means[0])/.4),
                                    ((.2-means[1])/.8, (1.5-means[1])/.8), rho)
    denominator, de = rectangle_quad((-means[0]/.4, np.inf), (-means[1]/.8, np.inf), rho)
    assert denominator+de >= quadrant_lower_bound(rho)-1e-14
    assert abs(result.value-numerator/denominator) <= result.series_error_bound+(ne+de)/denominator+3e-14
    full = conditional_rectangle((0., np.inf), (0., np.inf), means, scales, rho)
    assert full.value == pytest.approx(1., abs=3e-15)


@pytest.mark.parametrize('rho', [-.95, -.5, .5, .95])
def test_symmetry_additivity_monotonicity(rho):
    full = rectangle_series((-.5, 2.), (.1, 1.), rho)
    left = rectangle_series((-.5, .3), (.1, 1.), rho)
    right = rectangle_series((.3, 2.), (.1, 1.), rho)
    swapped = rectangle_series((.1, 1.), (-.5, 2.), rho)
    assert abs(full.value-left.value-right.value) < 2e-14
    assert abs(full.value-swapped.value) < 2e-14
    assert full.value >= left.value-2e-14


def test_normalized_recurrence_against_polynomial_definition():
    lo, hi = -.7, 1.2
    coeff = interval_coefficients(lo, hi, 30)
    for n in range(1, 31):
        expected = (math.exp(-lo*lo/2)*eval_hermitenorm(n-1, lo)
                    -math.exp(-hi*hi/2)*eval_hermitenorm(n-1, hi))/math.sqrt(2*math.pi*math.factorial(n))
        assert coeff[n] == pytest.approx(expected, abs=2e-16)


def test_infinite_endpoints_and_remote_endpoints_remain_finite():
    coefficients = interval_coefficients(np.array([-np.inf, 40., -100.]),
                                         np.array([np.inf, 41., -99.]), 1024)
    assert np.isfinite(coefficients).all()
    assert np.array_equal(coefficients[1:, 0], np.zeros(1024))
    assert coefficients[0, 0] == 1


def test_rescaled_remote_coefficient_against_decimal_integer_polynomial():
    from decimal import Decimal, localcontext

    def exact_integer_he(n, x):
        previous, current = 1, x
        if n == 0:
            return previous
        for k in range(1, n):
            previous, current = current, x*current-k*previous
        return current

    # phi(40) underflows in float64, but the degree-511 weighted Hermite
    # coefficient does not. Exact integer polynomials provide another route.
    with localcontext() as context:
        context.prec = 100
        n = 512
        terms = [Decimal(exact_integer_he(n-1, x))*(-Decimal(x*x)/2).exp() for x in (40, 41)]
        expected = float((terms[0]-terms[1])/(Decimal(str(2*math.pi))*Decimal(math.factorial(n))).sqrt())
    actual = interval_coefficients(40., 41., 512)[512]
    assert expected != 0
    assert actual == pytest.approx(expected, rel=2e-12, abs=0.)
    with pytest.raises(ArithmeticError, match='underflow'):
        rectangle_series((40., 41.), (0., 1.), .95)


def test_positive_tail_difference_not_zero_and_narrow_empty():
    assert normal_interval(9., 10.) > 0
    assert ndtr(10.)-ndtr(9.) == 0
    assert rectangle_series((1., 1.), (0., 1.), .8).value == 0
    assert conditional_rectangle((0., 0.), (0., 2.), (0., 0.), (1., 1.), -.8).value == 0
    assert truncation_bound(1e-200, 1e-200, .9, 2) > 0


def test_zero_correlation_exact_product_operations():
    x, y = (.1, .8), (.2, 1.3)
    mu, bands = (.4, .7), (.3, .9)
    expected = float(((ndtr((x[1]-mu[0])/bands[0])-ndtr((x[0]-mu[0])/bands[0]))/ndtr(mu[0]/bands[0]))
                     *((ndtr((y[1]-mu[1])/bands[1])-ndtr((y[0]-mu[1])/bands[1]))/ndtr(mu[1]/bands[1])))
    assert conditional_rectangle(x, y, mu, bands, 0).value == expected
    assert conditional_rectangle(x, y, mu, bands, 0).series_error_bound == 0


def test_joint_truncation_changes_marginal_law_with_same_diagonal_scales():
    independent = conditional_rectangle((0., .5), (0., np.inf), (0., 0.), (1., 1.), 0)
    correlated = conditional_rectangle((0., .5), (0., np.inf), (0., 0.), (1., 1.), .7)
    assert abs(independent.value-correlated.value) > .02


@pytest.mark.parametrize('rho', [-.95, 0., .7, .95])
def test_factored_grid_matches_separate_donors(rho):
    means = np.array([[0., 0.], [.4, 1.], [1.8, .3]])
    weights = np.array([.15, .2, .35])  # State mass .7, not renormalized to one.
    xs, ys, bands = [0., .2, 1.5], [0., .6], (.5, .8)
    values, errors = weighted_positive_grid(xs, ys, .4, means, bands, weights, rho, 512)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            separate = [conditional_rectangle((x, x+.4), (y, y+.4), mean, bands, rho, 512) for mean in means]
            expected = sum(w*item.value for w, item in zip(weights, separate))
            assert abs(values[i, j]-expected) < 3e-15
            assert errors[i, j] >= sum(w*item.series_error_bound for w, item in zip(weights, separate))-1e-25
    assert np.max(values) <= weights.sum()+1e-14


def test_low_order_analytic_bound_is_nonvacuous_and_contains_actual_error():
    for rho in (-.9, .9):
        for order in (4, 12, 32):
            result = rectangle_series((-.2, .7), (.1, 1.2), rho, order)
            oracle, error = rectangle_quad((-.2, .7), (.1, 1.2), rho)
            assert abs(result.value-oracle) <= result.series_error_bound+error+1e-15
            assert result.series_error_bound <= abs(rho)**(order+1)/4


def test_zero_grid_bitwise_legacy_both_positive_only():
    from src.models.smooth_rectangle_v12 import interval_mass
    means = np.array([[.01, .02], [.4, .7], [1., 2.]])
    weights = np.array([.1, .2, .3])
    xs, ys, bands = np.array([0., .3, 20.]), np.array([0., 1., 10.]), (.3, .8)
    hm = interval_mass(xs, .4, means[:, 0], bands[0])
    lm = interval_mass(ys, .4, means[:, 1], bands[1])
    expected = (hm*weights[None, :])@lm.T
    actual, errors = weighted_positive_grid(xs, ys, .4, means, bands, weights, 0.)
    assert np.array_equal(actual, expected)
    assert not np.any(errors)


def test_ratio_bound_derivation_on_invented_adversarial_perturbations():
    true_n, true_d, en, ed = .12, .2, .001, .002
    bound = conditional_ratio_bound(en, ed, .15)
    for dn in (-en, en):
        for dd in (-ed, ed):
            assert abs((true_n+dn)/(true_d+dd)-true_n/true_d) <= bound
    with pytest.raises(ArithmeticError):
        conditional_ratio_bound(.1, .2, .1)


@pytest.mark.parametrize('rho', [-.95, -.5, -.01, .01, .5, .95])
@pytest.mark.parametrize('tolerance', [1e-6, 1e-10, 1e-14])
def test_adaptive_degree_meets_analytic_worst_case(rho, tolerance):
    n = order_for_tolerance(rho, tolerance)
    t = abs(rho)**(n+1)
    bound = (t/2)/(quadrant_lower_bound(rho)-t/4)
    assert bound <= tolerance
    assert order_for_tolerance(rho, tolerance, .3) <= n
    actual = conditional_rectangle((0., .4), (.1, 1.), (.01, .02), (.3, .8), rho,
                                   absolute_tolerance=tolerance)
    assert actual.order == n
    assert actual.series_error_bound <= tolerance


def test_adaptive_degree_limits_and_empty_state():
    assert order_for_tolerance(0., 1e-12) == 0
    assert order_for_tolerance(-.95, 1e-12, 0.) == 0
    with pytest.raises(ArithmeticError):
        order_for_tolerance(.95, 1e-100)
    for tolerance in (0, -1, np.nan):
        with pytest.raises(ValueError):
            order_for_tolerance(.5, tolerance)
    scores, errors = weighted_positive_grid([0.], [0.], .4, np.empty((0, 2)), (1., 1.), [], -.95)
    assert scores[0, 0] == errors[0, 0] == 0


@pytest.mark.parametrize('rho', [-1., .9500001, np.nan, np.inf])
def test_rejects_outside_frozen_numerical_domain(rho):
    with pytest.raises(ValueError):
        rectangle_series((0., 1.), (0., 1.), rho)


def test_rejects_invalid_intervals_orders_and_positive_state_inputs():
    for args in [(2., 1., 3), (np.nan, 1., 3), (-101., 0., 3), (0., 1., 1025), (0., 1., True)]:
        with pytest.raises(ValueError):
            interval_coefficients(*args)
    with pytest.raises(ValueError):
        conditional_rectangle((0., 1.), (0., 1.), (-.1, 0.), (1., 1.), .5)
    with pytest.raises(ValueError):
        conditional_rectangle((-.1, 1.), (0., 1.), (0., 0.), (1., 1.), .5)
    with pytest.raises(ValueError):
        conditional_rectangle((0., 1.), (0., 1.), (0., 0.), (0., 1.), .5)
    with pytest.raises(ArithmeticError):
        conditional_rectangle((0., 1.), (0., 1.), (0., 0.), (1., 1.), -.95, 0)


def test_no_io_or_predictor_dependencies():
    import inspect
    import src.numerics.correlated_kernel_v55 as module
    source = inspect.getsource(module)
    for forbidden in ('read_parquet', 'read_csv', 'read_json', 'MonthlyDistribution', 'forecast(', 'open('):
        assert forbidden not in source
