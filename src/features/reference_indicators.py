"""Closed-bar reference-factor ports on real, unadjusted contract bars.

Not a certified TradingView parity engine: contract rolls reset native state;
manual LIT anchors and provisional Josh labels are deliberately not invented.
"""
import numpy as np
import pandas as pd
from numba import njit


@njit(cache=True)
def rma(values,period):
    out=np.full(len(values),np.nan); total=0.; count=0; value=np.nan
    for i in range(len(values)):
        if not np.isfinite(values[i]):continue
        if np.isnan(value):
            total+=values[i];count+=1
            if count==period:value=total/period
        else:value=(value*(period-1)+values[i])/period
        out[i]=value
    return out


def volatility(d,period):
    prior=d.close.shift(1)
    tr=pd.concat([d.high-d.low,(d.high-prior).abs(),(d.low-prior).abs()],axis=1).max(axis=1)
    return rma(tr.to_numpy(dtype=float),period)


@njit(cache=True)
def rejection_signals(o,h,l,c,t,atr,prior_h,prior_l,seconds,lookback,wait,return_closes):
    """C8/C9 f_confirm state, evaluated only on closed native bars."""
    n=len(c);out=np.zeros((n,2),dtype=np.bool_)
    armed=np.ones(2,dtype=np.bool_);run=np.zeros(2,dtype=np.int64)
    anchor=np.full(2,np.nan); frozen=np.full(2,np.nan)
    boundary=np.full(2,np.nan);extreme=np.full(2,np.nan)
    pending=np.full(2,-1,dtype=np.int64);streak=0
    for i in range(n):
        contiguous=i>0 and t[i]-t[i-1]==seconds*1000000000
        streak=streak+1 if contiguous else 1
        for j in range(2):
            side=1 if j==0 else -1
            px=l[i] if j==0 else h[i]
            level=prior_l[i] if j==0 else prior_h[i]
            if not contiguous:run[j]=0;pending[j]=-1
            ready=streak>lookback and np.isfinite(atr[i]) and atr[i]>0
            if not ready:continue
            if not armed[j]:
                away=(c[i]-anchor[j])*side>=2.*frozen[j]
                run[j]=run[j]+1 if away and contiguous else 0
                if run[j]>=return_closes:armed[j]=True;run[j]=0
            if not armed[j] and abs(px-anchor[j])>=4.*frozen[j]:armed[j]=True;run[j]=0
            if armed[j]:
                breach=px<level if j==0 else px>level
                if breach:boundary[j]=level;extreme[j]=px;pending[j]=i
                if pending[j]>=0:
                    if i-pending[j]>wait:pending[j]=-1
                    else:
                        reclaimed=c[i]>=boundary[j] if j==0 else c[i]<=boundary[j]
                        if reclaimed and (c[i]-o[i])*side>0 and (c[i]-extreme[j])*side>=.4*atr[i]:
                            out[i,j]=True;armed[j]=False;anchor[j]=extreme[j];frozen[j]=atr[i]
                            run[j]=0;pending[j]=-1
    return out


def native_rejections(d,seconds):
    rule=f'{seconds}s'
    z=d.set_index('timestamp').resample(rule).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).dropna(subset=['open']).reset_index()
    length=28 if seconds==15 else 84;lookback=240 if seconds==15 else 720;wait=4 if seconds==15 else 12
    atr=volatility(z,length)
    ph=z.high.rolling(lookback).max().shift(1).to_numpy()
    pl=z.low.rolling(lookback).min().shift(1).to_numpy()
    signals=rejection_signals(z.open.to_numpy(),z.high.to_numpy(),z.low.to_numpy(),z.close.to_numpy(),
        z.timestamp.astype('datetime64[ns, UTC]').astype('int64').to_numpy(),atr,ph,pl,seconds,lookback,wait,wait)
    records=[]
    for j,side in enumerate(['long','short']):
        mask=signals[:,j]
        part=z.loc[mask,['timestamp','low' if j==0 else 'high']].rename(columns={'low':'price','high':'price'})
        part['available_at']=part.timestamp+pd.Timedelta(seconds=seconds)
        part['side']=side;part['family']=f'kestrel_{seconds}s';records.append(part)
    return pd.concat(records,ignore_index=True).sort_values('available_at')


