"""Past-only LightGBM quantile densities, with explicit zero-extension atoms.

The empirical copula is calibrated on a chronological suffix excluded from model
fit. Prediction enumerates the possible extension states; the current true state
or realized extremes are never used.
"""
from __future__ import annotations

from contextlib import nullcontext
import numpy as np
from lightgbm import LGBMClassifier, LGBMRegressor
from threadpoolctl import threadpool_limits

from src.models.extension_distributions import extension_neighbors, target_pairs, states
from src.models.indicator_research import matrix, median_values, impute


QUANTILES = np.array([.05, .15, .30, .50, .70, .85, .95])
METHODS = ('quantile_direct_copula', 'quantile_hurdle_copula', 'quantile_hurdle_ewma')
PARAMS = dict(n_estimators=80, learning_rate=.04, num_leaves=7, max_depth=3,
              min_child_samples=25, reg_lambda=5., colsample_bytree=.8,
              random_state=271828, n_jobs=1, verbosity=-1,
              deterministic=True, force_col_wise=True)


def _scale(row, enabled):
    if not enabled:
        return 1., False
    value = row['features'].get('ewma94')
    ok = value is not None and np.isfinite(value) and value > 0
    return (float(value), False) if ok else (1., True)


def complete_curve(predictions):
    """Monotone log-extension inverse CDF with fixed linear tail completion."""
    q = np.maximum(np.sort(np.asarray(predictions, dtype=float), axis=-1), 0.)
    lo = np.maximum(q[..., :1] - (q[..., 1:2]-q[..., :1]) * .5, 0.)
    hi = q[..., -1:] + (q[..., -1:]-q[..., -2:-1]) * .5
    return np.concatenate([lo, q, hi], axis=-1)


PROB_GRID = np.r_[0., QUANTILES, 1.]


def calibrated_pit(value, curve, random_tie=.5):
    """Randomized-at-ties PIT, based exclusively on a closed calibration label."""
    curve = np.asarray(curve)
    equal = np.flatnonzero(np.abs(curve-value) <= 1e-12)
    if len(equal):
        return float(PROB_GRID[equal[0]] + random_tie * (PROB_GRID[equal[-1]]-PROB_GRID[equal[0]]))
    return float(np.clip(np.interp(value, curve, PROB_GRID), 0., 1.))


def inverse_curve(u, curve, positive=False):
    values = np.expm1(np.interp(u, PROB_GRID, curve))
    return np.maximum(values, 1e-6 if positive else 0.)


