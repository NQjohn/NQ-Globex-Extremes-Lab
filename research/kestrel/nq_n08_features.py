"""Only target-session weekday information; no publication-date substitution."""
from datetime import date
import numpy as np
from . import nq_n04

KINDS=['blank13','weekday13']

def weekday_coordinates(day):
    d=date.fromisoformat(day).weekday()
    return np.array([np.sin(2*np.pi*d/7),np.cos(2*np.pi*d/7)])

def augmented(c,kind):
    assert kind in KINDS
    if c['features'] is None:return None
    base=np.asarray(c['features'],float);assert base.shape==(11,)
    extra=np.zeros(2) if kind=='blank13' else weekday_coordinates(c['day'])
    result=np.r_[base,extra];np.testing.assert_array_equal(result[:11],base)
    return result

def predict_raw(history,current,kind):
    assert all(r['end']<current['pub'] for r in history),'Future/unclosed training label'
    x=augmented(current,kind)
    if x is None or len(history)<60:return None
    return nq_n04.nonlinear(history[-252:],x)
