"""Past-only paired extension densities learned with categorical objectives.

The finite empirical pairs remain the predictive support. No current realized
extreme, state or future label is read, including in the autoregressive model:
the unknown first-side bin is explicitly marginalized at prediction.
"""
from contextlib import nullcontext

import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from threadpoolctl import threadpool_limits

from src.models.extension_distributions import extension_neighbors, states, target_pairs
from src.models.indicator_research import impute, matrix, median_values


KINDS = ('joint_bins_fixed', 'joint_bins_quantile', 'joint_autoreg', 'joint_product_bins')
FIXED_EDGES = np.array([.125, .25, .5, 1., 2.])


def marginal_bins(values, edges):
    """A distinct zero atom plus ordered positive extension bins."""
    values = np.asarray(values, dtype=float)
    if not np.isfinite(values).all() or (values < -1e-9).any():
        raise ValueError('Finite nonnegative midnight extensions required')
    return np.where(values <= 1e-9, 0, 1 + np.searchsorted(edges, values, side='right')).astype(int)


def classifier():
    # No class balancing: empirical class mass, rather than rare-class recall,
    # is the quantity used by the fixed-width joint interval optimizer.
    return ExtraTreesClassifier(n_estimators=128, max_depth=8, min_samples_leaf=10,
        max_features=.8, bootstrap=False, n_jobs=1, class_weight=None,
        criterion='gini', random_state=271828)


def forest_weights(forest, training_leaves, query):
    leaf = forest.apply(query)[0]
    matches = training_leaves == leaf
    counts = matches.sum(axis=0)
    # A query leaf necessarily contains training rows for an ordinary tree.
    if (counts <= 0).any():
        raise ValueError('Empty classifier leaf')
    w = (matches / counts).mean(axis=1)
    return w / w.sum()


def cell_weights(hbin, lbin, joint_mass, local_weight):
    """Spread predicted cell mass over actual historical pairs in that cell.

    Unsupported Cartesian cells receive no invented pair. Their mass is removed
    and the distribution is renormalized on empirical support. This restriction
    is an explicit model limitation, not an observed outcome of the current day.
    """
    w = np.zeros(len(hbin), dtype=float)
    for h, l in np.unique(np.column_stack([hbin, lbin]), axis=0):
        mask = (hbin == h) & (lbin == l)
        inside = local_weight[mask]
        w[mask] = joint_mass[h, l] * inside / inside.sum()
    total = float(w.sum())
    if not np.isfinite(total) or total <= 0:
        raise ValueError('No mass on historical predictive support')
    return w / total


