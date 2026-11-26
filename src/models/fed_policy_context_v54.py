"""Fixed matched Fed controls around intact original022 Scott machinery."""
import math
from copy import deepcopy
from datetime import date
import hashlib
import pickle
import re

import pandas as pd

from src.data.fed_policy_v54 import NY,admissible_at
from src.features.fed_policy_context_v54 import COLUMNS
from src.models.smooth_rectangle_v12 import SmoothRectangle

CONTROL_MASS_ABS_TOLERANCE=1e-12


def stamp(value,name):
    result=pd.Timestamp(value)
    if pd.isna(result) or result.tzinfo is None:raise ValueError('Aware nonmissing '+name+' required')
    return result


def civil_day(value,name):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):raise ValueError('Canonical '+name+' required')
    return date.fromisoformat(value)


def check_fed(row):
    cut=stamp(row['cutoff'],'cutoff');local=cut.tz_convert(NY)
    if str(row['session'])>='2025-01-01' or local.year>=2025:raise ValueError('Final reserve remains closed')
    if (row['mode']!='midnight' or str(local.date())!=row['session']
            or any((local.hour,local.minute,local.second,local.microsecond,local.nanosecond))):
        raise ValueError('Exact NY midnight/session required')
    if row.get('fed_policy_global_audit_passed') is not True:raise ValueError('External global Fed source proof required')
    f=row['features'];flag,upper,age=(f.get(k) for k in COLUMNS)
    if type(flag) not in (int,float) or flag!=1.:
        raise ValueError('Every admitted required midnight must have known policy; no availability mask')
    if (type(upper) not in (int,float) or not math.isfinite(upper) or upper<=0
            or type(age) not in (int,float) or not math.isfinite(age) or age<1 or age!=int(age)):
        raise ValueError('Finite raw upper percentage and positive civil change age required')
    announced=civil_day(row['fed_policy_active_announcement_date'],'announcement day')
    version=civil_day(row['fed_policy_active_version_event_date'],'version day')
    changed=civil_day(row['fed_policy_last_change_date'],'pair-change day')
    evidence=civil_day(row['fed_policy_evidence_latest_event_date'],'evidence day')
    if (not date(2016,1,1)<=announced<=date(2024,12,31)
            or not date(2016,1,1)<=changed<=announced<=version<=evidence):
        raise ValueError('Inconsistent announced/change/version/evidence chronology')
    available=stamp(row['fed_policy_available_at'],'all-evidence availability')
    active_available=stamp(row['fed_policy_active_target_available_at'],'active availability')
    if available!=admissible_at(evidence) or active_available!=admissible_at(version) or available>cut:
        raise ValueError('Future or backdated source evidence')
    if age!=(local.date()-changed).days:raise ValueError('Age must use actual announced pair-change day')
    latest=stamp(row['feature_source_latest'],'complete feature lineage')
    if not available<=latest<=cut:raise ValueError('Complete Fed evidence absent from source lineage')
    active=row['fed_policy_active_event_id'];ids=row['fed_policy_evidence_event_ids']
    if (not isinstance(ids,list) or not ids or any(not isinstance(v,str) for v in ids)
            or len(set(ids))!=len(ids) or active not in ids
            or active not in ('HTML:'+str(announced),'PDF:'+str(announced))):
        raise ValueError('Active and selected evidence identities required')
    for identifier in ids:
        match=re.fullmatch(r'(HTML|PDF):(\d{4}-\d{2}-\d{2})',identifier)
        if match is None:raise ValueError('Canonical selected evidence ID required')
        initial=civil_day(match[2],'selected evidence announcement')
        if not date(2016,1,1)<=initial<=announced:raise ValueError('Selected evidence announcement outside admitted history')
        if match[1]=='PDF' and initial not in (date(2018,1,31),date(2019,10,11)):
            raise ValueError('Unobserved PDF evidence family')
    url=row['fed_policy_active_source_url'];digits=announced.strftime('%Y%m%d')
    expected=('https://www.federalreserve.gov/newsevents/pressreleases/monetary'+digits+'a.htm'
              if active.startswith('HTML:') else
              'https://www.federalreserve.gov/monetarypolicy/files/monetary'+digits+'a1.pdf')
    if url!=expected or (active.startswith('PDF:') and announced not in (date(2018,1,31),date(2019,10,11))):
        raise ValueError('Active source identity inconsistent with announcement')
    return cut


