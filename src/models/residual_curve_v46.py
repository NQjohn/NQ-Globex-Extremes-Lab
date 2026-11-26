"""Frozen031 residual conditioning with matched observed-curve context controls."""
import hashlib
import json
from pathlib import Path
import pandas as pd
from src.models.forecast_residual_v23 import ForecastResidualCalibration, ROOT, stamp
from src.models.next_curve_v45 import FIELDS, VALUES, check_curve_context


def curve_mask(features,kind):
    """Return seven values without mutating or changing their missingness."""
    if kind=='blank':return [None]*len(FIELDS)
    return [0. if kind=='quality' and key in VALUES and features.get(key) is not None
            else features.get(key) for key in FIELDS]


class ResidualCurveCalibration(ForecastResidualCalibration):
    def __init__(self,kind,columns=None,root=None,journals=None,contexts=None,curve_rows=None):
        if kind not in ('baseline','blank','quality','values'):raise ValueError('Unknown residual curve context')
        super().__init__('conditional',columns=columns,root=root,journals=journals,contexts=contexts)
        self.curve_kind=kind;self.curve_rows={}
        if kind=='baseline':return
        if curve_rows is None:
            root=Path(root or ROOT);origin='data/manifests/next_curve_features_v45.json'
            manifest_bytes=(root/origin).read_bytes();manifest=json.loads(manifest_bytes)
            filename=manifest['output'];raw=(root/filename).read_bytes()
            digest=hashlib.sha256(raw).hexdigest()
            if digest!=manifest['output_sha256']:raise ValueError('Immutable next-curve context changed')
            curve_rows=json.loads(raw)
            self.source_manifest.append(dict(file=filename,sha256=digest,origin_manifest=origin,
                origin_manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest()))
        # Index headers only. Do not inspect future numerical context or outcomes.
        for row in curve_rows:
            if row['mode']!='midnight':continue
            sid=row['session']
            if sid>='2025-01-01':raise ValueError('Final reserve curve context')
            if sid in self.curve_rows:raise ValueError('Duplicate curve session')
            self.curve_rows[sid]=row
        self.library_sha256=hashlib.sha256(json.dumps(self.source_manifest,sort_keys=True).encode()).hexdigest()

    def checked_curve_context(self,k):
        """Join only a context requested for publication or closed residual fit."""
        sid=k['session'];row=self.curve_rows.get(sid)
        if row is None:raise ValueError('Missing source curve snapshot')
        for wm,sources in self.sources.items():
            source=sources.get(sid)
            if source is None:raise ValueError('Missing paired source snapshot')
            for field in ['session','cutoff','contract','anchor','atr','observed']:
                a=row.get(field);b=source.known.get(field)
                if field=='cutoff':a=stamp(a)
                if a!=b:raise ValueError('Historical curve source snapshot mismatch: '+field)
            if stamp(row['end'])!=source.end:raise ValueError('Historical curve source snapshot mismatch: end')
        check_curve_context(row)
        return row['features']

    def vector(self,k,features):
        original=super().vector(k,features)
        if self.curve_kind=='baseline':return original
        return original+curve_mask(self.checked_curve_context(k),self.curve_kind)

    def forecast(self,history,current,width_model):
        if self.curve_kind!='baseline':
            # Guard current context too, including warmup paths where no vector is used.
            source=self.sources.get(width_model,{}).get(current['session'])
            if source is not None:
                self.checked_curve_context(source.known)
                check_curve_context(current)
                if any(current['features'].get(key)!=self.curve_rows[current['session']]['features'].get(key) for key in FIELDS):
                    raise ValueError('Current curve snapshot mismatch')
        result=super().forecast(history,current,width_model)
        return {**result,'metadata':{**result.get('metadata',{}),
            'residual_curve_mode':self.curve_kind,'residual_curve_raw_dimensions':12 if self.curve_kind=='baseline' else 19,
            'residual_curve_assumed_delay_seconds':60,'residual_curve_receipts_certified':False,
            'residual_curve_security_master_certified':False}}