@njit(cache=True)
def josh_closed(o,h,l,c,t,sessions,atr,rsi,basis,deviation,oldh,oldl,adr):
    """V36 closed EX/EQ/delayed core; no provisional drawing reconstruction."""
    n=len(c);out=np.zeros((n,2));prices=np.full((n,2),np.nan)
    hp=np.empty(128);lp=np.empty(128);ho=np.empty(128,np.int64);lo=np.empty(128,np.int64)
    nh=nl=0;usedl=useds=False;sh=sl=np.nan;prev_source_l=prev_source_s=False
    for i in range(n):
        new=i==0 or sessions[i]!=sessions[i-1]
        if new:sh=h[i];sl=l[i];usedl=useds=False
        else:sh=max(sh,h[i]);sl=min(sl,l[i])
        tol=.25*atr[i-1] if i>0 else np.nan
        if i>=11:
            origin=i-6
            if h[origin]>=np.max(h[i-11:i]):hp[nh]=h[origin];ho[nh]=origin;nh+=1
            if l[origin]<=np.min(l[i-11:i]):lp[nl]=l[origin];lo[nl]=origin;nl+=1
        q=0
        for k in range(nh):
            if i-ho[k]<=60 and not h[i]>hp[k]+tol:hp[q]=hp[k];ho[q]=ho[k];q+=1
        nh=q;q=0
        for k in range(nl):
            if i-lo[k]<=60 and not l[i]<lp[k]-tol:lp[q]=lp[k];lo[q]=lo[k];q+=1
        nl=q;above=below=False
        for a in range(nh):
            for b in range(a+1,nh):
                if abs(ho[a]-ho[b])<=20 and (hp[a]+hp[b])/2>h[i]+tol and abs(hp[a]-hp[b])<=tol:above=True
        for a in range(nl):
            for b in range(a+1,nl):
                if abs(lo[a]-lo[b])<=20 and (lp[a]+lp[b])/2<l[i]-tol and abs(lp[a]-lp[b])<=tol:below=True
        ready=np.isfinite(adr[i]) and sh-sl>=.65*adr[i]
        atlow=l[i]<=sl+tol;athigh=h[i]>=sh-tol
        width=max(h[i]-l[i],.25);position=(c[i]-l[i])/width
        lw=(min(o[i],c[i])-l[i])/width;uw=(h[i]-max(o[i],c[i]))/width
        meml=i>0 and min(rsi[i],rsi[i-1])<=32
        mems=i>0 and max(rsi[i],rsi[i-1])>=68
        lower=basis[i]-deviation[i];upper=basis[i]+deviation[i]
        source_l=ready and atlow and l[i]<oldl[i] and l[i]<lower and lw>=.32 and rsi[i]<=32
        source_s=ready and athigh and h[i]>oldh[i] and h[i]>upper and uw>=.32 and rsi[i]>=68
        imm_l=ready and atlow and l[i]<oldl[i] and l[i]<lower and meml and lw>=.32 and c[i]>oldl[i] and c[i]>lower
        imm_s=ready and athigh and h[i]>oldh[i] and h[i]>upper and mems and uw>=.32 and c[i]<oldh[i] and c[i]<upper
        adjacent=i>0 and not new and t[i]-t[i-1]==300000000000
        dl=adjacent and prev_source_l and l[i]>=l[i-1] and c[i]>oldl[i-1] and c[i]>lower-tol
        ds=adjacent and prev_source_s and h[i]<=h[i-1] and c[i]<oldh[i-1] and c[i]<upper+tol
        eql=ready and atlow and above and meml and (lw>=.32 or (c[i]>o[i] and position>=.65))
        eqs=ready and athigh and below and mems and (uw>=.32 or (c[i]<o[i] and position<=.35))
        if (eql or dl or imm_l) and not usedl:
            out[i,0]=2 if eql else 1;prices[i,0]=l[i-1] if dl and not eql else l[i];usedl=True
        if (eqs or ds or imm_s) and not useds:
            out[i,1]=2 if eqs else 1;prices[i,1]=h[i-1] if ds and not eqs else h[i];useds=True
        prev_source_l=source_l;prev_source_s=source_s
    return out,prices