class FedPolicyContextRectangle(SmoothRectangle):
    def __init__(self,columns,kind):
        if kind not in ('baseline','blank','quality','values'):raise ValueError('Unknown fixed Fed control')
        if any(list(columns).count(c)!=1 for c in COLUMNS):raise ValueError('Exactly3 declared Fed columns required')
        selected=[c for c in columns if c not in COLUMNS] if kind=='baseline' else list(columns)
        super().__init__(selected,'scott')
        self.kind=kind
        self.raw_columns=tuple(columns)
        self.publication_inputs={}
        self.forecast_cache={}

    def identity(self,history,current):
        # Strip current outcomes/quality flags BEFORE serialization. Never copy
        # or pickle the full current row, even if those objects look harmless.
        causal=('session','cutoff','mode','anchor','atr','observed','feature_source_latest',
          'fed_policy_global_audit_passed','fed_policy_active_announcement_date',
          'fed_policy_active_version_event_date','fed_policy_last_change_date','fed_policy_available_at',
          'fed_policy_active_target_available_at','fed_policy_evidence_latest_event_date',
          'fed_policy_active_event_id','fed_policy_evidence_event_ids','fed_policy_active_source_url')
        def selected(row,closed=False):
            result={k:row[k] for k in causal}
            result['features']={k:row['features'].get(k) for k in self.raw_columns}
            if closed:result.update(end=row['end'],hod=row['hod'],lod=row['lod'])
            return result
        payload=([selected(row,True) for row in history],selected(current))
        return hashlib.sha256(pickle.dumps(payload,protocol=5)).hexdigest()

    def mask(self,row):
        f=dict(row['features'])
        if self.kind=='baseline':
            for c in COLUMNS:f.pop(c,None)
        elif self.kind=='blank':
            f.update(dict(zip(COLUMNS,[0.,0.,0.])))
        elif self.kind=='quality':
            f[COLUMNS[1]]=f[COLUMNS[2]]=0.
        return {**row,'features':f}

    def forecast(self,history,current,width_model):
        if width_model not in ('W1','W2'):raise ValueError('Frozen W1/W2 caps only')
        cut=check_fed(current)
        if not 60<=len(history)<=504:raise ValueError('Original504 window/min60 required')
        keys=[]
        for row in history:
            own_cut=stamp(row['cutoff'],'history cutoff');end=stamp(row['end'],'closed history end')
            if end<=own_cut or end>cut or own_cut>=cut or row['session']>=current['session']:
                raise ValueError('Training targets must be closed at current cutoff')
            check_fed(row)
            keys.append((row['session'],own_cut))
        if len(set(keys))!=len(keys) or keys!=sorted(keys):raise ValueError('Unique chronological closed support required')
        publication=(current['session'],cut.tz_convert('UTC').isoformat())
        identity=self.identity(history,current)
        if publication in self.publication_inputs and self.publication_inputs[publication]!=identity:
            raise ValueError('Immutable publication input identity changed')
        cap_key=(*publication,width_model)
        if cap_key in self.forecast_cache:return deepcopy(self.forecast_cache[cap_key])
        result=super().forecast([self.mask(r) for r in history],self.mask(current),width_model)
        result={**result,'metadata':{**result['metadata'],'fed_policy_context_mode':self.kind,
            'fed_policy_evidence_level':'conditional_R1_dated_documentary',
            'fed_policy_visual_verification':'PENDING','fed_policy_historical_receipts_certified':False,
            'control_mass_abs_tolerance':CONTROL_MASS_ABS_TOLERANCE}}
        # Detach the original renderer's mutable probability array and metadata
        # before any caller sees the result; both caps retain original support.
        self.publication_inputs[publication]=identity
        self.forecast_cache[cap_key]=deepcopy(result)
        return deepcopy(self.forecast_cache[cap_key])
