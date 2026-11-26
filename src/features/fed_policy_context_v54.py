"""Pure gated Fed context; no fetch, source parse, cache or model entrypoint."""
import math
import pandas as pd

from src.data.fed_policy_v54 import NY, PolicyEvent, resolve_policy, admissible_at

COLUMNS = ['fed_policy_available', 'fed_policy_target_upper_pct', 'fed_policy_change_age_days']
PROVENANCE = {'fed_policy_global_audit_passed', 'fed_policy_active_announcement_date',
 'fed_policy_active_version_event_date', 'fed_policy_last_change_date', 'fed_policy_available_at',
 'fed_policy_active_target_available_at', 'fed_policy_evidence_latest_event_date',
 'fed_policy_active_event_id', 'fed_policy_evidence_event_ids', 'fed_policy_active_source_url'}


def gate(passed):
    if passed is not True:raise ValueError('External global ALL-midnight Fed source verification pending')


def cutoff_guard(cutoff,session=None,midnight=True):
    cut=pd.Timestamp(cutoff)
    if pd.isna(cut) or cut.tzinfo is None:raise ValueError('Aware nonmissing cutoff required')
    local=cut.tz_convert(NY)
    if local.year>=2025 or (session is not None and str(session)>='2025-01-01'):
        raise ValueError('Final reserve remains closed')
    if midnight and (any((local.hour,local.minute,local.second,local.microsecond,local.nanosecond))
                     or (session is not None and session!=str(local.date()))):
        raise ValueError('Exact NY civil midnight/session required')
    return cut


def fed_features(cutoff,events,*,global_audit_passed=False):
    gate(global_audit_passed)
    cut=cutoff_guard(cutoff)
    resolved=resolve_policy(events,cut.to_pydatetime(),global_audit_passed=True)
    upper=float(resolved['target_upper_pct']);age=resolved['change_age_days']
    if not math.isfinite(upper) or upper<=0 or type(age) is not int or age<1:
        raise ValueError('Proven finite upper/rawpct and positive observed-change age required')
    values=dict(zip(COLUMNS,[1.,upper,float(age)]))
    metadata={'fed_policy_global_audit_passed':True,
      'fed_policy_active_announcement_date':str(resolved['initial_announcement_date']),
      'fed_policy_active_version_event_date':str(resolved['version_event_date']),
      'fed_policy_last_change_date':str(resolved['last_change_date']),
      'fed_policy_available_at':resolved['available_at'].isoformat(),
      'fed_policy_active_target_available_at':resolved['active_target_available_at'].isoformat(),
      'fed_policy_evidence_latest_event_date':str(resolved['evidence_latest_event_date'])}
    return values,metadata


def augment_rows(rows,events,*,global_audit_passed=False,event_ids=None,consumed=None):
    gate(global_audit_passed)  # Before even iterating or copying parent payloads.
    result=[]
    for original in rows:
        mode=original['mode'];session=original['session']
        if mode not in ('midnight','globex_open'):raise ValueError('Original two-mode parent required')
        cut=cutoff_guard(original['cutoff'],session,mode=='midnight')
        old_source=original.get('feature_source_latest')
        if old_source is not None:
            old_source=pd.Timestamp(old_source)
            if pd.isna(old_source) or old_source.tzinfo is None or old_source>cut:
                raise ValueError('Legacy source lineage invalid/future')
        if PROVENANCE.intersection(original) or set(COLUMNS).intersection(original['features']):
            raise ValueError('Fed augmentation cannot overwrite legacy fields/features')
        row=dict(original);row['features']=dict(original['features'])
        if mode=='globex_open':
            row['features'].update(dict(zip(COLUMNS,[0.,None,None])))
            row.update({k:None for k in sorted(PROVENANCE)})
            row['fed_policy_global_audit_passed']=True
            row['fed_policy_evidence_event_ids']=[]
        else:
            if consumed is not None:consumed.clear()
            values,metadata=fed_features(cut,events,global_audit_passed=True)
            row['features'].update(values);row.update(metadata)
            key=(metadata['fed_policy_active_announcement_date'],metadata['fed_policy_active_version_event_date'])
            if event_ids is not None:
                identity=event_ids[key]
                row['fed_policy_active_event_id']=identity['id']
                row['fed_policy_active_source_url']=identity['source_url']
                row['fed_policy_evidence_event_ids']=sorted(consumed or ())
                if identity['id'] not in row['fed_policy_evidence_event_ids']:
                    raise ValueError('Active source absent from selected evidence payloads')
            else:
                row.update(fed_policy_active_event_id=None,fed_policy_active_source_url=None,
                           fed_policy_evidence_event_ids=[])
            available=pd.Timestamp(metadata['fed_policy_available_at'])
            if old_source is not None:available=max(old_source,available)
            if available>cut:raise ValueError('Future Fed evidence availability')
            row['feature_source_latest']=available.isoformat()
        result.append(row)
    return result
