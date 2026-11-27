"""Causal scalar decisions and immutable cap2 state; no outcome arguments."""
from copy import deepcopy
import math


def available(p):return p is not None and math.isfinite(p) and 0<=p<=1


def decision(p_emit,q1,q2,stage,time,end):
    if time>end-3600:return False,'after_cutoff'
    if time==end-3600:return True,'terminal'
    if stage==2 and available(p_emit) and available(q2):return p_emit>=q2,'comparison2'
    if available(p_emit) and available(q1):return p_emit>=q1,'comparison1' if stage==1 else 'fallback1'
    return True,'fallback0'


def query(row,stage,end):
    return decision(row.get('p_emit'),row.get('probability') if stage==1 else row.get('q1_probability'),row.get('probability') if stage==2 else None,stage,row['emitted_at'],end)


class Policy:
    def __init__(self,end,stage=2):self.end=end;self.stage=stage;self.signals={};self.queries={};self.emission_modes={};self.last_time=-math.inf
    def step(self,row):
        time=row['emitted_at'];assert time>=self.last_time;self.last_time=time
        side=row['side'];assert side in ['H','L']
        if side in self.signals or time>self.end-3600:return
        assert abs(row['center']-row['current_close'])<=20+1e-8 and abs(row['center']/.25-round(row['center']/.25))<1e-8
        emit,mode=query(row,self.stage,self.end);self.queries[mode]=self.queries.get(mode,0)+1
        if emit:
            whitelist=['side','emitted_at','center','current_close','event','features','feature_reason','last_observed_extreme_available_at','p_emit','emit_metadata','q1_probability','q1_metadata','raw','probability','base_cutoff','base_latest_end','calibration_cutoff','calibration_latest_end']
            self.signals[side]={k:deepcopy(row[k]) for k in whitelist if k in row};self.signals[side]['decision_mode']=mode;self.emission_modes[mode]=self.emission_modes.get(mode,0)+1
        assert len(self.signals)<=2


def publish(day,stage=2):
    state=Policy(day['end'],stage)
    for row in day['candidates']:state.step(row)
    return state
