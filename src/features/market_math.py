"""Past-only market-math factors. None is evidence of institutional intent."""
from __future__ import annotations

import numpy as np
import pandas as pd
from numba import njit
from scipy.optimize import minimize
from scipy.special import ndtr

VOL_COLUMNS = ['sigma20','mad20','ewma94','parkinson20','rv1','rv5','rv20',
               'semi_up20','semi_down20','gjr_sigma','har_range','stable_tail_alpha',
               'vol_history_age','vxn_rv_ratio']
DEV_COLUMNS = ['session_open_z','session_vwap_z','session_vwap_sd','weekly_vwap_z',
               'weekly_vwap_sd','closed_return_z','leg_sigma','reflection_high_tail',
               'reflection_low_tail'] + [f'leg_projection_{x}' for x in ['2','2_5','4']]
CLOCK_COLUMNS = ['clock_remaining_share','clock_prefix_ratio','clock_00_share',
                 'clock_30_share','clock_last_hour_share','clock_expected_sigma']
CAL_COLUMNS = ['is_monday','month_start3','month_end3','quarter_expiry_week',
               'month_day_sin','month_day_cos','days_to_third_friday'] + [
                   f'macro_{k}' for k in ['CPI','NFP','PPI','FOMC','bls_known','fomc_known']]


@njit(cache=True)
def gjr_recursion(r, theta, initial):
    omega, alpha, gamma, beta = theta
    h = initial
    loss = 0.
    for e in r:
        h = max(h, 1e-10)
        loss += np.log(h) + e * e / h
        h = omega + (alpha + gamma * (e < 0)) * e * e + beta * h
    return loss / len(r), h


def fit_gjr(returns):
    """Zero-mean GJR(1,1,1), Gaussian QMLE; normalized units, no roll gaps."""
    r = np.asarray(returns, dtype=float)
    if len(r) < 80 or not np.isfinite(r).all():
        return None
    variance = float(np.mean(r * r))
    if variance <= 1e-14:
        return None
    x = r / np.sqrt(variance)
    result = minimize(lambda t: gjr_recursion(x, t, 1.)[0], [.02,.05,.08,.89],
        method='SLSQP', bounds=[(1e-6,2.),(0.,.8),(0.,.8),(0.,.999)],
        constraints={'type':'ineq','fun':lambda t: .999-t[1]-.5*t[2]-t[3]},
        options={'maxiter':100,'ftol':1e-8})
    if not result.success or result.x[1] + result.x[2]/2 + result.x[3] >= 1:
        return None
    return result.x, variance


