"""Causal contract selection and same-contract true ranges."""
import re
import math
import numpy as np
import pandas as pd

MONTHS={'H':3,'M':6,'U':9,'Z':12}


def expiry_key(symbol, as_of):
    match=re.fullmatch(r'NQ([HMUZ])(\d{1,2})',symbol)
    if not match:
        raise ValueError('Outright NQ contract required')
    digits=match[2]; year=pd.Timestamp(as_of).year
    modulus=10**len(digits)
    candidates=[y for y in range(year-2,year+8) if y%modulus==int(digits)]
    actual=min(candidates,key=lambda y:abs(y-year))
    return actual*12+MONTHS[match[1]]


def choose_contract(prior_session, as_of, previous=None):
    """Only prior completed-session volume; no reversal to older expiries."""
    if prior_session.empty:
        return previous
    volume=prior_session.groupby('contract').volume.sum().sort_values(ascending=False,kind='stable')
    previous_key=expiry_key(previous,as_of) if previous else None
    for candidate in volume.index:
        key=expiry_key(candidate,as_of)
        # Disallow expired months, with a pre-registered third-Friday guard.
        year=(key-1)//12; month=key-year*12
        third_friday=pd.date_range(f'{year}-{month:02d}-01',periods=31,freq='D')
        third_friday=third_friday[(third_friday.month==month)&(third_friday.dayofweek==4)][2]
        if pd.Timestamp(as_of).date()>=third_friday.date():
            continue
        if previous_key is None or key>=previous_key:
            return str(candidate)
    return previous


def same_contract_tr(high, low, previous_close):
    if previous_close is None or not math.isfinite(previous_close):
        return np.nan
    return max(high-low,abs(high-previous_close),abs(low-previous_close))


class WilderState:
    """Update at session close, retain state across rolls with corrected TR.

    Missing daily TR resets warmup by default; a roll alone does not.
    Optional max_missing creates an explicitly stale valid-observation proxy,
    distinct from exact daily ATR. No missing TR is imputed.
    """
    def __init__(self,period=14,max_missing=0):
        self.period=period; self.seed=[]; self.value=None
        self.max_missing=max_missing; self.missing_age=0

    def update(self,tr):
        if not math.isfinite(tr) or tr<0:
            self.missing_age+=1
            if self.missing_age>self.max_missing:
                self.seed=[]; self.value=None
        elif self.value is None:
            self.missing_age=0
            self.seed.append(float(tr))
            if len(self.seed)==self.period:
                self.value=float(np.mean(self.seed))
        else:
            self.missing_age=0
            self.value=(self.value*(self.period-1)+tr)/self.period
        return self.value