class JointDensityDistribution:
    """Monthly conditional density for minuit; same .samples contract as v7."""
    def __init__(self, columns, kind='joint_bins_fixed', manage_threads=True):
        if kind not in KINDS:
            raise ValueError('Unknown frozen joint density method')
        self.columns = list(columns)
        self.kind = kind
        self.manage_threads = manage_threads
        self.month = None

    def thread_context(self):
        return threadpool_limits(limits=1) if self.manage_threads else nullcontext()

    @staticmethod
    def check_history(history, current, min_train):
        if current['mode'] != 'midnight':
            raise ValueError('Joint density v9 is midnight-only')
        if current['session'] >= '2025-01-01':
            raise ValueError('Final reserve is closed')
        stamp = current.get('feature_source_latest')
        if stamp is not None and stamp > current['cutoff']:
            raise ValueError('Unavailable current features')
        if len(history) < min_train:
            raise ValueError('Insufficient closed training history')
        for row in history:
            if row['mode'] != 'midnight' or row['session'] >= '2025-01-01':
                raise ValueError('Invalid training scope')
            if row['end'] > current['cutoff']:
                raise ValueError('Future training labels')
            stamp = row.get('feature_source_latest')
            if stamp is not None and stamp > row['cutoff']:
                raise ValueError('Unavailable historical features')

    def fit(self, history, current):
        raw = matrix(history, self.columns)
        self.median = median_values(raw)
        self.x = impute(raw, self.median)
        self.y = target_pairs(history)
        if self.kind == 'joint_bins_quantile':
            self.edges = []
            for j in [0, 1]:
                positive = self.y[self.y[:, j] > 1e-9, j]
                # Duplicate cutpoints are removed rather than creating empty
                # artificial classes. Every threshold comes from this fit only.
                edge = np.unique(np.quantile(positive, [.2,.4,.6,.8])) if len(positive) else np.array([])
                self.edges.append(edge)
        else:
            self.edges = [FIXED_EDGES.copy(), FIXED_EDGES.copy()]
        self.hbin = marginal_bins(self.y[:, 0], self.edges[0])
        self.lbin = marginal_bins(self.y[:, 1], self.edges[1])
        self.nh = len(self.edges[0]) + 2
        self.nl = len(self.edges[1]) + 2
        self.meta = dict(training_samples=len(history), calibration_samples=0,
            training_latest_end=max(r['end'] for r in history),
            model_fit_cutoff=current['cutoff'], fallback=False,
            density_objective=self.kind, density_fit_cells=int(len(np.unique(self.hbin*self.nl+self.lbin))),
            density_h_edges=self.edges[0].tolist(), density_l_edges=self.edges[1].tolist())
        if self.kind.startswith('joint_bins_'):
            self.forest = classifier()
            self.forest.fit(self.x, self.hbin*self.nl+self.lbin)
            self.leaves = self.forest.apply(self.x)
        else:
            self.high_model = classifier()
            self.low_model = classifier()
            self.high_model.fit(self.x, self.hbin)
            self.low_input = np.column_stack([self.x, self.hbin]) if self.kind == 'joint_autoreg' else self.x
            self.low_model.fit(self.low_input, self.lbin)
            # Robust query distances affect only distribution WITHIN a cell.
            spread = np.quantile(self.x, .75, axis=0) - np.quantile(self.x, .25, axis=0)
            self.spread = np.where(spread >= 1e-6, spread, 1.)
            self.spread[len(self.columns):] = 1.
        self.month = current['session'][:7]

    def samples(self, history, current, min_train=60):
        self.check_history(history, current, min_train)
        if len(history) < 180:
            y, w, p, meta = extension_neighbors(history, current, self.columns, min_train)
            return y, w, p, dict(meta, fallback=True, density_objective=self.kind)
        with self.thread_context():
            if self.month != current['session'][:7]:
                self.fit(history, current)
            if self.meta['model_fit_cutoff'] > current['cutoff']:
                raise ValueError('Backward query would reuse a future fit')
            q = impute(matrix([current], self.columns), self.median)
            if self.kind.startswith('joint_bins_'):
                w = forest_weights(self.forest, self.leaves, q)
            else:
                ph = np.zeros(self.nh)
                ph[self.high_model.classes_.astype(int)] = self.high_model.predict_proba(q)[0]
                mass = np.zeros((self.nh, self.nl))
                if self.kind == 'joint_autoreg':
                    # Enumerate all candidate H bins, never the realized H bin.
                    hc = self.high_model.classes_.astype(int)
                    lc = self.low_model.classes_.astype(int)
                    qh = np.column_stack([np.repeat(q, len(hc), axis=0), hc])
                    conditional = self.low_model.predict_proba(qh)
                    mass[np.ix_(hc, lc)] = ph[hc, None]*conditional
                else:
                    pl = np.zeros(self.nl)
                    pl[self.low_model.classes_.astype(int)] = self.low_model.predict_proba(q)[0]
                    mass = ph[:, None]*pl[None, :]
                distance = np.mean(((self.x-q[0])/self.spread)**2, axis=1)
                bandwidth = max(float(np.median(distance[distance > 0])) if (distance > 0).any() else 1., 1e-6)
                local = .05 + .95*np.exp(-.5*np.minimum(distance/bandwidth, 100.))
                w = cell_weights(self.hbin, self.lbin, mass, local)
        p = np.bincount(states(self.y), weights=w, minlength=4)
        return self.y, w, p, dict(self.meta)
