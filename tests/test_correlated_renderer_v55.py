"""Invented FixedSamples only; no real forest fitting, source or cache I/O."""
import copy
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from src.models.correlated_renderer_v55 import CorrelatedRendererV55, FixedSamples, legacy_spec, weighted_rho
from src.models.smooth_rectangle_v12 import SmoothRectangle, interval_mass
from src.numerics import correlated_selection_v55 as gate


def equal(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, np.ndarray):
        return np.array_equal(a, b)
    return a == b


def fixture():
    current = dict(session='2022-01-04', cutoff=pd.Timestamp('2022-01-04T05:00Z'),
                   mode='midnight', anchor=15000., atr=100., observed=(15020., 14980.),
                   features={'x': .2})
    history = [dict(session='2022-01-03', end=pd.Timestamp('2022-01-03T22:00Z'),
                    features={'x': .1}, hod=15100., lod=14900.)]
    y = np.array([[0., 0.], [.2, 0.], [0., .3], [.1, .2], [.4, .6], [.8, .5]])
    w = np.array([.1, .1, .1, .2, .2, .3])
    payload = (y, w, np.array([.1, .1, .1, .7]),
               dict(training_latest_end=history[0]['end'], model_fit_cutoff=current['cutoff'],
                    training_samples=1, calibration_samples=0, fallback=False))
    return history, current, payload


class CountingSamples(FixedSamples):
    def __init__(self, payload):
        super().__init__(payload); self.calls = 0; self.orders = []

    def samples(self, history, current):
        self.calls += 1; self.orders.append([r['session'] for r in history])
        return super().samples(history, current)


def renderer(payload, correlated=True):
    value = CorrelatedRendererV55(['x'], correlated=correlated)
    value.model = CountingSamples(payload)
    return value


def original_pair(history, current, payload):
    original = SmoothRectangle(['x'], 'scott'); original.model = FixedSamples(payload)
    return {cap: original.forecast(history, current, cap) for cap in gate.CAPS}


@pytest.mark.parametrize('order', [('W1', 'W2'), ('W2', 'W1')])
def test_full_original_control_identity_both_caps_one_source_query(order, monkeypatch):
    h, c, p = fixture(); model = renderer(p, False); expected = original_pair(h, c, p)
    def forbidden(*args, **kwargs): raise AssertionError('Control must not compute correlated gate')
    monkeypatch.setattr(gate, 'evaluate_publication', forbidden)
    for cap in order:
        assert equal(model.forecast(h, c, cap), expected[cap])
    assert model.model.calls == 1
    assert model.model.orders == [[r['session'] for r in h]]


@pytest.mark.parametrize('case', ['one', 'flat', 'uncorrelated'])
def test_exact_rho_zero_whole_output_identity(case):
    h, c, p = fixture()
    if case == 'one': y = np.array([[.2, .3]])
    elif case == 'flat': y = np.array([[.2, .1], [.2, .5]])
    else: y = np.array([[.1, .1], [.1, .3], [.3, .1], [.3, .3]])
    w = np.ones(len(y))/len(y); p = (y, w, np.array([0., 0., 0., 1.]), p[3])
    assert weighted_rho(y, w)[0] == 0
    model = renderer(p); expected = original_pair(h, c, p)
    for cap in gate.CAPS: assert equal(model.forecast(h, c, cap), expected[cap])


def test_scott_grid_other_states_and_ticks_are_exact_original_operations():
    h, c, p = fixture(); y, w = p[:2]; expected = original_pair(h, c, p)
    for cap in gate.CAPS:
        spec, h0, l1, span, cap_width, bands = legacy_spec(y, w, c, cap)
        hm = interval_mass(spec.x_starts, spec.span, y[:, 0], bands[0])
        lm = interval_mass(spec.y_starts, spec.span, y[:, 1], bands[1])
        mask = (y[:, 0] > 1e-9) & (y[:, 1] > 1e-9)
        assert np.array_equal(spec.other_state_scores, (hm[:, ~mask]*w[None, ~mask])@lm[:, ~mask].T)
        assert bands.tolist() == expected[cap]['metadata']['kernel_bandwidth_atr']
        scores = (hm*w[None, :])@lm.T
        i, j = np.unravel_index(np.argmax(scores), scores.shape)
        assert (h0[i], h0[i]+span) == expected[cap]['hod_zone']
        assert (l1[j]-span, l1[j]) == expected[cap]['lod_zone']
        assert span <= cap_width and np.all(h0*4 == np.round(h0*4))


