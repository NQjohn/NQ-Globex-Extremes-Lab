"""Causal selection of immutable midnight forecast experts, separately per cap.

The selector copies an existing expert's exact zones. It never converts zone
centres to artificial predictive samples and never widens the selected bands.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor

from src.models.indicator_research import impute, median_values
from src.prediction.zones import width


ROOT = Path(__file__).resolve().parents[2]
METHODS = ('expert_beta63','expert_beta126','expert_regime252','expert_meta504')
CONTEXT_COLUMNS = (
    'observed_high','observed_low','path_range','path_position','path_rv',
    'path_up_rv','path_down_rv','path_age_high','path_age_low',
    'log_atr_price','log_vxn','clock_remaining_share',
)
EXPERTS = (
    ('EXP-20261125-013','leaf_forest__deviations'),
    ('EXP-20261124-012','leaf_forest__liquidity'),
    ('EXP-20261124-012','leaf_forest__market'),
    ('EXP-20261124-012','leaf_forest__path'),
    ('EXP-20261124-011','extension_neighbors__liquidity'),
    ('EXP-20261124-011','anchor_neighbors__market'),
    ('EXP-20261124-012','hurdle_forest__liquidity'),
    ('EXP-20261124-012','hurdle_logit_neighbors__liquidity'),
    ('EXP-20261125-013','leaf_forest__clock'),
    ('EXP-20261125-013','leaf_forest__all_math'),
    ('EXP-20261125-013','brownian_t4__all_math'),
    ('EXP-20261125-013','scale_neighbors__all_math'),
    ('EXP-20261125-014','scaled_leaf_ewma94__vol_clock'),
    ('EXP-20261125-014','scaled_leaf_gjr_sigma__vol_clock'),
    ('EXP-20261125-014','scaled_leaf_har_range__vol_clock'),
    ('EXP-20261125-014','scaled_leaf_mad20__vol_clock'),
    ('EXP-20261124-009','007_base'),
)


def expert_key(experiment, model):
    return experiment + '/' + model


def _timestamp(value):
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        raise ValueError('Timezone-aware publication and closure required')
    return stamp


def _compact(rows):
    """Keep source truth separate and opaque until its closure is in the past."""
    out = {}
    for r in rows:
        if r['session'] >= '2025-01-01' or r['mode'] != 'midnight':
            raise ValueError('Only pre-2025 midnight forecast sources are allowed')
        sid = r['session']
        if sid in out:
            raise ValueError('Duplicate source session')
        cutoff,end = _timestamp(r['cutoff']),_timestamp(r['end'])
        if cutoff >= pd.Timestamp('2025-01-01T00:00Z') or end <= cutoff:
            raise ValueError('Invalid source chronology')
        out[sid] = dict(session=sid,cutoff=cutoff,end=end,contract=r.get('contract'),
            anchor=r.get('anchor'),observed=r.get('observed'),
            hod_zone=r.get('hod_zone'),lod_zone=r.get('lod_zone'),
            width_cap=r.get('width_cap'),state_probabilities=r.get('state_probabilities'),
            training_latest_end=r.get('training_latest_end'),
            # These values must not be inspected by a forecast before end<=cutoff.
            truth=(r.get('hod'),r.get('lod')))
    return out


@lru_cache(maxsize=1)
def load_experts(root_string):
    root = Path(root_string)
    sources = {}; manifests = []
    for wm in ['W1','W2']:
        sources[wm] = {}
        for exp,model in EXPERTS:
            relative = f'data/processed/{exp}_midnight_{model}_{wm}_journal.json'
            raw = (root/relative).read_bytes()
            sources[wm][expert_key(exp,model)] = _compact(json.loads(raw))
            manifests.append(dict(file=relative,sha256=hashlib.sha256(raw).hexdigest()))
    return sources,manifests


@lru_cache(maxsize=1)
def load_context(root_string):
    path = Path(root_string)/'data/processed/market_math_examples_v8.json'
    data = json.loads(path.read_text())
    context = {}
    for r in data:
        if r['session'] >= '2025-01-01':
            raise ValueError('Final reserve is closed')
        if r['mode'] == 'midnight':
            context[r['session']] = r['features']
    return context


def joint_hit(row):
    h,l = row['truth']
    hz,lz = row['hod_zone'],row['lod_zone']
    # Unknown targets and missing forecasts are failures, not exclusions.
    if h is None or l is None or hz is None or lz is None:
        return 0.
    return float(hz[0] <= h <= hz[1] and lz[0] <= l <= lz[1])


class CausalExpertSelector:
    def __init__(self,method,columns=None,root=None,journals=None,feature_rows=None):
        if method not in METHODS:
            raise ValueError('Unknown frozen ensemble method')
        self.method = method
        self.columns = CONTEXT_COLUMNS  # fixed low-dimensional gating context
        if journals is None:
            self.sources,self.source_manifest = load_experts(str(root or ROOT))
            self.context = load_context(str(root or ROOT))
        else:
            self.sources = {wm:{name:_compact(rows) for name,rows in experts.items()}
                            for wm,experts in journals.items()}
            self.source_manifest = []
            self.context = feature_rows or {}
        self.library_sha256 = hashlib.sha256(json.dumps(self.source_manifest,sort_keys=True).encode()).hexdigest()
        self.cache = {}

    def _matrix(self,sessions):
        return np.asarray([[self.context.get(sid,{}).get(k) for k in self.columns]
                           for sid in sessions],dtype=float)

    def _past(self,sources,cutoff):
        # Forecast libraries share the same eligible sessions. Do not silently
        # remove an expert's missing forecast when evaluating its past record.
        first = next(iter(sources.values()))
        sessions = sorted(sid for sid,r in first.items() if r['end'] <= cutoff)
        for expert in sources.values():
            if any(sid not in expert or expert[sid]['end'] > cutoff for sid in sessions):
                raise ValueError('Unaligned expert outcome histories')
        return sessions

    def forecast(self,history,current,width_model):
        if current['mode'] != 'midnight' or current['session'] >= '2025-01-01':
            raise ValueError('Selector restricted to pre-2025 midnight research')
        cut = _timestamp(current['cutoff']);sid = current['session']
        if any(_timestamp(r['end']) > cut for r in history):
            raise ValueError('Future training history')
        experts = self.sources[width_model]; names = list(experts)
        available = []
        for name,source in experts.items():
            r = source.get(sid)
            if r is None or r['hod_zone'] is None or r['lod_zone'] is None:
                continue
            if r['cutoff'] != cut or r['contract'] != current.get('contract') or r['anchor'] != current['anchor']:
                raise ValueError('Forecast source does not match the publication snapshot')
            if r['observed'] != current['observed']:
                raise ValueError('Forecast source has different known prefix')
            if r['training_latest_end'] is not None and _timestamp(r['training_latest_end']) > cut:
                raise ValueError('Source expert trained on future outcomes')
            available.append(name)
        if not available:
            return dict(hod_zone=None,lod_zone=None,width_cap=None,
                state_probabilities=None,predictive_rectangle_mass=None,
                metadata=dict(reason='no_available_source_expert',selected_expert=None,
                    training_samples=0,training_latest_end=max((_timestamp(p['end']) for p in history),default=cut),
                    model_fit_cutoff=None,calibration_samples=0,fallback=True))
        fallback_name = expert_key('EXP-20261125-013','leaf_forest__deviations') if width_model=='W1' else expert_key('EXP-20261124-009','007_base')
        fallback_name = fallback_name if fallback_name in available else available[0]
        prior = self._past(experts,cut)
        limit = {'expert_beta63':63,'expert_beta126':126,'expert_regime252':252,'expert_meta504':504}[self.method]
        prior = prior[-limit:]
        count = len(prior)
        fit_cut = None
        fallback = count < 60
        scores = np.zeros(len(names))
        if fallback:
            selected = fallback_name
        else:
            # The only label access is downstream of the end<=publication filter.
            outcomes = np.asarray([[joint_hit(experts[name][s]) for name in names] for s in prior])
            query = np.asarray([[current['features'].get(k) for k in self.columns]],dtype=float)
            if self.method == 'expert_regime252':
                raw=self._matrix(prior); med=median_values(raw)
                x=impute(raw,med);q=impute(query,med)[0]
                spread=np.quantile(x,.75,axis=0)-np.quantile(x,.25,axis=0)
                spread=np.maximum(spread,1e-6);spread[len(self.columns):]=1.
                ids=np.argsort(np.sum(((x-q)/spread)**2,axis=1),kind='stable')[:63]
                scores=(outcomes[ids].sum(axis=0)+1)/(len(ids)+2)
            elif self.method == 'expert_meta504':
                cache=self.cache.get(width_model)
                month=sid[:7]
                if cache is None or cache['month']!=month or cache['cutoff']>cut:
                    raw=self._matrix(prior);med=median_values(raw);x=impute(raw,med)
                    forest=ExtraTreesRegressor(n_estimators=128,max_depth=4,min_samples_leaf=30,
                        max_features=.8,bootstrap=False,n_jobs=1,random_state=271828)
                    forest.fit(x,outcomes)
                    cache=dict(month=month,cutoff=cut,median=med,forest=forest,
                        latest_end=max(experts[names[0]][s]['end'] for s in prior),count=count)
                    self.cache[width_model]=cache
                scores=cache['forest'].predict(impute(query,cache['median']))[0]
                fit_cut=cache['cutoff'];count=cache['count']
            else:
                scores=(outcomes.sum(axis=0)+1)/(len(outcomes)+2)
            # Stable fixed-library priority resolves ties; no current outcome is read.
            selected=max(available,key=lambda name:float(scores[names.index(name)]))
        chosen=experts[selected][sid]
        cap=width(width_model,current['anchor'])
        if chosen['width_cap'] != cap:
            raise ValueError('Frozen width policy mismatch')
        for key in ['hod_zone','lod_zone']:
            lo,hi=chosen[key]
            if not (0<=hi-lo<=cap+1e-9 and lo*4==round(lo*4) and hi*4==round(hi*4)):
                raise ValueError('Source zone violates frozen cap or NQ tick')
        if chosen['hod_zone'][0] < current['observed'][0] or chosen['lod_zone'][1] > current['observed'][1]:
            raise ValueError('Source zone violates known midnight support')
        latest=max((experts[names[0]][s]['end'] for s in prior),default=None)
        # Include the selected expert's own fit provenance even for the fixed fallback.
        trained=[t for t in [latest,_timestamp(chosen['training_latest_end']) if chosen['training_latest_end'] else None] if t is not None]
        latest=max(trained,default=max((_timestamp(p['end']) for p in history),default=cut))
        if fit_cut is not None:
            latest=max(self.cache[width_model]['latest_end'],_timestamp(chosen['training_latest_end']) if chosen['training_latest_end'] else self.cache[width_model]['latest_end'])
        assert latest<=cut
        selector_latest=self.cache[width_model]['latest_end'] if fit_cut is not None else max((experts[names[0]][s]['end'] for s in prior),default=None)
        meta=dict(selected_expert=selected,selector=self.method,training_samples=count,
            training_latest_end=latest,model_fit_cutoff=cut,gate_fit_cutoff=fit_cut,
            selector_latest_end=selector_latest,source_forecast_cutoff=chosen['cutoff'],calibration_samples=0,
            fallback=fallback,gate_score=None if fallback else float(scores[names.index(selected)]),
            gate_score_is_calibrated_probability=False,expert_library_size=len(names),
            expert_library_sha256=self.library_sha256,
            source_library=selected,source_policy='immutable OOS expert zones; only closed prior outcomes gate selection')
        return dict(hod_zone=list(chosen['hod_zone']),lod_zone=list(chosen['lod_zone']),
            width_cap=cap,state_probabilities=chosen['state_probabilities'],
            predictive_rectangle_mass=None,metadata=meta)
