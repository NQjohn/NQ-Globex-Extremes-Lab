"""Causal calibration of archived forecasts from already closed forecast errors."""
from dataclasses import dataclass
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
from src.models.indicator_research import impute,median_values
from src.models.extension_distributions import tree_model,states
from src.models.smooth_rectangle_v12 import SmoothRectangle
from src.prediction.zones import width

ROOT=Path(__file__).resolve().parents[2]
REFERENCES={'W1':('EXP-20261125-022','smooth_scott__deviations'),
            'W2':('EXP-20261125-027','smooth_scott__native_compact')}
CONTEXT=('log_atr_price','observed_high','observed_low','path_range','path_position',
         'path_rv','return_360','log_vxn')


def stamp(v):
    t=pd.Timestamp(v)
    if t.tzinfo is None:raise ValueError('Aware timestamps required')
    return t


@dataclass(frozen=True)
class SourceForecast:
    known:dict
    end:pd.Timestamp
    _truth:tuple

    def closed_truth(self,cutoff):
        if self.end>cutoff:raise ValueError('Unclosed source outcome')
        return self._truth


def compact(rows):
    result={}
    fields=['session','cutoff','contract','anchor','atr','observed','hod_zone','lod_zone',
            'width_cap','state_probabilities','training_latest_end','training_samples','model_fit_cutoff','predictive_rectangle_mass']
    for r in rows:
        if r['mode']!='midnight' or r['session']>='2025-01-01':raise ValueError('Final reserve or wrong mode')
        if r['session'] in result:raise ValueError('Duplicate source')
        k={s:r.get(s) for s in fields};k['cutoff']=stamp(k['cutoff']);end=stamp(r['end'])
        if k['cutoff']>=pd.Timestamp('2025-01-01T00:00Z') or end<=k['cutoff']:raise ValueError('Invalid chronology')
        for name in ['training_latest_end','model_fit_cutoff']:
            if k[name] is not None:
                k[name]=stamp(k[name])
                if k[name]>k['cutoff']:raise ValueError('Future source fit')
        result[r['session']]=SourceForecast(k,end,(r.get('hod'),r.get('lod')))
    return result


class SnapshotSampler:
    def samples(self,*args):return self.payload


