"""Synthetic integration only; original022 samples and atomic two-cap gate."""
import copy
import hashlib
import pickle

import numpy as np
import pandas as pd

from src.models.smooth_rectangle_v12 import SmoothRectangle, interval_mass
from src.numerics import correlated_selection_v55 as gate
from src.prediction.zones import width


def aware_stamp(value, name):
    try:
        result = pd.Timestamp(value)
    except (TypeError, ValueError) as exc:
        raise gate.SchemaError('Invalid '+name) from exc
    if pd.isna(result) or result.tzinfo is None:
        raise gate.SchemaError('Aware nonmissing '+name+' required')
    return result


class FixedSamples:
    """Snapshot payload for the intact renderer, never a second fit/query."""
    def __init__(self, payload):
        self.payload = copy.deepcopy(payload)

    def samples(self, history, current):
        return copy.deepcopy(self.payload)


def weighted_rho(y, w):
    """Frozen weighted Pearson of positive-weight state3 donor centers."""
    mask = (y[:, 0] > 1e-9) & (y[:, 1] > 1e-9) & (w > 0)
    if np.count_nonzero(mask) < 2:
        return 0., mask
    try:
        with np.errstate(over='raise', divide='raise', invalid='raise'):
            values, weights = y[mask], w[mask]
            # Exact constant centers have mathematical variance zero even if
            # summation roundoff shifts their weighted mean by one ULP.
            if np.all(values[:, 0] == values[0, 0]) or np.all(values[:, 1] == values[0, 1]):
                return 0., mask
            q = weights / weights.sum()
            center = np.sum(values*q[:, None], axis=0)
            centered = values-center
            variance = np.sum(q[:, None]*centered**2, axis=0)
            if np.any(variance == 0):
                return 0., mask
            covariance = np.sum(q*centered[:, 0]*centered[:, 1])
            rho = covariance/np.sqrt(variance[0])/np.sqrt(variance[1])
            if not np.isfinite(rho):
                raise FloatingPointError('Nonfinite weighted Pearson')
    except FloatingPointError as exc:
        raise gate.RecoverableNumericalError('Weighted Pearson finite arithmetic failure') from exc
    return float(np.clip(rho, -.95, .95)), mask


def legacy_spec(y, w, current, cap):
    """Exact original022 Scott/grid/projection operations; no new candidates."""
    try:
        with np.errstate(over='raise', divide='raise', invalid='raise'):
            cap_width = width(cap, current['anchor'])
            span = np.floor(cap_width*4)/4
            delta = span/current['atr']
            neff = 1/np.sum(w*w)
            center = np.sum(y*w[:, None], axis=0)
            std = np.sqrt(np.sum(w[:, None]*(y-center)**2, axis=0))
            bandwidth = np.maximum(std*neff**(-1/6), .25/current['atr'])
            starts = []
            for axis in range(2):
                order = np.argsort(y[:, axis], kind='stable')
                values = y[order, axis]
                cdf = np.cumsum(w[order]); cdf[-1] = 1
                qs = np.interp(np.linspace(0, .95, 24), cdf, values)
                starts.append(np.unique(np.r_[0, np.maximum(qs-delta*.5, 0), np.maximum(qs-delta, 0)]))
            h, l = current['observed']; atr = current['atr']
            h0 = np.unique(np.maximum(np.round((h+starts[0]*atr)*4)/4, h))
            l1 = np.unique(np.minimum(np.round((l-starts[1]*atr)*4)/4, l))
            xs, ys = (h0-h)/atr, (l-l1)/atr
            hm = interval_mass(xs, delta, y[:, 0], bandwidth[0])
            lm = interval_mass(ys, delta, y[:, 1], bandwidth[1])
            mask = (y[:, 0] > 1e-9) & (y[:, 1] > 1e-9)
            other = (hm[:, ~mask]*w[None, ~mask])@lm[:, ~mask].T
            # interval_mass itself floors its bandwidth. Use exactly that
            # effective scale for state3, retaining legacy reported Scott bands.
            scales = np.maximum(bandwidth, 1e-8)
            spec = gate.CapInput(xs, ys, delta, y[mask], scales, w[mask], other)
            if any(np.any(~np.isfinite(x)) for x in (bandwidth, h0, l1, other)):
                raise FloatingPointError('Nonfinite legacy geometry')
    except (FloatingPointError, OverflowError) as exc:
        raise gate.RecoverableNumericalError('Legacy geometry finite arithmetic failure') from exc
    return spec, h0, l1, span, cap_width, bandwidth