@pytest.mark.parametrize('broken_cap', ['W1', 'W2'])
def test_one_unresolved_cap_falls_back_both_exact_and_logs(monkeypatch, broken_cap):
    h, c, p = fixture(); model = renderer(p); expected = original_pair(h, c, p)
    def tied_geometry(y, w, current, cap):
        geometry = legacy_spec(y, w, current, cap)
        if cap != broken_cap: return geometry
        spec = replace(geometry[0], x_starts=np.array([0., 0.]), y_starts=np.array([0., 0.]), other_state_scores=np.zeros((2, 2)))
        return (spec, *geometry[1:])
    monkeypatch.setattr('src.models.correlated_renderer_v55.legacy_spec', tied_geometry)
    for cap in reversed(gate.CAPS): assert equal(model.forecast(h, c, cap), expected[cap])
    assert model.audit(c['session'], c['cutoff'])['decision'].use_original022_for_both


def test_finite_numerical_failure_both_fallback_and_schema_errors_raise(monkeypatch):
    h, c, p = fixture(); expected = original_pair(h, c, p); model = renderer(p)
    def fail(*args): raise gate.RecoverableNumericalError('invented finite arithmetic')
    monkeypatch.setattr('src.models.correlated_renderer_v55.weighted_rho', fail)
    for cap in gate.CAPS: assert equal(model.forecast(h, c, cap), expected[cap])
    bad = list(p); bad[1] = np.array([np.nan]*len(p[1]))
    with pytest.raises(gate.SchemaError): renderer(tuple(bad)).forecast(h, c, 'W1')


def test_cache_defensive_copies_cap_order_and_current_target_poison():
    h, c, p = fixture(); a, b = renderer(p), renderer(p)
    class Poison:
        def __float__(self): raise AssertionError('Current outcome read')
        def __reduce__(self): raise AssertionError('Current outcome serialized')
    c.update(hod=Poison(), lod=Poison(), realized_state=Poison())
    first = {cap: a.forecast(h, c, cap) for cap in gate.CAPS}
    second = {cap: b.forecast(h, c, cap) for cap in reversed(gate.CAPS)}
    assert equal(first, second)
    original = copy.deepcopy(first['W1']); first['W1']['metadata'].clear()
    assert equal(a.forecast(h, c, 'W1'), original)
    audit = a.audit(c['session'], c['cutoff']); audit.clear()
    assert a.audit(c['session'], c['cutoff'])
    assert a.model.calls == b.model.calls == 1


def test_correlated_resolved_pair_matches_gate_and_has_full_grid_bindings():
    h, c, p = fixture(); model = renderer(p)
    forecasts = {cap: model.forecast(h, c, cap) for cap in gate.CAPS}
    audit = model.audit(c['session'], c['cutoff'])
    assert audit['decision'].correlated_publication_requested
    for cap, detail in zip(gate.CAPS, audit['decision'].caps):
        spec, h0, l1, span, _, _ = legacy_spec(p[0], p[1], c, cap)
        scores, estimate = gate.evaluate_cap(spec, audit['rho'])
        independent = gate.independent_full_grid(spec, audit['rho'], estimate.order)
        assert np.all(np.abs(scores-independent) <= estimate.total_analytic_error_bound+gate.FP_ALLOWANCE)
        assert gate.all_contender_winner(independent, estimate.total_analytic_error_bound).index == detail.winner.index
        i, j = detail.winner.index
        assert forecasts[cap]['hod_zone'] == (h0[i], h0[i]+span)
        assert forecasts[cap]['lod_zone'] == (l1[j]-span, l1[j])
        assert forecasts[cap]['predictive_rectangle_mass'] == scores[i, j]
        assert audit['caps'][cap]['score_sha256'] and audit['caps'][cap]['analytic_error_sha256']


def test_future_and_changed_identity_rejected_before_cached_return():
    h, c, p = fixture(); model = renderer(p); model.forecast(h, c, 'W1')
    future = [dict(h[0], end=c['cutoff']+pd.Timedelta('1ns'))]
    with pytest.raises(gate.SchemaError, match='Future'): model.forecast(future, c, 'W2')
    with pytest.raises(gate.SchemaError, match='identity'): model.forecast(h, dict(c, atr=101.), 'W2')
    with pytest.raises(gate.SchemaError, match='identity'): model.forecast(h, dict(c, features={'x': 2.}), 'W2')
    with pytest.raises(gate.SchemaError): model.forecast(h, dict(c, cutoff=c['cutoff']-pd.Timedelta('1ns')), 'W2')
    with pytest.raises(gate.SchemaError): renderer(p).forecast(h*505, c, 'W1')
    assert model.model.calls == 1


def test_new_query_one_sample_call_and_closed_fit_lineage():
    h, c, p = fixture(); model = renderer(p);model.forecast(h, c, 'W1')
    later = dict(c, session='2022-02-01', cutoff=pd.Timestamp('2022-02-01T05:00Z'))
    model.forecast(h, later, 'W2'); model.forecast(h, later, 'W1')
    assert model.model.calls == 2
    bad = list(p); bad[3] = dict(p[3], training_latest_end=c['cutoff']+pd.Timedelta('1ns'))
    with pytest.raises(gate.SchemaError, match='lineage'): renderer(tuple(bad)).forecast(h, c, 'W1')