class ForecastResidualCalibration:
    def __init__(self,kind,columns=None,root=None,journals=None,contexts=None):
        if kind not in ('uniform','conditional'):raise ValueError('Unknown frozen calibration')
        self.kind=kind;self.source_manifest=[];self.cache={};self.last_cut={}
        root=Path(root or ROOT)
        if journals is None:
            journals={}
            for wm,(exp,model) in REFERENCES.items():
                p=f'data/processed/{exp}_midnight_{model}_{wm}_journal.json';raw=(root/p).read_bytes()
                origin=f'data/manifests/{exp}.json';original=(root/origin).read_bytes();om=json.loads(original)
                expected=next(v['sha256'] for v in om['journals'] if v['file'].replace('\\','/')==p)
                digest=hashlib.sha256(raw).hexdigest()
                if digest!=expected:raise ValueError('Immutable forecast source changed')
                journals[wm]=json.loads(raw);self.source_manifest.append(dict(file=p,sha256=digest,
                    origin_manifest=origin,origin_manifest_sha256=hashlib.sha256(original).hexdigest()))
            p='data/processed/market_math_examples_v8.json';raw=(root/p).read_bytes()
            origin='data/manifests/market_math_features_v8.json';original=(root/origin).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=json.loads(original)['output_sha256']:raise ValueError('Immutable context changed')
            data=json.loads(raw)
            if any(r['session']>='2025-01-01' for r in data):raise ValueError('Final reserve context')
            contexts={r['session']:r['features'] for r in data if r['mode']=='midnight'}
            self.source_manifest.append(dict(file=p,sha256=hashlib.sha256(raw).hexdigest(),
                origin_manifest=origin,origin_manifest_sha256=hashlib.sha256(original).hexdigest()))
        self.sources={wm:compact(rows) for wm,rows in journals.items()};self.contexts=contexts or {}
        self.library_sha256=hashlib.sha256(json.dumps(self.source_manifest,sort_keys=True).encode()).hexdigest()
        self.placers={wm:SmoothRectangle([],'scott') for wm in self.sources}
        for placer in self.placers.values():placer.model=SnapshotSampler()

    @staticmethod
    def center(k):return np.array([np.mean(k['hod_zone']),np.mean(k['lod_zone'])],dtype=float)

    def vector(self,k,features):
        c=self.center(k);h,l=k['observed'];a=k['atr']
        return [features.get(s) for s in CONTEXT]+[(c[0]-h)/a,(l-c[1])/a,k['width_cap']/a,k.get('predictive_rectangle_mass')]

    def forecast(self,history,current,width_model):
        if current['mode']!='midnight' or current['session']>='2025-01-01':raise ValueError('Final reserve or wrong mode')
        cut=stamp(current['cutoff']);sid=current['session']
        if width_model not in self.sources:raise ValueError('Unknown cap')
        if any(stamp(r['end'])>cut for r in history):raise ValueError('Future training history')
        if current.get('feature_source_latest') is not None and stamp(current['feature_source_latest'])>cut:raise ValueError('Future features')
        if self.last_cut.get(width_model,cut)>cut:raise ValueError('Backward query')
        self.last_cut[width_model]=cut
        source=self.sources[width_model].get(sid)
        if source is None:raise ValueError('Source publication missing')
        k=source.known;cap=width(width_model,current['anchor'])
        for key in ['cutoff','contract','anchor','atr','observed']:
            if k[key]!=(cut if key=='cutoff' else current.get(key)):raise ValueError('Source snapshot mismatch')
        if k['hod_zone'] is None or k['lod_zone'] is None:
            return dict(hod_zone=None,lod_zone=None,width_cap=None,reason='source_forecast_unavailable',metadata={})
        if k['width_cap']!=cap:raise ValueError('Source cap mismatch')
        for key in ['hod_zone','lod_zone']:
            lo,hi=k[key]
            if not (0<=hi-lo<=cap+1e-9 and lo*4==round(lo*4) and hi*4==round(hi*4)):raise ValueError('Invalid source zone')
        if k['hod_zone'][0]<current['observed'][0] or k['lod_zone'][1]>current['observed'][1]:raise ValueError('Source prefix violation')
        # Current truth is never requested: only closed source records may enter.
        past=[]
        for r in sorted(self.sources[width_model].values(),key=lambda r:r.known['session']):
            if r.end>cut:continue
            p=r.known
            h,l=r.closed_truth(cut)
            if h is None or l is None or p['hod_zone'] is None or p['lod_zone'] is None:continue
            past.append((r,(np.array([h,l])-self.center(p))/p['atr']))
        past=past[-252:]
        base_meta=dict(source_forecast_cutoff=k['cutoff'],source_training_latest_end=k['training_latest_end'],
            source_training_samples=k['training_samples'],
            source_residual_reference='/'.join(REFERENCES[width_model]),expert_library_sha256=self.library_sha256,
            residual_method=self.kind,residual_closed_candidates=len(past))
        if len(past)<60:
            return dict(hod_zone=tuple(k['hod_zone']),lod_zone=tuple(k['lod_zone']),width_cap=cap,
                state_probabilities=k['state_probabilities'],predictive_rectangle_mass=k['predictive_rectangle_mass'],
                metadata={**base_meta,'fallback':True,'training_samples':0,'calibration_samples':0,
                    'training_latest_end':k['training_latest_end'],'model_fit_cutoff':k['model_fit_cutoff'] or cut,
                    'residual_calibration_samples':0,'residual_fit_cutoff':None,'residual_calibration_latest_end':None})
        cache=self.cache.get(width_model)
        if cache is None or cache['month']!=sid[:7]:
            raw=np.asarray([self.vector(r.known,self.contexts.get(r.known['session'],{})) for r,y in past],dtype=float)
            median=median_values(raw);x=impute(raw,median);y=np.asarray([y for r,y in past])
            forest=None;leaves=None
            if self.kind=='conditional' and len(past)>=180:
                forest=tree_model().fit(x,y);leaves=forest.apply(x)
            cache=dict(month=sid[:7],cutoff=cut,latest_end=max(r.end for r,y in past),median=median,
                y=y,forest=forest,leaves=leaves,n=len(past));self.cache[width_model]=cache
        if cache['cutoff']>cut:raise ValueError('Future residual fit')
        w=np.ones(cache['n'])/cache['n']
        if cache['forest'] is not None:
            q=impute(np.asarray([self.vector(k,current['features'])],dtype=float),cache['median'])
            match=cache['leaves']==cache['forest'].apply(q)[0];size=match.sum(axis=0)
            if (size<=0).any():raise ValueError('Empty calibration leaf')
            w=(match/size).mean(axis=1);w/=w.sum()
        prices=self.center(k)+cache['y']*current['atr'];h,l=current['observed']
        y=np.column_stack([np.maximum(prices[:,0]-h,0),np.maximum(l-prices[:,1],0)])/current['atr']
        ends=[cache['latest_end']]+([k['training_latest_end']] if k['training_latest_end'] is not None else [])
        fits=[cache['cutoff'],k['model_fit_cutoff'] or cut]
        meta={**base_meta,'fallback':False,'training_samples':cache['n'],'calibration_samples':cache['n'],
            'training_latest_end':max(ends),'model_fit_cutoff':max(fits),'residual_fit_cutoff':cache['cutoff'],
            'residual_calibration_latest_end':cache['latest_end'],'residual_calibration_samples':cache['n'],
            'residual_calibration_mode':'forest' if cache['forest'] is not None else 'uniform'}
        placer=self.placers[width_model];placer.model.payload=(y,w,np.bincount(states(y),weights=w,minlength=4),meta)
        return placer.forecast(history,current,width_model)
