"""Exploratory fixed-tolerance research; never reads the NQ 2025+ holdout."""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import platform
import numpy as np
import pandas as pd
import pandas_market_calendars as pmc

ROOT = Path(__file__).resolve().parents[2]

def stamp(day, clock):
    d = pd.Timestamp(day)
    if clock >= '18:00':
        d -= pd.Timedelta(days=1)
    return pd.Timestamp(f'{d.date()} {clock}', tz='America/New_York').timestamp()

def daykeys(times):
    t = pd.to_datetime(times, unit='s', utc=True).tz_convert('America/New_York').tz_localize(None)
    return (t + pd.Timedelta(hours=6)).strftime('%Y-%m-%d')

def closed_prefix(b, freeze, step):
    return b[b[:,0]+step<=freeze]

def load_data(product):
    if product == 'GC':
        path = ROOT/'data/databento/gold_minutes.npy'
        a = np.load(path, mmap_mode='r')
        return a[:, :7], path, 60
    path = Path('D:/Projets/nq_globex_extreme_lab/data/processed/databento_5m_all_contracts_2017_2024.parquet')
    d = pd.read_parquet(path)
    assert d.timestamp.max() < pd.Timestamp('2025-01-01', tz='UTC'), 'Holdout fence'
    a = np.column_stack([d.timestamp.astype('int64')/1e9, d.instrument_id,
                         d[['open','high','low','close','volume']].to_numpy()])
    return a, path, 300

def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''):
            h.update(b)
    return h.hexdigest()

def choose_contracts(a):
    """NQ contract for day t is highest-volume contract of previous observed day."""
    keys = daykeys(a[:, 0])
    groups = {}
    for key in sorted(set(keys)):
        groups[key] = a[keys == key]
    previous = None
    chosen = {}
    for key, b in groups.items():
        if previous is not None:
            ids = np.unique(previous[:, 1])
            cid = max(ids, key=lambda x: (previous[previous[:,1] == x, 6].sum(), -x))
            chosen[key] = b[b[:, 1] == cid]
        else:
            chosen[key] = b[:0]
        previous = b
    return chosen

def calendar(product, start, end):
    assert pmc.__version__ == '5.4.0', 'Reaudit calendar on version changes'
    name = 'CME_Equity' if product == 'NQ' else 'CMEGlobex_GC'
    s = pmc.get_calendar(name).schedule(start, end)
    # Documented library issue: no NFP release on Good Friday 2024.
    if product == 'NQ':
        s = s.drop(pd.Timestamp('2024-03-29'), errors='ignore')
    return s

def gap_invalid(b, step, product, day):
    for left, right in zip(b[:-1,0], b[1:,0]):
        if right-left <= max(300,step):
            continue
        if product=='NQ' and day<'2021-06-28' and left+step==stamp(day,'16:15') and right==stamp(day,'16:30'):
            continue
        return True
    return False

def fit_pair(y, epsilon):
    """Joint square-mass medoid, deterministic; centers are observed training pairs."""
    scores = np.array([np.all(abs(y - c) <= epsilon + 1e-9, axis=1).sum() for c in y])
    return y[int(np.argmax(scores))]

def predict(train, feature, scale, anchor, epsilon, method, tick):
    if len(train) < 60 or not np.isfinite(scale) or scale <= 0:
        return None
    pool = train[-252:]
    if method in ('conditional', 'combined'):
        x = np.array([r['x'] for r in pool])
        n = 4 if method == 'combined' else 3
        # Feature scaling is fitted on closed training sessions only.
        sd = np.std(x[:, :n], axis=0)
        sd[sd < 1e-9] = 1
        order = np.argsort(np.sum(((x[:, :n]-feature[:n])/sd)**2, axis=1), kind='stable')
        pool = [pool[i] for i in order[:75]]
    y = np.array([r['y'] for r in pool]) * scale
    if method == 'baseline':
        center = np.median(y, axis=0)
    else:
        center = fit_pair(y, epsilon)
    return np.round((anchor + center)/tick)*tick