def daily_vol_features(past, cutoff, anchor, atr, gjr=None):
    """past rows must be certified closed daily observations, already time sorted."""
    f = dict.fromkeys(VOL_COLUMNS, np.nan)
    p = [r for r in past if pd.Timestamp(r['end']) <= cutoff][-504:]
    if len(p) < 20 or not anchor or not atr:
        return f
    r = np.asarray([v['return'] for v in p]); last = r[-20:]
    scale = anchor / atr
    mad = np.median(np.abs(last-np.median(last))) * 1.4826022185
    ew = float(np.mean(r[:min(20,len(r))]**2))
    for value in r:
        ew = .94*ew + .06*value**2
    rv = np.asarray([v['rv'] for v in p])
    f.update(sigma20=float(np.std(last,ddof=1))*scale,mad20=float(mad)*scale,
        ewma94=np.sqrt(ew)*scale,
        parkinson20=np.sqrt(np.mean([v['parkinson'] for v in p[-20:]]))*scale,
        rv1=np.sqrt(rv[-1])*scale,rv5=np.sqrt(rv[-5:].mean())*scale,
        rv20=np.sqrt(rv[-20:].mean())*scale,
        semi_up20=np.sqrt(np.mean([v['rv_up'] for v in p[-20:]]))*scale,
        semi_down20=np.sqrt(np.mean([v['rv_down'] for v in p[-20:]]))*scale,
        vol_history_age=(cutoff-pd.Timestamp(p[-1]['end'])).total_seconds()/86400)
    # Tail-index diagnostic from empirical characteristic-function decay.
    # This is NOT an alpha-stable MLE or a finite-variance stable distribution.
    z = r[-252:]
    med = np.median(z); robust = np.median(np.abs(z-med))*1.4826022185
    if len(z)>=80 and robust>1e-10:
        z=(z-med)/robust
        q=np.abs(np.mean(np.exp(1j*np.outer([.25,.5],z)),axis=1))
        if np.all((q>1e-8)&(q<1-1e-8)):
            f['stable_tail_alpha']=float(np.clip(np.log(np.log(q[1])/np.log(q[0]))/np.log(2),.5,2))
    # HAR-RANGE log model fitted only on prior sessions: lag 1 / 5 / 22.
    ranges=np.asarray([v['log_range'] for v in p])
    if len(ranges)>=80:
        lr=np.log(np.maximum(ranges,1e-8))
        x=np.asarray([[1.,lr[i-1],lr[i-5:i].mean(),lr[i-22:i].mean()] for i in range(22,len(lr))])
        beta=np.linalg.solve(x.T@x+np.diag([0,1e-4,1e-4,1e-4]),x.T@lr[22:])
        pred=float(np.exp(np.clip(np.dot([1,lr[-1],lr[-5:].mean(),lr[-22:].mean()],beta),-16,0)))
        f['har_range']=pred*scale
    if gjr is not None:
        theta, variance = gjr
        f['gjr_sigma']=float(np.sqrt(gjr_recursion(r/np.sqrt(variance),theta,1.)[1]*variance))*scale
    return f


def closed_path(bars, cutoff, start=None, stop=None):
    z=bars[(bars.available_at<=cutoff)]
    if start is not None:z=z[z.timestamp>=start]
    if stop is not None:z=z[z.available_at<=stop]
    return z.sort_values('timestamp')


def log_increments(z):
    """No raw close-to-close difference across interruptions or contracts."""
    previous=z.close.shift()
    adjacent=(z.timestamp.diff()==pd.Timedelta(minutes=5)) & (z.contract==z.contract.shift())
    return np.log(z.close / previous.where(adjacent,z.open)).to_numpy(dtype=float)


def vwap(z):
    if not len(z) or z.volume.sum()<=0:return np.nan,np.nan
    p=(z.high+z.low+z.close).to_numpy(dtype=float)/3
    w=z.volume.to_numpy(dtype=float); m=float(np.sum(p*w)/w.sum())
    sd=float(np.sqrt(np.sum(w*(p-m)**2)/w.sum()))
    return m,sd


def deviation_features(path, weekly, cutoff, anchor, atr, sigma, remaining_share, observed=None):
    f=dict.fromkeys(DEV_COLUMNS,np.nan)
    if not anchor or not atr:return f
    z=closed_path(path,cutoff); week=closed_path(weekly,cutoff)
    for name,b in [('session',z),('weekly',week)]:
        m,s=vwap(b)
        if np.isfinite(m):
            f[name+'_vwap_z']=(anchor-m)/max(s,.25)
            f[name+'_vwap_sd']=s/atr
    if len(z):
        vol=sigma*atr if np.isfinite(sigma) and sigma>0 else atr
        f['session_open_z']=(anchor-float(z.iloc[0].open))/vol
        f['closed_return_z']=float(np.log(z.iloc[-1].close/z.iloc[0].open))*anchor/vol
        # Precisely defined proxy: largest absolute close-to-close 60m move
        # among contiguous completed bars of this path. No hindsight swing leg.
        if len(z)>=13:
            c=z.close.to_numpy(); t=z.timestamp.astype('int64').to_numpy()
            moves=c[12:]-c[:-12]
            contiguous=(t[12:]-t[:-12])==pd.Timedelta(hours=1).value
            ids=np.flatnonzero(contiguous)
            if len(ids):
                k=ids[np.argmax(np.abs(moves[ids]))]; leg=float(moves[k]); end=float(c[k+12])
                f['leg_sigma']=leg/vol
                for multiple,label in [(2,'2'),(2.5,'2_5'),(4,'4')]:
                    # Opposite-direction extensions from the completed endpoint.
                    f['leg_projection_'+label]=(end-multiple*leg-anchor)/atr
    if observed is not None and np.isfinite(sigma) and sigma>0:
        s=sigma*atr*np.sqrt(max(remaining_share,1e-6))
        f['reflection_high_tail']=float(2*ndtr(-max(observed[0]-anchor,0)/s))
        f['reflection_low_tail']=float(2*ndtr(-max(anchor-observed[1],0)/s))
    return f