def josh_events(d,prior_adr):
    z=d.set_index('timestamp').resample('5min').agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).dropna(subset=['open']).reset_index()
    wall=z.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    sid=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    ids=pd.factorize(sid)[0]
    atr=volatility(z,14);diff=z.close.diff().to_numpy()
    gain=rma(np.maximum(diff,0),14);loss=rma(np.maximum(-diff,0),14)
    with np.errstate(divide='ignore',invalid='ignore'):rsi=np.where(loss==0,100.,100.-100./(1.+gain/loss))
    basis=z.close.rolling(20).mean().to_numpy();dev=2*z.close.rolling(20).std(ddof=0).to_numpy()
    out,prices=josh_closed(z.open.to_numpy(),z.high.to_numpy(),z.low.to_numpy(),z.close.to_numpy(),
        z.timestamp.astype('datetime64[ns, UTC]').astype('int64').to_numpy(),ids,atr,rsi,basis,dev,z.high.shift(1).rolling(20).max().to_numpy(),
        z.low.shift(1).rolling(20).min().to_numpy(),sid.map(prior_adr).to_numpy(dtype=float))
    parts=[]
    for j,side in enumerate(['long','short']):
        mask=out[:,j]>0;part=z.loc[mask,['timestamp']].copy();part['available_at']=part.timestamp+pd.Timedelta(minutes=5)
        part['price']=prices[mask,j];part['side']=side;part['family']='josh_closed_v36';part['reason']=out[mask,j]
        parts.append(part)
    return pd.concat(parts,ignore_index=True).sort_values('available_at')


def quant_frame(m):
    """Exact stated 1m HLC3 volume moments and confirmed sweep predicates."""
    z=m.copy();wall=z.timestamp.dt.tz_convert('America/New_York')
    since=(wall.dt.hour*60+wall.dt.minute+360)%1440
    reset=since.lt(since.shift())|z.timestamp.diff().gt(pd.Timedelta(hours=6))
    reset.iloc[0]=True;group=reset.cumsum();v=z.volume
    p=(z.high+z.low+z.close)/3
    sv=v.groupby(group).cumsum();sp=(p*v).groupby(group).cumsum();sp2=(p*p*v).groupby(group).cumsum()
    z['vwap']=sp/sv;z['sd']=np.sqrt(np.maximum(sp2/sv-z.vwap*z.vwap,0))
    ready=group.groupby(group).cumcount()+1>10
    z['upper_sweep']=ready&(z.sd>0)&(z.high>z.vwap+2*z.sd)&(z.close<z.vwap+2*z.sd)
    z['lower_sweep']=ready&(z.sd>0)&(z.low<z.vwap-2*z.sd)&(z.close>z.vwap-2*z.sd)
    return z


@njit(cache=True)
def auto_lit_profile(o,h,l,c,v,atr):
    """Research challenger: automatic opposite-candle anchors, not manual LIT."""
    n=len(c);poc=np.full(n,np.nan);top=np.full(n,np.nan);bottom=np.full(n,np.nan)
    pending=-1;active=-1;last=np.full(3,np.nan)
    for i in range(n):
        move=1 if c[i]-o[i]>1.5*atr[i] else -1 if o[i]-c[i]>1.5*atr[i] else 0
        if move:
            for k in range(1,min(5,i)+1):
                a=i-k
                if (move==1 and c[a]<o[a]) or (move==-1 and c[a]>o[a]):pending=a;break
        if pending>=0 and i>=pending+4 and pending!=active:
            a=pending;hi=max(h[a],h[a+1]);low=min(l[a],l[a+1]);step=(hi-low)/20
            if step>0:
                bins=np.zeros(20)
                for j in range(a,a+5):
                    price=(h[j]+l[j]+c[j])/3
                    if low<=price<=hi:
                        b=min(19,max(0,int(np.floor((price-low)/step))));bins[b]+=v[j]
                b=int(np.argmax(bins));mid=low+(b+.5)*step
                last[0]=mid;last[1]=min(hi,mid+1.5*step);last[2]=max(low,mid-1.5*step);active=a
        poc[i]=last[0];top[i]=last[1];bottom[i]=last[2]
    return poc,top,bottom
