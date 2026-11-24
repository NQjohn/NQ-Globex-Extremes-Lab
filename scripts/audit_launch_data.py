"""Archive actual browser exports privately and calculate provisional launch ATR."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.features.volatility import atr

ROOT=Path(__file__).resolve().parents[1]
downloads=Path(r'C:\Users\John\Downloads')
exports=[('CME_MINI_NQ1!, 5 (9).csv','tradingview_20261124_5m.csv',5),
         ('CME_MINI_NQ1!, 60.csv','tradingview_20261124_60m.csv',60)]
records=[]
for source,target,minutes in exports:
    p=downloads/source; local=ROOT/'data/raw'/target
    if not local.exists():
        shutil.copyfile(p,local)
    d=pd.read_csv(local)
    records.append(dict(file=target,rows=len(d),columns=d.columns.tolist(),start=str(d.time.iloc[0]),end=str(d.time.iloc[-1]),
        sha256=hashlib.sha256(local.read_bytes()).hexdigest(),source='TradingView official integrated-browser CSV export',
        retrieved_on='2026-11-24',symbol='CME_MINI:NQ1!',adjustment='B-ADJ enabled',minutes=minutes,
        actual_contract_mapping=None,volume_available=False,redistribution='unknown_not_uploaded'))
(ROOT/'data/manifests/tradingview_launch.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
d=pd.read_csv(ROOT/'data/raw/tradingview_20261124_60m.csv')
d['timestamp']=pd.to_datetime(d.time,utc=True)
wall=d.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
d['session']=(wall+pd.Timedelta(hours=6)).dt.normalize()
# Latest session still OPEN at retrieval; never included in daily ATR.
d=d[d.session < pd.Timestamp('2026-11-24')]
daily=d.groupby('session').agg(high=('high','max'),low=('low','min'),close=('close','last'),n=('timestamp','size'))
recent=daily.tail(15)
if len(recent)!=15 or not (recent.n==23).all():
    raise ValueError('Insufficient recent hourly coverage')
value=float(atr(recent,14,'sma').iloc[-1])
candidate=dict(status='real_computed_provisional_calendar_and_contract_audit_pending',method='SMA of true range, 14 completed nominal Globex sessions',
    value=value,last_completed_session=str(recent.index[-1].date()),observations=14,
    market_context='Continuous adjusted NQ1!; 23 hourly bars for each of last 15 nominal sessions; no actual contract mapping in CSV',
    manifest='data/manifests/tradingview_launch.json',production_allowed=False)
(ROOT/'data/manifests/atr_reference_candidate.json').write_text(json.dumps(candidate,indent=2)+'\n',encoding='utf-8')
config=json.loads((ROOT/'configs/research.json').read_text())
config['atr_reference_candidate']=candidate
(ROOT/'configs/research.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
print(json.dumps(candidate,indent=2))
