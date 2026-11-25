"""Causal HOD/LOD expert pairing, copying exactly one immutable zone per side.

Two gates are frozen: separate marginal-success scorers, and a joint scorer on
target-independent expert-pair proposals. Current labels remain opaque. All
training labels come from source forecasts whose complete session has closed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from functools import lru_cache

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier

from src.models.indicator_research import impute, median_values
from src.models.regime_ensemble_v9 import (
    CONTEXT_COLUMNS, ROOT, _compact, expert_key, load_context, load_experts,
)
from src.prediction.zones import width


METHODS = ('paired_marginal_gate', 'paired_joint_gate')
MIN_GATE_SESSIONS = 120
PARAMS = dict(n_estimators=100, learning_rate=.04, num_leaves=7, max_depth=4,
    min_child_samples=30, min_child_weight=3., reg_lambda=20., max_bin=63,
    colsample_bytree=1., n_jobs=1, random_state=271828, deterministic=True,
    force_col_wise=True, verbosity=-1)

SNAPSHOT_FILE = 'data/processed/market_math_examples_v8.json'


@lru_cache(maxsize=1)
def _canonical_snapshots(root_string):
    filename = Path(root_string)/SNAPSHOT_FILE
    raw = filename.read_bytes()
    out = {}
    for r in json.loads(raw):
        if r['session'] >= '2025-01-01':
            raise ValueError('Final reserve is closed')
        if r['mode'] != 'midnight':
            continue
        sid = r['session']
        if sid in out:
            raise ValueError('Duplicate canonical snapshot')
        pub, end = _stamp(r['cutoff']), _stamp(r['end'])
        if end <= pub:
            raise ValueError('Invalid canonical session chronology')
        if r.get('feature_source_latest') is not None and _stamp(r['feature_source_latest']) > pub:
            raise ValueError('Unavailable canonical publication features')
        out[sid] = dict(session=sid,cutoff=pub,end=end,
            anchor=r['anchor'],atr=r['atr'],observed=r['observed'],contract=r['contract'],
            truth=(r['hod'],r['lod']))
    return out, dict(file=SNAPSHOT_FILE,sha256=hashlib.sha256(raw).hexdigest())


def _stamp(value):
    t = pd.Timestamp(value)
    if t.tzinfo is None:
        raise ValueError('Timezone-aware publication and closure required')
    return t


def proposal_pairs(n_experts, rng, n_cross=32):
    """All diagonals plus a uniform sample of distinct crossed expert IDs.

    The function receives no labels, successes or current realized extremes.
    Small fixture libraries use all crossings if there are fewer than32.
    """
    if n_experts < 1:
        raise ValueError('An expert library is required')
    diagonal = np.column_stack([np.arange(n_experts), np.arange(n_experts)])
    crossed = np.asarray([(h, l) for h in range(n_experts) for l in range(n_experts) if h != l], dtype=int).reshape(-1, 2)
    if len(crossed):
        crossed = crossed[rng.choice(len(crossed), size=min(n_cross, len(crossed)), replace=False)]
        return np.concatenate([diagonal, crossed], axis=0)
    return diagonal


def side_success(source, side):
    """Caller must enforce source.end<=publication BEFORE calling this helper."""
    truth = source['truth'][0 if side == 'high' else 1]
    zone = source['hod_zone' if side == 'high' else 'lod_zone']
    if truth is None or zone is None:
        return 0.
    return float(zone[0] <= truth <= zone[1])


class PairedExpertGate:
    def __init__(self, method, columns=None, root=None, journals=None, feature_rows=None, canonical_rows=None):
        if method not in METHODS:
            raise ValueError('Unknown frozen paired-expert gate')
        self.method = method
        self.columns = CONTEXT_COLUMNS
        if journals is None:
            root_string = str(root or ROOT)
            self.sources, sources = load_experts(root_string)
            self.context = load_context(root_string)
            self.canonical, canonical_manifest = _canonical_snapshots(root_string)
            # Never mutate the lru-cached library manifest shared with lot017.
            self.source_manifest = [dict(s) for s in sources] + [canonical_manifest]
        else:
            self.sources = {wm: {name: _compact(rows) for name, rows in experts.items()}
                for wm, experts in journals.items()}
            self.source_manifest = []
            self.context = feature_rows or {}
            # Fixture injection only. Real research always uses the independently
            # hashed canonical cache above, rather than an expert's own truth.
            if canonical_rows is None:
                first = next(iter(next(iter(journals.values())).values()))
                if any('atr' not in r for r in first):
                    raise ValueError('Injected sources require canonical rows with explicit ATR')
                canonical_rows = first
            self.canonical = {r['session']: dict(session=r['session'],cutoff=_stamp(r['cutoff']),
                end=_stamp(r['end']),anchor=r['anchor'],atr=r['atr'],observed=r['observed'],
                contract=r.get('contract'),truth=(r.get('hod'),r.get('lod'))) for r in canonical_rows}
        self.library_sha256 = hashlib.sha256(json.dumps(self.source_manifest, sort_keys=True).encode()).hexdigest()
        self.cache = {}
        self.identities = {len(v):np.eye(len(v)).tolist() for v in self.sources.values()}

    def _context(self, features):
        return [features.get(k) for k in self.columns]

    @staticmethod
    def _side_geometry(source, side, atr):
        zone = source['hod_zone' if side == 'high' else 'lod_zone']
        observed = source['observed']
        if zone is None or observed is None or atr is None or not np.isfinite(atr) or atr <= 0:
            return [np.nan] * 5
        lo, hi = zone
        if side == 'high':
            a, b = (lo-observed[0])/atr, (hi-observed[0])/atr
        else:
            a, b = (observed[1]-hi)/atr, (observed[1]-lo)/atr
        probabilities = source.get('state_probabilities')
        atom = np.nan if probabilities is None else float(probabilities[0] + probabilities[2 if side == 'high' else 1])
        return [a, b, ((lo+hi)/2-source['anchor'])/atr, (hi-lo)/atr, atom]

    def _design(self, features, high, low, hi_id, lo_id, n_experts, atr, side=None):
        context = self._context(features)
        if side is not None:
            source = high if side == 'high' else low
            identity = hi_id if side == 'high' else lo_id
            return context + self._side_geometry(source, side, atr) + self.identities[n_experts][identity]
        hg = self._side_geometry(high, 'high', atr)
        lg = self._side_geometry(low, 'low', atr)
        hz, lz = high['hod_zone'], low['lod_zone']
        if hz is None or lz is None:
            pair_geometry = [np.nan] * 3
        else:
            pair_geometry = [(hz[0]-lz[1])/atr, (hz[1]-lz[0])/atr, hg[0]-lg[0]]
        return (context + hg + lg + pair_geometry + [float(hi_id == lo_id)]
            + self.identities[n_experts][hi_id] + self.identities[n_experts][lo_id])

    @staticmethod
    def _past(experts, cutoff):
        first = next(iter(experts.values()))
        sessions = sorted(sid for sid, r in first.items() if r['end'] <= cutoff)
        for expert in experts.values():
            if any(sid not in expert or expert[sid]['end'] > cutoff for sid in sessions):
                raise ValueError('Unaligned closed expert histories')
        return sessions[-504:]

    def _fit_estimator(self, raw, labels, weights):
        raw = np.asarray(raw, dtype=float)
        labels = np.asarray(labels, dtype=int)
        weights = np.asarray(weights, dtype=float)
        med = median_values(raw)
        x = impute(raw, med)
        constant = float(np.average(labels, weights=weights))
        model = None
        if len(np.unique(labels)) > 1:
            model = LGBMClassifier(**PARAMS)
            model.fit(x, labels, sample_weight=weights)
        return dict(model=model, median=med, constant=constant,
            rows=len(labels), total_weight=float(weights.sum()))

    @staticmethod
    def _predict(estimator, raw):
        if estimator['model'] is None:
            return np.full(len(raw), estimator['constant'])
        x = impute(np.asarray(raw, dtype=float), estimator['median'])
        return np.asarray(estimator['model'].booster_.predict(x, num_threads=1))

    def _fit(self, experts, prior, cut, month):
        names = list(experts)
        n = len(names)
        rng = np.random.default_rng(271828)
        design_h, design_l, target_h, target_l, weight_m = [], [], [], [], []
        design_joint, target_joint, weight_joint = [], [], []
        for sid in prior:
            records = [experts[name][sid] for name in names]
            canonical = self.canonical[sid]
            if canonical['end'] > cut or any(r['end'] > cut for r in records):
                raise ValueError('Future expert label')
            # Label access starts only AFTER the complete-session closure fence.
            truths = [r['truth'] for r in records]
            if any(t != canonical['truth'] for t in truths):
                raise ValueError('Expert sources disagree with the closed canonical target')
            for r in records:
                for field in ['cutoff','end','anchor','contract','observed']:
                    if r[field] != canonical[field]:
                        raise ValueError('Closed source does not match its canonical snapshot')
                if r['training_latest_end'] is not None and _stamp(r['training_latest_end']) > r['cutoff']:
                    raise ValueError('Historical source expert is not out-of-sample at publication')
            features = self.context.get(sid, {})
            atr = canonical['atr']
            if atr is None or not np.isfinite(atr) or atr <= 0:
                # A missing historical input remains in training with missing
                # geometry; it does not remove this eligible session's failures.
                atr = np.nan
            if self.method == 'paired_marginal_gate':
                for i, r in enumerate(records):
                    design_h.append(self._design(features,r,r,i,i,n,atr,side='high'))
                    design_l.append(self._design(features,r,r,i,i,n,atr,side='low'))
                    target_h.append(side_success(r,'high'))
                    target_l.append(side_success(r,'low'))
                    weight_m.append(1./n)
            else:
                # Proposal identities do not depend on realized winners/labels.
                pairs = proposal_pairs(n, rng)
                for h, l in pairs:
                    design_joint.append(self._design(features,records[h],records[l],h,l,n,atr))
                    target_joint.append(side_success(records[h],'high')*side_success(records[l],'low'))
                    weight_joint.append(1./len(pairs))
        if self.method == 'paired_marginal_gate':
            fitted = dict(high=self._fit_estimator(design_h,target_h,weight_m),
                low=self._fit_estimator(design_l,target_l,weight_m))
        else:
            fitted = dict(joint=self._fit_estimator(design_joint,target_joint,weight_joint))
        return dict(month=month, cutoff=cut, count=len(prior),
            latest_end=max(experts[names[0]][sid]['end'] for sid in prior), fitted=fitted)

    @staticmethod
    def _available(experts, current, cut, cap):
        available = []
        for name, source in experts.items():
            r = source.get(current['session'])
            if r is None or r['hod_zone'] is None or r['lod_zone'] is None:
                continue
            if r['cutoff'] != cut or r['contract'] != current.get('contract') or r['anchor'] != current['anchor']:
                raise ValueError('Source does not match the publication snapshot')
            if r['observed'] != current['observed']:
                raise ValueError('Source does not match the known midnight prefix')
            if r['end'] != _stamp(current['end']):
                raise ValueError('Source does not match the known session closure')
            if r['training_latest_end'] is not None and _stamp(r['training_latest_end']) > cut:
                raise ValueError('Source expert trained on future labels')
            if r['width_cap'] != cap:
                raise ValueError('Source changes the frozen width policy')
            for field in ['hod_zone','lod_zone']:
                lo, hi = r[field]
                if not np.isfinite([lo,hi]).all() or not 0 <= hi-lo <= cap+1e-9:
                    raise ValueError('Invalid source zone width')
                if lo*4 != round(lo*4) or hi*4 != round(hi*4):
                    raise ValueError('Source zone is not on NQ ticks')
            if r['hod_zone'][0] < current['observed'][0] or r['lod_zone'][1] > current['observed'][1]:
                raise ValueError('Source zone violates the known prefix')
            available.append(name)
        return available

    def forecast(self, history, current, width_model):
        if current['mode'] != 'midnight' or current['session'] >= '2025-01-01':
            raise ValueError('Pre-2025 midnight research only; final reserve closed')
        cut = _stamp(current['cutoff'])
        if any(_stamp(r['end']) > cut for r in history):
            raise ValueError('Future training history')
        if current.get('feature_source_latest') is not None and _stamp(current['feature_source_latest']) > cut:
            raise ValueError('Unavailable publication features')
        experts = self.sources[width_model]
        names = list(experts)
        canonical = self.canonical[current['session']]
        for field in ['cutoff','end','anchor','atr','contract','observed']:
            expected = _stamp(current[field]) if field in ['cutoff','end'] else current.get(field)
            if canonical[field] != expected:
                raise ValueError('Current source does not match the canonical publication')
        cap = width(width_model,current['anchor'])
        available = self._available(experts,current,cut,cap)
        if not available:
            return dict(hod_zone=None,lod_zone=None,width_cap=None,state_probabilities=None,
                predictive_rectangle_mass=None,reason='no_available_source_expert',
                metadata=dict(selected_expert=None,source_high_expert=None,source_low_expert=None,
                    training_samples=0,training_latest_end=max((_stamp(r['end']) for r in history),default=cut),
                    model_fit_cutoff=None,calibration_samples=0,fallback=True))
        prior = self._past(experts,cut)
        fallback = len(prior) < MIN_GATE_SESSIONS
        default = expert_key('EXP-20261125-013','leaf_forest__deviations') if width_model == 'W1' else expert_key('EXP-20261124-009','007_base')
        default = default if default in available else available[0]
        score_h = score_l = score_joint = None
        cache = None
        if fallback:
            high_name = low_name = default
        else:
            cache = self.cache.get(width_model)
            if cache is None or cache['month'] != current['session'][:7] or cache['cutoff'] > cut:
                cache = self._fit(experts,prior,cut,current['session'][:7])
                self.cache[width_model] = cache
            features, atr = current['features'], current['atr']
            if self.method == 'paired_marginal_gate':
                qh = [self._design(features,experts[name][current['session']],experts[name][current['session']],
                    names.index(name),names.index(name),len(names),atr,side='high') for name in available]
                ql = [self._design(features,experts[name][current['session']],experts[name][current['session']],
                    names.index(name),names.index(name),len(names),atr,side='low') for name in available]
                ph = self._predict(cache['fitted']['high'],qh)
                pl = self._predict(cache['fitted']['low'],ql)
                ih, il = int(np.argmax(ph)), int(np.argmax(pl))
                high_name, low_name = available[ih], available[il]
                score_h, score_l = float(ph[ih]), float(pl[il])
            else:
                pairs = [(h,l) for h in available for l in available]
                raw = [self._design(features,experts[h][current['session']],experts[l][current['session']],
                    names.index(h),names.index(l),len(names),atr) for h,l in pairs]
                scores = self._predict(cache['fitted']['joint'],raw)
                k = int(np.argmax(scores));high_name,low_name = pairs[k];score_joint=float(scores[k])
        high, low = experts[high_name][current['session']], experts[low_name][current['session']]
        selector_latest = cache['latest_end'] if cache is not None else max((experts[names[0]][sid]['end'] for sid in prior),default=None)
        trained = [t for t in [selector_latest,
            _stamp(high['training_latest_end']) if high['training_latest_end'] else None,
            _stamp(low['training_latest_end']) if low['training_latest_end'] else None] if t is not None]
        latest = max(trained,default=max((_stamp(r['end']) for r in history),default=cut))
        if latest > cut:
            raise ValueError('Future fitted source')
        fit = cache['fitted'] if cache is not None else {}
        meta = dict(selected_expert=None,source_high_expert=high_name,source_low_expert=low_name,
            selector=self.method,training_samples=cache['count'] if cache is not None else len(prior),
            training_latest_end=latest,model_fit_cutoff=cut,
            gate_fit_cutoff=cache['cutoff'] if cache is not None else None,
            selector_latest_end=selector_latest,source_forecast_cutoff=cut,
            source_high_training_latest_end=high['training_latest_end'],
            source_low_training_latest_end=low['training_latest_end'],
            calibration_samples=0,fallback=fallback,expert_library_size=len(names),
            expert_library_sha256=self.library_sha256,gate_high_score=score_h,
            gate_low_score=score_l,gate_joint_score=score_joint,
            gate_score_is_calibrated_probability=False,
            gate_training_rows={k:v['rows'] for k,v in fit.items()},
            gate_training_total_weight={k:v['total_weight'] for k,v in fit.items()},
            candidate_pairs=len(available)**2,
            source_policy='one exact immutable zone per side; only closed prior outcomes train the gate')
        return dict(hod_zone=list(high['hod_zone']),lod_zone=list(low['lod_zone']),width_cap=cap,
            state_probabilities=None,predictive_rectangle_mass=None,metadata=meta)
