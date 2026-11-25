"""Shared coverage gate on causal forecast geometry; exact expert zones only."""
from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier

from src.models.regime_ensemble_v9 import (
    ROOT,CONTEXT_COLUMNS,load_experts,joint_hit,expert_key,_compact,_timestamp,
)
from src.prediction.zones import width

METHODS=('geometry_compact','geometry_full')
GEOMETRY_NAMES=(
    'high_lo_from_prefix','high_hi_from_prefix','low_lo_from_prefix','low_hi_from_prefix',
    'high_center_from_anchor','low_center_from_anchor','high_width_atr','low_width_atr',
    'touch_high_atom','touch_low_atom','touch_both_atoms',
    'state0','state1','state2','state3','state_probabilities_known',
    'high_minus_consensus','low_minus_consensus','high_consensus_iqr','low_consensus_iqr',
    'high_overlap_share','low_overlap_share','joint_overlap_share','expert_availability_share',
)
KNOWN_KEYS=('session','mode','cutoff','end','contract','anchor','atr','observed','features','feature_source_latest')


@lru_cache(maxsize=1)
def load_publications(root_string):
    path=Path(root_string)/'data/processed/market_math_examples_v8.json'
    raw=path.read_bytes();rows=json.loads(raw);out={}
    for r in rows:
        if r['session']>='2025-01-01':raise ValueError('Final reserve is closed')
        if r['mode']!='midnight':continue
        p={k:r.get(k) for k in KNOWN_KEYS}
        p['cutoff']=_timestamp(p['cutoff']);p['end']=_timestamp(p['end'])
        if p['feature_source_latest'] is not None and _timestamp(p['feature_source_latest'])>p['cutoff']:
            raise ValueError('Future context in publication snapshot')
        out[p['session']]=p
    return out,dict(file='data/processed/market_math_examples_v8.json',sha256=hashlib.sha256(raw).hexdigest())