def summarize(rows, seed=26011):
    n = len(rows)
    ok = np.array([r['joint'] for r in rows], dtype=float)
    weeks = {}
    for r in rows:
        iso = pd.Timestamp(r['day']).isocalendar()
        weeks.setdefault(f'{iso.year}-{iso.week:02}', []).append(r)
    # All schedule weeks with >=1 session; incomplete boundary weeks retained and flagged.
    counts = np.array([sum(r['joint'] for r in rr) for rr in weeks.values()])
    longest = run = 0
    for c in counts:
        run = run+1 if c == 0 else 0
        longest = max(longest, run)
    rng = np.random.default_rng(seed)
    samples = []
    ww = list(weeks.values())
    for _ in range(2000):
        if not ww:
            break
        ids = np.concatenate([(j+np.arange(4)) % len(ww) for j in rng.integers(0,len(ww),size=(len(ww)+3)//4)])[:len(ww)]
        rr = [r for j in ids for r in ww[j]]
        samples.append([np.mean([r['joint'] for r in rr]), np.mean([any(r['joint'] for r in ww[j]) for j in ids])])
    errors = {}
    for side in ('H','L'):
        ee = [r['e'+side] for r in rows if r['e'+side] is not None]
        errors[side] = dict(n=len(ee), quantiles=np.quantile(ee,[0,.25,.5,.75,.9,1]).tolist() if ee else [])
    selected = sum(r['published'] for r in rows)
    ci = np.quantile(samples,[.025,.975],axis=0).T.tolist() if samples else []
    return dict(sessions=n, joint_successes=int(ok.sum()), joint=float(ok.mean()) if n else None,
                H=sum(r['hitH'] for r in rows)/n if n else None, L=sum(r['hitL'] for r in rows)/n if n else None,
                weeks=len(ww), weeks_with_success=int(sum(counts>0)), weekly_success=float(np.mean(counts>0)) if len(ww) else None,
                weekly_counts=counts.tolist(), longest_dry_weeks=longest, bootstrap95=ci,
                publications=selected, publication_failures=selected-int(ok.sum()), selection_frequency=selected/n if n else None,
                conditional_success=float(ok.sum()/selected) if selected else None,
                unknown_targets=sum(not r['target_known'] for r in rows), errors=errors,
                first_occurrence_both_future=sum(r['both_future'] for r in rows),
                future_joint_successes=sum(r['joint'] and r['both_future'] for r in rows),
                errors_are_conditional_on_known_target_and_publication=True)

def run(product, out):
    a, path, step = load_data(product)
    order = np.argsort(a[:,0], kind='stable'); a = a[order]
    keys = daykeys(a[:,0])
    groups = choose_contracts(a) if product == 'NQ' else {k:a[keys==k] for k in sorted(set(keys))}
    schedule = calendar(product, min(groups), max(groups))
    epsilons = [20] if product == 'NQ' else [5,7]
    tick = .25 if product == 'NQ' else .1
    events = None
    if product == 'GC':
        from .r2_anticipation_study import events_r2
        events = events_r2(a)
    history = []; training = {clock:[] for clock in ['18:00','00:00','08:00']}
    ledger = []; qa = Counter()
    for dd, cal in schedule.iterrows():
        day = str(dd.date()); b = groups.get(day, a[:0])
        start = cal.market_open.timestamp(); end = cal.market_close.timestamp()
        b = b[(b[:,0]>=start)&(b[:,0]+step<=end)]
        valid = len(b)>0
        reason = 'ok'
        if valid:
            if len(np.unique(b[:,1]))!=1: valid=False; reason='mixed_contract'
            elif len(np.unique(b[:,0]))!=len(b): valid=False; reason='duplicates'
            elif not np.isfinite(b[:,:7]).all(): valid=False; reason='nonfinite'
            elif np.any((b[:,3]<np.maximum(b[:,2],b[:,5])) | (b[:,4]>np.minimum(b[:,2],b[:,5])) | (b[:,3]<b[:,4])): valid=False; reason='bad_ohlc'
            elif b[0,0]>start+step or b[-1,0]+step<end-step: valid=False; reason='boundary_missing'
            elif gap_invalid(b,step,product,day): valid=False; reason='observed_gap'
        else: reason='no_selected_contract_data'
        qa[reason]+=1
        scale = np.median(history[-20:]) if len(history)>=20 else np.nan
        additions = {}
        for clock in training:
            freeze = stamp(day,clock)
            pre = closed_prefix(b,freeze,step)
            post = b[b[:,0]>=freeze]
            # A uses the last closed pre-session price of the selected contract, never the opening bar OHLC.
            if clock=='18:00':
                cid = b[0,1] if len(b) else None
                prev = a[(a[:,0]+step<=freeze)&(a[:,0]+step>=freeze-4*86400)&(a[:,1]==cid)] if cid is not None else a[:0]
                known = prev[-1:] if len(prev) else prev
            else: known = pre[-1:]
            anchor = float(known[-1,5]) if len(known) else np.nan
            usable = np.isfinite(anchor) and np.isfinite(scale) and scale>0
            # No finished bar from the publication instant enters features.
            x = np.array([(pre[-1,5]-pre[0,2])/scale if len(pre) and scale>0 else 0,
                          (pre[:,3].max()-pre[:,4].min())/scale if len(pre) and scale>0 else 0,
                          (anchor-pre[:,4].min())/scale if len(pre) and scale>0 else 0, 0.])
            ev = events[(events[:,0]<=freeze)&(events[:,0]>freeze-3600)&(events[:,6]==b[0,1])] if events is not None and len(b) else None
            x[3] = 0 if ev is None else float(np.sum(ev[:,1]))
            target = np.array([b[:,3].max(),b[:,4].min()]) if valid else None
            future = np.array([post[:,3].max(),post[:,4].min()]) if valid and len(post) else None
            both_future = bool(valid and len(post) and all(b[np.flatnonzero(b[:,col]==target[j])[0],0]>freeze for j,col in enumerate([3,4])))
            if valid and usable and future is not None:
                additions[clock] = dict(x=x, y=(future-anchor)/scale)
            methods = ['baseline','joint','conditional'] + (['kestrel','combined'] if events is not None else [])
            for epsilon in epsilons:
                for method in methods:
                    pred = None
                    if usable:
                        if method=='kestrel':
                            longs=ev[ev[:,1]==1] if ev is not None else []
                            shorts=ev[ev[:,1]==-1] if ev is not None else []
                            if len(longs) and len(shorts): pred=np.array([shorts[-1,3],longs[-1,3]])
                        else: pred=predict(training[clock],x,scale,anchor,epsilon,method,tick)
                    published = pred is not None
                    for scope, tgt in [('full',target),('future',future)]:
                        err = abs(pred-tgt) if published and tgt is not None else [None,None]
                        hit = [v is not None and v<=epsilon+1e-8 for v in err]
                        ledger.append(dict(day=day,clock=clock,scope=scope,epsilon=epsilon,method=method,
                            published=published,target_known=tgt is not None,eH=None if err[0] is None else float(err[0]),
                            eL=None if err[1] is None else float(err[1]),hitH=bool(hit[0]),hitL=bool(hit[1]),
                            joint=bool(all(hit)),both_future=both_future,
                            published_at_utc=pd.Timestamp(freeze,unit='s',tz='UTC').isoformat(),
                            centers=None if pred is None else pred.tolist(),data_status=reason))
        # All labels are appended only after every publication of this session is computed.
        for clock, record in additions.items(): training[clock].append(record)
        if valid: history.append(float(b[:,3].max()-b[:,4].min()))
    validation_start = '2022-01-01' if product=='NQ' else '2025-01-01'
    results = {}
    for clock in training:
        for scope in ['full','future']:
            for ep in epsilons:
                for method in sorted(set(r['method'] for r in ledger)):
                    rr=[r for r in ledger if r['day']>=validation_start and r['clock']==clock and r['scope']==scope and r['epsilon']==ep and r['method']==method]
                    results[f'{clock}/{scope}/{ep}/{method}']=summarize(rr)
    out.mkdir(parents=True,exist_ok=True)
    assert not (out/f'{product}_results.json').exists(), 'Refuse overwrite'
    provenance=dict(product=product, source=str(path),sha256=digest(path), rows=len(a), step=step,
        duplicate_timestamp_contract=int(pd.DataFrame(a[:,:2]).duplicated().sum()),
        calendar_version=pmc.__version__,calendar_status='PROVISIONAL: historical product holiday exceptions not fully certified',
        qa=dict(qa),validation_start=validation_start,numpy=np.__version__,pandas=pd.__version__,python=platform.python_version(),
        status='EXPLORATORY_REUSED_HISTORY; no independent validation; unknown targets counted as failures')
    (out/f'{product}_results.json').write_text(json.dumps(dict(provenance=provenance,results=results),indent=2),encoding='utf-8',newline='\n')
    # Derived per-session errors stay local: do not publish licensed price-derived ledgers.
    private=ROOT/'data/databento/extremes_joint';private.mkdir(exist_ok=True)
    (private/f'{product}_ledger.json').write_text(json.dumps(ledger),encoding='utf-8',newline='\n')
    print(json.dumps(provenance,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--product',choices=['NQ','GC'],required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();run(args.product,args.out)