class CorrelatedRendererV55:
    """No market authorization: frozen statistical contrast, synthetic tests.

    `model` is the original MonthlyDistribution. Its samples method is invoked
    once per new query; both intact baseline caps consume the same frozen copy.
    Audit metadata is a sidecar so identity/fallback outputs stay byte-for-byte
    dictionary-equivalent to original022. Returned forecasts/audits are copies.
    Finite original nonstate3 negative extensions remain untouched atoms under
    interval_mass's original <=1e-9 rule. Original target_pairs retains its own
    label/prefix compatibility tolerance; this wrapper adds no target clipping
    or changed source-quality admission.
    """
    def __init__(self, columns, correlated=True):
        self.columns = tuple(columns)
        self.correlated = bool(correlated)
        self.original = SmoothRectangle(columns, 'scott')
        self.model = self.original.model
        self.cache = {}
        self.audits = {}
        self.last_cutoff = None

    def _identity(self, history, current):
        # Deliberately exclude current labels and other future/outcome fields.
        selected = {k: current[k] for k in ('session', 'cutoff', 'mode', 'anchor', 'atr', 'observed')}
        selected['feature_source_latest'] = current.get('feature_source_latest')
        selected['features'] = {k: current['features'].get(k) for k in self.columns}
        return hashlib.sha256(pickle.dumps((history, selected), protocol=5)).hexdigest()

    def _guard(self, history, current, cap):
        if cap not in gate.CAPS or current['mode'] != 'midnight':
            raise gate.SchemaError('Midnight W1/W2 only')
        if str(current['session'])[:4] >= '2025' or current['cutoff'].year >= 2025:
            raise gate.SchemaError('Final reserve remains closed')
        cutoff = pd.Timestamp(current['cutoff'])
        if pd.isna(cutoff) or cutoff.tzinfo is None:
            raise gate.SchemaError('Aware NY civil midnight required')
        local = cutoff.tz_convert('America/New_York')
        if (any((local.hour, local.minute, local.second, local.microsecond, local.nanosecond))
                or str(current['session']) != local.date().isoformat()):
            raise gate.SchemaError('Exact NY civil midnight/session required')
        latest = current.get('feature_source_latest')
        if latest is not None:
            stamp = pd.Timestamp(latest)
            if stamp.tzinfo is None or pd.isna(stamp) or stamp > cutoff:
                raise gate.SchemaError('Future or naive feature source lineage')
        if len(history) > 504 or any(aware_stamp(row['end'], 'history end') > cutoff for row in history):
            raise gate.SchemaError('Future labels or support exceeds original504 budget')
        if self.last_cutoff is not None and current['cutoff'] < self.last_cutoff:
            raise gate.SchemaError('Backward query')
        values = np.asarray([current['anchor'], current['atr'], *current['observed']], float)
        if np.any(~np.isfinite(values)) or values[0] <= 0 or values[1] <= 0:
            raise gate.SchemaError('Finite positive anchor/ATR and finite prefix required')

    def forecast(self, history, current, width_model):
        self._guard(history, current, width_model)
        key = (current['session'], current['cutoff'])
        identity = self._identity(history, current)
        if key in self.cache:
            if self.cache[key][0] != identity:
                raise gate.SchemaError('Cached publication input identity changed')
            return copy.deepcopy(self.cache[key][1][width_model])
        payload = copy.deepcopy(self.model.samples(history, current))
        y, w, prob, meta = payload
        y, w = np.asarray(y, float), np.asarray(w, float)
        if (w.ndim != 1 or y.ndim != 2 or y.shape != (len(w), 2) or not 0 < len(w) <= 504
                or np.any(~np.isfinite(y)) or np.any(~np.isfinite(w))
                or np.any(w < 0) or not np.isclose(w.sum(), 1., rtol=0, atol=1e-14)):
            raise gate.SchemaError('Invalid original paired donor payload')
        state = (y[:, 0] > 1e-9).astype(int)+2*(y[:, 1] > 1e-9).astype(int)
        probabilities = np.asarray(prob, float)
        if (probabilities.shape != (4,) or np.any(~np.isfinite(probabilities))
                or np.any(probabilities < 0) or np.any(probabilities > 1)
                or not np.allclose(probabilities, np.bincount(state, weights=w, minlength=4), rtol=0, atol=1e-14)):
            raise gate.SchemaError('Original state probability payload differs from donor mass')
        latest_end = aware_stamp(meta['training_latest_end'], 'training latest end')
        if latest_end > current['cutoff']:
            raise gate.SchemaError('Future donor lineage')
        fit = meta['model_fit_cutoff']
        if fit is not None:
            fit = aware_stamp(fit, 'model fit cutoff')
        if fit is not None and not latest_end <= fit <= current['cutoff']:
            raise gate.SchemaError('Invalid closed fit lineage')
        self.original.model = FixedSamples(payload)
        self.original.key = None
        baseline = {cap: self.original.forecast(history, current, cap) for cap in gate.CAPS}
        audit = {'session': current['session'], 'cutoff': current['cutoff'],
                 'rho': None, 'support_count': len(w), 'original_lineage': copy.deepcopy(meta),
                 'ordered_donors': y.copy(), 'ordered_weights': w.copy(),
                 'state_probabilities': probabilities.copy(),
                 'source_identity_sha256': identity, 'readiness': False}
        positive = (y[:, 0] > 1e-9) & (y[:, 1] > 1e-9) & (w > 0)
        audit.update(state3_positive_weight_donors=int(positive.sum()),
                     state3_mass=float(w[(y[:, 0] > 1e-9) & (y[:, 1] > 1e-9)].sum()))
        result = baseline
        try:
            rho, positive = weighted_rho(y, w) if self.correlated else (0., positive)
            audit.update(rho=rho, state3_positive_weight_donors=int(positive.sum()),
                         state3_mass=float(w[(y[:, 0] > 1e-9) & (y[:, 1] > 1e-9)].sum()))
            if not self.correlated:
                rho = 0.
                audit['rho'] = 0.
            if rho == 0:
                audit['decision'] = 'rho_zero_original022_identity'
            else:
                geometry = {cap: legacy_spec(y, w, current, cap) for cap in gate.CAPS}
                decision = gate.evaluate_publication({cap: geometry[cap][0] for cap in gate.CAPS}, rho)
                audit['decision'] = copy.deepcopy(decision)
                audit['caps'] = {}
                evaluations = {}
                for cap, detail in zip(gate.CAPS, decision.caps):
                    spec = geometry[cap][0]
                    info = {'shape': (len(spec.x_starts), len(spec.y_starts)),
                            'order': detail.order, 'numerical_error': detail.numerical_error,
                            'support_sha256': hashlib.sha256(pickle.dumps((spec.means, spec.scales, spec.weights), protocol=5)).hexdigest(),
                            'candidate_sha256': hashlib.sha256(pickle.dumps((spec.x_starts, spec.y_starts, spec.span), protocol=5)).hexdigest()}
                    info.update(spec=copy.deepcopy(spec), hod_starts=geometry[cap][1].copy(),
                                lod_ends=geometry[cap][2].copy(), span_points=float(geometry[cap][3]),
                                width_cap=float(geometry[cap][4]), scott_bands=geometry[cap][5].copy())
                    if detail.numerical_error is None:
                        scores, estimate = gate.evaluate_cap(spec, rho)
                        check = gate.all_contender_winner(scores, estimate.total_analytic_error_bound)
                        if check != detail.winner:
                            raise gate.RecoverableNumericalError('Repeated gate decision differs')
                        evaluations[cap] = scores
                        info.update(score_sha256=hashlib.sha256(scores.tobytes()).hexdigest(),
                            scores=scores.copy(), series_errors=estimate.series_error_bound.copy(),
                            tail_errors=estimate.tail_error_bound.copy(),
                            analytic_error_sha256=hashlib.sha256(estimate.total_analytic_error_bound.tobytes()).hexdigest(),
                            max_series_bound=detail.max_series_bound, max_tail_bound=detail.max_tail_bound)
                    audit['caps'][cap] = info
                if decision.correlated_publication_requested:
                    result = {}
                    for cap, detail in zip(gate.CAPS, decision.caps):
                        spec, h0, l1, span, cap_width, bandwidth = geometry[cap]
                        scores = evaluations[cap]
                        i, j = detail.winner.index
                        forecast = copy.deepcopy(baseline[cap])
                        forecast.update(hod_zone=(float(h0[i]), float(h0[i]+span)),
                            lod_zone=(float(l1[j]-span), float(l1[j])), width_cap=cap_width,
                            predictive_rectangle_mass=float(scores[i, j]))
                        forecast['metadata']['correlated_renderer_v55'] = {
                            'rho': rho, 'decision': 'both_caps_resolved',
                            'order': detail.order, 'max_series_bound': detail.max_series_bound,
                            'max_tail_bound': detail.max_tail_bound, 'mass_is_calibrated': False}
                        result[cap] = forecast
        except gate.RecoverableNumericalError as exc:
            result = baseline
            audit['decision'] = 'recoverable_numerical_failure_original022_both'
            audit['numerical_error'] = str(exc)
        self.cache[key] = (identity, copy.deepcopy(result))
        self.audits[key] = copy.deepcopy(audit)
        self.last_cutoff = current['cutoff']
        return copy.deepcopy(result[width_model])

    def audit(self, session, cutoff):
        return copy.deepcopy(self.audits[(session, cutoff)])