def test_pearson_fixed_positive_weight_mask_sign_and_clipping():
    y = np.array([[.1, .1], [.2, .2], [100., 0.], [1e6, .01]])
    w = np.array([.4, .4, .2, 0.])
    assert weighted_rho(y, w)[0] == .95
    y[:2, 1] = [.2, .1]
    assert weighted_rho(y, w)[0] == -.95


@pytest.mark.parametrize('case', ['naive', 'not_midnight', 'nanosecond', 'future_features', 'naive_features'])
def test_current_clock_and_feature_lineage_guard_before_source_or_cache(case):
    h, c, p = fixture(); model = renderer(p); model.forecast(h, c, 'W1')
    if case == 'naive': c['cutoff'] = c['cutoff'].tz_localize(None)
    elif case == 'not_midnight': c['cutoff'] += pd.Timedelta('1min')
    elif case == 'nanosecond': c['cutoff'] += pd.Timedelta('1ns')
    elif case == 'future_features': c['feature_source_latest'] = c['cutoff']+pd.Timedelta('1ns')
    else: c['feature_source_latest'] = c['cutoff'].tz_localize(None)
    with pytest.raises(gate.SchemaError): model.forecast(h, c, 'W2')
    assert model.model.calls == 1


def test_invalid_original_state_probabilities_raise_before_publication():
    h, c, p = fixture(); p = (p[0], p[1], np.ones(4)/4, p[3])
    with pytest.raises(gate.SchemaError, match='probability'): renderer(p).forecast(h, c, 'W1')


@pytest.mark.parametrize('stamp', [pd.NaT, pd.Timestamp('2022-01-03')])
def test_invalid_history_end_rejected_before_source_and_cached_return(stamp):
    h, c, p = fixture(); model = renderer(p)
    with pytest.raises(gate.SchemaError): model.forecast([dict(h[0], end=stamp)], c, 'W1')
    assert model.model.calls == 0
    model.forecast(h, c, 'W1')
    with pytest.raises(gate.SchemaError): model.forecast([dict(h[0], end=stamp)], c, 'W2')
    assert model.model.calls == 1


@pytest.mark.parametrize('field', ['training_latest_end', 'model_fit_cutoff'])
@pytest.mark.parametrize('stamp', [pd.NaT, pd.Timestamp('2022-01-03')])
def test_invalid_closed_fit_metadata_never_creates_pair(field, stamp):
    h, c, p = fixture(); meta = dict(p[3], **{field: stamp})
    model = renderer((p[0], p[1], p[2], meta))
    with pytest.raises(gate.SchemaError): model.forecast(h, c, 'W1')
    assert not model.cache


@pytest.mark.parametrize('correlated', [False, True])
def test_tiny_negative_original_atom_preserved_without_clipping(correlated):
    h, c, p = fixture(); y = p[0].copy(); y[0] = [-1e-12, -1e-12]
    payload = (y, *p[1:]); model = renderer(payload, correlated)
    for cap in gate.CAPS:
        actual = model.forecast(h, c, cap)
        if not correlated: assert equal(actual, original_pair(h, c, payload)[cap])
    audit = model.audit(c['session'], c['cutoff'])
    assert np.array_equal(audit['ordered_donors'], y)
    assert np.array_equal(audit['state_probabilities'], p[2])
    spec = legacy_spec(y, p[1], c, 'W1')[0]
    assert np.all(spec.means > 1e-9)


@pytest.mark.parametrize('axis',['x','y','both'])
@pytest.mark.parametrize('stream',['original_uniform','additional_random'])
def test_exact_constant_axis_nonuniform_seed552_never_spurious_correlation(axis,stream):
    rng=np.random.default_rng(552)
    for n in range(2,21):
        weights=rng.uniform(.1,1,n) if stream=='original_uniform' else rng.random(n)
        weights/=weights.sum()
        values=np.tile([.1,.2],(n,1))
        if axis=='x':values[:,1]=np.linspace(.1,.9,n)
        elif axis=='y':values[:,0]=np.linspace(.1,.9,n)
        assert weighted_rho(values,weights)[0]==0.


def test_nonconstant_pearson_operations_unchanged_by_exact_axis_guard():
    rng=np.random.default_rng(552)
    for n in range(2,21):
        values=rng.uniform(.1,2.,(n,2));weights=rng.random(n);weights/=weights.sum()
        q=weights/weights.sum();center=np.sum(values*q[:,None],axis=0)
        delta=values-center;variance=np.sum(q[:,None]*delta**2,axis=0)
        covariance=np.sum(q*delta[:,0]*delta[:,1])
        original=float(np.clip(covariance/np.sqrt(variance[0])/np.sqrt(variance[1]),-.95,.95))
        assert weighted_rho(values,weights)[0]==original