class GeometryCoverageGate:
    def __init__(self,method,columns=None,root=None,journals=None,publication_rows=None):
        if method not in METHODS:raise ValueError('Unknown frozen geometry gate')
        self.method=method
        self.columns=tuple(CONTEXT_COLUMNS if method=='geometry_compact' else (columns or CONTEXT_COLUMNS))
        if journals is None:
            self.sources,source_manifest=load_experts(str(root or ROOT))
            self.publications,snapshot_manifest=load_publications(str(root or ROOT))
            self.source_manifest=source_manifest+[snapshot_manifest]
        else:
            self.sources={wm:{n:_compact(rows) for n,rows in experts.items()} for wm,experts in journals.items()}
            self.publications={r['session']:{k:r.get(k) for k in KNOWN_KEYS} for r in publication_rows}
            for p in self.publications.values():
                if p['session']>='2025-01-01':raise ValueError('Final reserve is closed')
                p['cutoff']=_timestamp(p['cutoff']);p['end']=_timestamp(p['end'])
            self.source_manifest=[]
        self.library_sha256=hashlib.sha256(json.dumps(self.source_manifest,sort_keys=True).encode()).hexdigest()
        self.cache={};self.training_geometry={}

    def _geometry(self,publication,width_model):
        sid=publication['session'];cut=_timestamp(publication['cutoff'])
        anchor=publication['anchor'];scale=publication['atr'];observed=publication['observed']
        if anchor is None or scale is None or scale<=0 or observed is None:return [],np.empty((0,len(GEOMETRY_NAMES)))
        experts=self.sources[width_model];names=[];rows=[]
        for name,source in experts.items():
            r=source.get(sid)
            if r is None or r['hod_zone'] is None or r['lod_zone'] is None:continue
            if r['cutoff']!=cut or r['anchor']!=anchor or r['contract']!=publication.get('contract') or r['observed']!=observed:
                raise ValueError('Source forecast and publication snapshot mismatch')
            if r['training_latest_end'] is not None and _timestamp(r['training_latest_end'])>cut:
                raise ValueError('Source expert used future outcomes')
            cap=width(width_model,anchor)
            if r['width_cap']!=cap:raise ValueError('Source cap mismatch')
            for key in ['hod_zone','lod_zone']:
                lo,hi=r[key]
                if not(0<=hi-lo<=cap+1e-9 and lo*4==round(lo*4) and hi*4==round(hi*4)):
                    raise ValueError('Source cap/tick violation')
            if r['hod_zone'][0]<observed[0] or r['lod_zone'][1]>observed[1]:
                raise ValueError('Source prefix support violation')
            names.append(name);rows.append(r)
        if not rows:return [],np.empty((0,len(GEOMETRY_NAMES)))
        hz=np.asarray([r['hod_zone'] for r in rows],dtype=float)
        lz=np.asarray([r['lod_zone'] for r in rows],dtype=float)
        hc=hz.mean(axis=1);lc=lz.mean(axis=1)
        hmed=np.median(hc);lmed=np.median(lc)
        hiqr=np.subtract(*np.quantile(hc,[.75,.25]));liqr=np.subtract(*np.quantile(lc,[.75,.25]))
        hov=np.maximum(hz[:,None,0],hz[None,:,0])<=np.minimum(hz[:,None,1],hz[None,:,1])
        lov=np.maximum(lz[:,None,0],lz[None,:,0])<=np.minimum(lz[:,None,1],lz[None,:,1])
        geometry=[]
        for i,r in enumerate(rows):
            touchh=float(abs(hz[i,0]-observed[0])<1e-9)
            touchl=float(abs(lz[i,1]-observed[1])<1e-9)
            p=r['state_probabilities']
            known=p is not None and len(p)==4 and np.isfinite(p).all()
            probabilities=list(p) if known else [np.nan]*4
            geometry.append([
                (hz[i,0]-observed[0])/scale,(hz[i,1]-observed[0])/scale,
                (lz[i,0]-observed[1])/scale,(lz[i,1]-observed[1])/scale,
                (hc[i]-anchor)/scale,(lc[i]-anchor)/scale,
                (hz[i,1]-hz[i,0])/scale,(lz[i,1]-lz[i,0])/scale,
                touchh,touchl,touchh*touchl,*probabilities,float(known),
                (hc[i]-hmed)/scale,(lc[i]-lmed)/scale,hiqr/scale,liqr/scale,
                float(hov[i].mean()),float(lov[i].mean()),float((hov[i]&lov[i]).mean()),
                len(names)/len(experts),
            ])
        return names,np.asarray(geometry,dtype=float)

    def _design(self,publication,width_model,names,geometry):
        all_names=list(self.sources[width_model]);context=[publication['features'].get(k) for k in self.columns]
        identity=np.zeros((len(names),len(all_names)))
        for i,name in enumerate(names):identity[i,all_names.index(name)]=1.
        repeated=np.tile(np.asarray(context,dtype=float),(len(names),1))
        x=np.column_stack([repeated,geometry,identity])
        columns=[f'ctx_{i}' for i in range(len(self.columns))]+list(GEOMETRY_NAMES)+[f'expert_{i}' for i in range(len(all_names))]
        return pd.DataFrame(x,columns=columns)

    def _fit(self,width_model,cutoff):
        eligible=[p for _,p in sorted(self.publications.items()) if p['end']<=cutoff][-504:]
        xparts=[];labels=[];weights=[];used=[]
        for p in eligible:
            key=(width_model,p['session'])
            if key not in self.training_geometry:self.training_geometry[key]=self._geometry(p,width_model)
            names,geometry=self.training_geometry[key]
            if not names:continue
            xparts.append(self._design(p,width_model,names,geometry))
            for name in names:
                r=self.sources[width_model][name][p['session']]
                assert r['end']<=cutoff
                labels.append(joint_hit(r))  # only closed labels, never query truth
            weights.extend([1/len(names)]*len(names));used.append(p)
        if len(used)<60:return None
        x=pd.concat(xparts,ignore_index=True);y=np.asarray(labels,dtype=int);w=np.asarray(weights)
        cache=dict(cutoff=cutoff,month=used[-1]['session'][:7],latest_end=max(p['end'] for p in used),
            sessions=len(used),candidates=len(y),total_weight=float(w.sum()),model=None,
            constant=float((np.dot(y,w)+1)/(w.sum()+2)))
        if len(np.unique(y))>1:
            model=LGBMClassifier(objective='binary',n_estimators=120,learning_rate=.04,
                num_leaves=7,max_depth=3,min_child_samples=120,min_child_weight=.5,
                max_bin=63,reg_lambda=5.,reg_alpha=0.,colsample_bytree=.9,
                subsample=1.,subsample_freq=0,n_jobs=1,random_state=271828,
                deterministic=True,force_col_wise=True,verbosity=-1)
            model.fit(x,y,sample_weight=w)
            cache['model']=model
        return cache

    def forecast(self,history,current,width_model):
        if current['mode']!='midnight' or current['session']>='2025-01-01':raise ValueError('Only pre-2025 midnight research')
        cut=_timestamp(current['cutoff']);sid=current['session']
        if any(_timestamp(r['end'])>cut for r in history):raise ValueError('Future supplied history')
        names,geometry=self._geometry(current,width_model)
        if not names:
            return dict(hod_zone=None,lod_zone=None,width_cap=None,state_probabilities=None,
                predictive_rectangle_mass=None,metadata=dict(reason='no_available_source_expert',
                selected_expert=None,training_samples=0,training_latest_end=max((_timestamp(p['end']) for p in history),default=cut),
                model_fit_cutoff=cut,selector_latest_end=None,source_forecast_cutoff=None,
                calibration_samples=0,fallback=True))
        cache=self.cache.get(width_model)
        # Publication month, not last completed session's month, controls refits.
        if cache is None or cache.get('publication_month')!=sid[:7] or cache['cutoff']>cut:
            cache=self._fit(width_model,cut)
            if cache is not None:
                cache['publication_month']=sid[:7];self.cache[width_model]=cache
        fallback=cache is None
        if fallback:
            default=expert_key('EXP-20261125-013','leaf_forest__deviations') if width_model=='W1' else expert_key('EXP-20261124-009','007_base')
            selected=default if default in names else names[0];score=None
        else:
            x=self._design(current,width_model,names,geometry)
            scores=cache['model'].predict_proba(x)[:,1] if cache['model'] is not None else np.repeat(cache['constant'],len(names))
            winner=int(np.argmax(scores));selected=names[winner];score=float(scores[winner])
        chosen=self.sources[width_model][selected][sid]
        trained=[]
        if cache is not None:trained.append(cache['latest_end'])
        if chosen['training_latest_end'] is not None:trained.append(_timestamp(chosen['training_latest_end']))
        latest=max(trained,default=max((_timestamp(p['end']) for p in history),default=cut))
        assert latest<=cut
        metadata=dict(selected_expert=selected,selector=self.method,
            training_samples=0 if cache is None else cache['sessions'],
            training_candidate_rows=0 if cache is None else cache['candidates'],
            gate_training_total_weight=0. if cache is None else cache['total_weight'],
            training_latest_end=latest,selector_latest_end=None if cache is None else cache['latest_end'],
            model_fit_cutoff=cut,gate_fit_cutoff=None if cache is None else cache['cutoff'],
            source_forecast_cutoff=chosen['cutoff'],calibration_samples=0,fallback=fallback,
            gate_score=score,gate_score_is_calibrated_probability=False,
            expert_library_size=len(self.sources[width_model]),expert_library_sha256=self.library_sha256,
            gate_context_columns=len(self.columns),gate_geometry_columns=len(GEOMETRY_NAMES))
        return dict(hod_zone=list(chosen['hod_zone']),lod_zone=list(chosen['lod_zone']),
            width_cap=chosen['width_cap'],state_probabilities=None if chosen['state_probabilities'] is None else list(chosen['state_probabilities']),
            predictive_rectangle_mass=None,metadata=metadata)
