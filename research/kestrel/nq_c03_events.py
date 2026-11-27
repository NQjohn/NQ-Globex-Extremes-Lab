"""Causal closed-bar sweep/reclaim ledger; no final-extreme inputs."""
from collections import deque
import numpy as np

UNKNOWN=-1

def tri_or(values):
    return 1 if 1 in values else UNKNOWN if UNKNOWN in values else 0

def window_status(values,truncated=False):
    return 1 if np.any(np.asarray(values)==1) else UNKNOWN if truncated or not len(values) or np.any(np.asarray(values)==UNKNOWN) else 0

def qualifying_event(confirmations):
    """Only qualifying C events compete; H1 cannot hide a true H4."""
    valid=[r for r in confirmations if r['B_sweep']==1]
    return min(valid,key=lambda r:r['horizon']) if valid else None

class EventBook:
    def __init__(self,midnight,scale=None):
        self.midnight=midnight;self.scale=scale;self.open00=None;self.prev=None;self.previous_t=None;self.pending={};self.events=[]
        self.eligibility={(h,s):deque(maxlen=3) for h in [1,4] for s in ['L','H']};self.runs={'L':0,'H':0}

    def cancel(self,at,reason):
        for r in self.pending.values():r.update(status='censored',resolved_at=at,censor_reason=reason)
        self.pending={}

    def step(self,t,bar,refs):
        end=t+300;valid=bar is not None
        contiguous=self.previous_t is not None and self.previous_t+300==t and self.prev is not None
        if not valid or not contiguous:
            self.cancel(end,'missing_bar' if not valid else 'gap_or_boundary')
            for q in self.eligibility.values():q.clear()
            self.runs={'L':0,'H':0}
        for ref in refs.values():
            if ref is not None and ref['available_at']>t:raise ValueError('Unclosed reference')
        confirmed={s:[] for s in ['L','H']};astate={s:{} for s in ['L','H']};cstate={s:{} for s in ['L','H']};created=[]
        known_open=valid and self.open00 is not None and self.open00[1]<=t
        for horizon in [1,4]:
            ref=refs.get(horizon)
            for side in ['L','H']:
                key=(horizon,side);eligible=bool(valid and contiguous and ref is not None)
                self.eligibility[key].append(eligible);observable=len(self.eligibility[key])==3 and all(self.eligibility[key]);event=None
                pending=self.pending.get(key)
                if pending is not None:
                    pending['running_extreme']=float(min(pending['running_extreme'],bar[2]) if side=='L' else max(pending['running_extreme'],bar[1]))
                    reclaimed=bar[3]>pending['reference'] if side=='L' else bar[3]<pending['reference']
                    if reclaimed:
                        event=pending;event.update(status='confirmed',resolved_at=end,available_at=end,confirmation_close=float(bar[3]),delay_seconds=end-event['sweep_start']);self.pending.pop(key)
                    elif end>=pending['deadline']:pending.update(status='expired',resolved_at=end);self.pending.pop(key)
                elif eligible:
                    level=ref['low'] if side=='L' else ref['high'];wick=float(bar[2] if side=='L' else bar[1])
                    breach=(self.prev>=level and wick<=level-.25) if side=='L' else (self.prev<=level and wick>=level+.25)
                    if breach:
                        b=UNKNOWN if not known_open else int(wick<=self.open00[0]-.25 if side=='L' else wick>=self.open00[0]+.25)
                        depth=level-wick if side=='L' else wick-level
                        r=dict(id=len(self.events),horizon=horizon,side=side,reference=float(level),reference_bucket=ref['bucket'],reference_available_at=ref['available_at'],sweep_start=t,sweep_available_at=end,deadline=t+900,wick=wick,B_sweep=b,depth_points=float(depth),depth_D20=float(depth/self.scale) if self.scale is not None and np.isfinite(self.scale) and self.scale>0 else None,open_displacement=float(wick-self.open00[0]) if known_open else None,minutes_since_open00_available=(t-self.open00[1])/60 if known_open else None,prior_consecutive_side_closes=self.runs[side],status='pending',resolved_at=None,available_at=None,confirmation_close=None,dual_sweep_bar=False)
                        self.events.append(r);created.append(r);self.pending[key]=r
                        r['running_extreme']=wick
                        reclaimed=bar[3]>level if side=='L' else bar[3]<level
                        if reclaimed:
                            event=r;r.update(status='confirmed',resolved_at=end,available_at=end,confirmation_close=float(bar[3]),delay_seconds=300);self.pending.pop(key)
                astate[side][horizon]=1 if event is not None else 0 if observable else UNKNOWN
                cstate[side][horizon]=event['B_sweep'] if event is not None else 0 if observable else UNKNOWN
                if event is not None:confirmed[side].append(event)
        if len({r['side'] for r in created})==2:
            for r in created:r['dual_sweep_bar']=True
        rows=[]
        for side in ['L','H']:
            bbar=UNKNOWN if not known_open else int(bar[2]<=self.open00[0]-.25 if side=='L' else bar[1]>=self.open00[0]+.25)
            selected=qualifying_event(confirmed[side]);rows.append(dict(t=end,side=side,A1=astate[side][1],A4=astate[side][4],B_bar=bbar,C1=cstate[side][1],C4=cstate[side][4],C=tri_or(list(cstate[side].values())),event_id=selected['id'] if selected else -1,bar_observed=valid,contiguous=contiguous))
        if valid and t==self.midnight:self.open00=(float(bar[0]),end)
        if valid:
            if known_open:
                for side in ['L','H']:
                    beyond=bar[3]<self.open00[0] if side=='L' else bar[3]>self.open00[0];self.runs[side]=self.runs[side]+1 if beyond else 0
            self.prev=float(bar[3]);self.previous_t=t
        else:self.prev=None;self.previous_t=None
        return rows

def matched_days(case_day,case_basic,candidates):
    """Candidates are metadata/ordinary-label records; never inspect C values."""
    import datetime
    date=datetime.date.fromisoformat(case_day);eligible=[]
    for r in candidates:
        d=datetime.date.fromisoformat(r['day'])
        if d!=date and r['day'][:7]==case_day[:7] and d.weekday()==date.weekday() and r['clock_exists'] and r['outcome_known'] and r['ordinary'] and r['basic']==case_basic:eligible.append(r['day'])
    before=[d for d in eligible if d<case_day];after=[d for d in eligible if d>case_day]
    return ([max(before)] if before else [])+([min(after)] if after else [])