class MonthlyQuantileDensity:
    """Three frozen quantile variants, returning extensions in original ATR units."""
    def __init__(self, columns, kind, manage_threads=True):
        if kind not in METHODS:
            raise ValueError('Unknown quantile-density method')
        self.columns = list(columns)
        self.kind = kind
        self.hurdle = kind != 'quantile_direct_copula'
        self.scaled = kind == 'quantile_hurdle_ewma'
        self.manage_threads = manage_threads
        self.month = None

    def _threads(self):
        return threadpool_limits(limits=1) if self.manage_threads else nullcontext()

    def _state_probs(self, x):
        if self.classifier is None:
            return np.tile(self.constant_states, (len(x), 1))
        raw = np.asarray(self.classifier.booster_.predict(x, num_threads=1))
        if raw.ndim == 1:
            raw = np.column_stack([1-raw, raw])
        p = np.zeros((len(x), 4))
        p[:, self.classifier.classes_.astype(int)] = raw
        return p

    def _curves(self, x, state=None):
        design = np.column_stack([x, state]) if self.hurdle else x
        output = np.zeros((len(x), 2, len(QUANTILES)))
        for j in range(2):
            for k, model in enumerate(self.predictors[j]):
                if isinstance(model, float):
                    output[:, j, k] = model
                else:
                    output[:, j, k] = model.booster_.predict(design, num_threads=1)
        return complete_curve(output)

    def _fit(self, history, current):
        nc = max(42, int(np.ceil(len(history)/4)))
        fit, cal = history[:-nc], history[-nc:]
        self.median = median_values(matrix(fit, self.columns))
        x = impute(matrix(fit, self.columns), self.median)
        cx = impute(matrix(cal, self.columns), self.median)
        factors = np.asarray([_scale(p, self.scaled)[0] for p in fit])
        cfactors = np.asarray([_scale(p, self.scaled)[0] for p in cal])
        y = target_pairs(fit)/factors[:, None]
        cy = target_pairs(cal)/cfactors[:, None]
        ys, cs = states(y), states(cy)
        self.classifier = None
        self.constant_states = np.bincount(ys, minlength=4)/len(ys)
        if self.hurdle and len(np.unique(ys)) > 1:
            self.classifier = LGBMClassifier(**PARAMS)
            self.classifier.fit(x, ys)
        design = np.column_stack([x, ys]) if self.hurdle else x
        self.predictors = []
        severity_constants = 0
        for j in range(2):
            mask = y[:, j] > 1e-9 if self.hurdle else np.ones(len(y), dtype=bool)
            target = np.log1p(y[mask, j])
            models = []
            for alpha in QUANTILES:
                if len(target) < 40 or (len(target) and np.ptp(target) < 1e-12):
                    models.append(float(np.quantile(target, alpha)) if len(target) else 0.)
                    severity_constants += 1
                else:
                    model = LGBMRegressor(objective='quantile', alpha=float(alpha), **PARAMS)
                    model.fit(design[mask], target)
                    models.append(model)
            self.predictors.append(models)
        curves = self._curves(cx, cs if self.hurdle else None)
        rng = np.random.default_rng(271828)
        tie = rng.random((len(cal), 2))
        pit = np.full((len(cal), 2), np.nan)
        for i in range(len(cal)):
            for j in range(2):
                if not self.hurdle or cy[i, j] > 1e-9:
                    pit[i, j] = calibrated_pit(np.log1p(cy[i, j]), curves[i, j], tie[i, j])
        self.pit = pit
        self.cal_states = cs
        self.independent_u = rng.random((192, 2))
        if self.hurdle:
            predicted = self._state_probs(cx).mean(axis=0)
            counts = np.bincount(cs, minlength=4)
            # This correction is learned only on the closed calibration suffix.
            actual = (counts+1)/(len(cal)+4)
            self.state_ratio = np.clip(actual/np.maximum(predicted, 1e-6), .25, 4.)
            self.state_ratio[self.constant_states == 0] = 0.
        self.meta = dict(training_samples=len(fit), calibration_samples=len(cal),
            training_latest_end=max(p['end'] for p in history), model_fit_cutoff=current['cutoff'],
            fallback=False, quantile_levels=QUANTILES.tolist(),
            severity_constant_models=severity_constants,
            target_scale='ewma94' if self.scaled else 'atr',
            target_scale_missing_history=sum(_scale(p, self.scaled)[1] for p in history),
            copula_calibration_latest_end=max(p['end'] for p in cal))
        self.month = current['session'][:7]

    def samples(self, history, current, min_train=60):
        if current['mode'] != 'midnight' or any(p['mode'] != 'midnight' for p in history):
            raise ValueError('This protocol is midnight-only')
        if len(history) < min_train:
            raise ValueError('Insufficient closed history')
        if any(p['end'] > current['cutoff'] for p in history):
            raise ValueError('Future training labels')
        if len(history) < 180:
            y, w, p, meta = extension_neighbors(history, current, self.columns, min_train)
            return y, w, p, dict(meta, fallback=True, quantile_fallback='extension_neighbors')
        with self._threads():
            if self.month != current['session'][:7]:
                self._fit(history, current)
            if self.meta['training_latest_end'] > current['cutoff']:
                raise ValueError('Cached model is from the future')
            q = impute(matrix([current], self.columns), self.median)
            factor, missing = _scale(current, self.scaled)
            meta = dict(self.meta, fallback=self.meta['fallback'] or missing)
            if not self.hurdle:
                curve = self._curves(q)[0]
                # Resampling paired PIT rows transports empirical dependence.
                count = min(384, len(self.pit))
                indices = np.linspace(0, len(self.pit)-1, count).astype(int)
                uv = self.pit[indices]
                y = np.column_stack([inverse_curve(uv[:, j], curve[j]) for j in range(2)])
                weights = np.ones(len(y))/len(y)
            else:
                probabilities = self._state_probs(q)[0]*self.state_ratio
                probabilities /= probabilities.sum()
                support, mass, fallback_states = [], [], []
                candidate_states = np.arange(4)
                curves = self._curves(np.repeat(q, 4, axis=0), candidate_states)
                for state in range(4):
                    if probabilities[state] <= 0:
                        continue
                    count = 1 if state == 0 else 192 if state == 3 else 96
                    pool = self.pit[self.cal_states == state]
                    if not len(pool):
                        pool = self.independent_u
                        fallback_states.append(state)
                    count = min(count, len(pool))
                    indices = np.linspace(0, len(pool)-1, count).astype(int)
                    uv = pool[indices]
                    values = np.zeros((count, 2))
                    for j in range(2):
                        if state & (1 << j):
                            u = uv[:, j]
                            if not np.isfinite(u).all():
                                u = self.independent_u[np.arange(count) % len(self.independent_u), j]
                            values[:, j] = inverse_curve(u, curves[state, j], positive=True)
                    support.append(values)
                    mass.append(np.full(count, probabilities[state]/count))
                y = np.concatenate(support, axis=0)*factor
                weights = np.concatenate(mass)
                meta['copula_independence_fallback_states'] = fallback_states
            weights /= weights.sum()
            prob = np.bincount(states(y), weights=weights, minlength=4)
            if not np.isfinite(y).all() or np.min(y) < 0:
                raise ValueError('Invalid predictive quantiles')
            return y, weights, prob, meta