def clock_features(past, path, cutoff, anchor, atr, start, end):
    """Learn a 5m NY variance clock from <=60 complete, already closed sessions."""
    f=dict.fromkeys(CLOCK_COLUMNS,np.nan)
    records=[r for r in past if pd.Timestamp(r['end'])<=cutoff][-60:]
    if len(records)<20 or not anchor or not atr:return f
    profiles=np.asarray([r['clock'] for r in records])
    profile=np.mean(profiles,axis=0)
    grid=pd.date_range(start,end-pd.Timedelta(minutes=5),freq='5min').tz_convert('America/New_York')
    slots=(grid.hour*12+grid.minute//5).to_numpy()
    before=(grid+pd.Timedelta(minutes=5)<=cutoff)
    total=float(profile[slots].sum()); remaining=float(profile[slots[~before]].sum())
    share=remaining/max(total,1e-15)
    z=closed_path(path,cutoff); inc=log_increments(z)
    observed=float(np.sum(inc**2)) if len(z) else 0.
    expected_prefix=total-remaining
    minutes=np.arange(288)%12
    f.update(clock_remaining_share=share,
        clock_prefix_ratio=observed/max(expected_prefix,1e-15) if before.any() else np.nan,
        clock_00_share=float(profile[minutes==0].sum()/max(profile.sum(),1e-15)),
        clock_30_share=float(profile[minutes==6].sum()/max(profile.sum(),1e-15)),
        clock_last_hour_share=float(np.sum(inc[-12:]**2)/max(observed,1e-15)) if len(inc) else np.nan,
        clock_expected_sigma=np.sqrt(remaining)*anchor/atr)
    return f


def calendar_features(session, cutoff, schedules):
    d=pd.Timestamp(session); f={k:np.nan for k in CAL_COLUMNS}
    third=pd.Timestamp(year=d.year,month=d.month,day=1)
    third+=pd.Timedelta(days=(4-third.dayofweek)%7+14)
    iso_week=d.to_period('W-SUN')
    f.update(is_monday=float(d.dayofweek==0),month_start3=float(d.day<=3),
        month_end3=float(d.day>=d.days_in_month-2),
        quarter_expiry_week=float(d.month in [3,6,9,12] and iso_week==third.to_period('W-SUN')),
        month_day_sin=float(np.sin(2*np.pi*d.day/d.days_in_month)),
        month_day_cos=float(np.cos(2*np.pi*d.day/d.days_in_month)),
        days_to_third_friday=float((third-d).days))
    stamps=[]
    for family,kinds in [('bls',['CPI','NFP','PPI']),('fomc',['FOMC'])]:
        schedule=schedules[family].get(str(d.year))
        known=schedule is not None and pd.Timestamp(schedule['conservative_known_at'])<=cutoff
        f[f'macro_{family}_known']=float(known)
        if not known:continue
        stamps.append(pd.Timestamp(schedule['conservative_known_at']))
        for kind in kinds:
            is_event=(d.strftime('%m-%d') in schedule['decision_dates']) if kind=='FOMC' else d.day==schedule[kind][d.month-1]
            f['macro_'+kind]=float(is_event)
    return f,max(stamps,default=None)
