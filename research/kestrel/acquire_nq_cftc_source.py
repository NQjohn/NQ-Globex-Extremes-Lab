"""Bounded public CFTC source acquisition. No NQ prices, join, feature or model."""
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime,timezone
import hashlib
import html
import io
import json
from pathlib import Path
import re
import urllib.request
import urllib.error
import zipfile
from . import nq_n01 as core

OUT=core.ROOT/'research/kestrel/nq_cftc_source_20261126'
PRIVATE=core.ROOT/'data/databento/nq_cftc_source_20261126'
PROTOCOL=core.ROOT/'docs/NQ_CFTC_SOURCE_ACQUISITION_PROTOCOL.md'
DOCS={
 'index':'https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm',
 'special':'https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm',
 'shutdown2019':'https://www.cftc.gov/PressRoom/PressReleases/7864-19',
 'ion2023a':'https://www.cftc.gov/PressRoom/PressReleases/8655-23',
 'ion2023b':'https://www.cftc.gov/PressRoom/PressReleases/8662-23',
 'main_corrections':'https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm'}


def fetch(task):
    name,url=task;started=datetime.now(timezone.utc).isoformat();result=dict(name=name,url=url,requested_at=started,received_at=None)
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'NQResearchSourceAudit/1.0'})
        with urllib.request.urlopen(req,timeout=20) as r:
            body=r.read();result.update(status=r.status,content_type=r.headers.get('Content-Type'),last_modified=r.headers.get('Last-Modified'),final_url=r.url)
        result.update(received_at=datetime.now(timezone.utc).isoformat(),bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
        with (PRIVATE/name).open('xb') as f:f.write(body)
    except Exception as error:
        result.update(received_at=datetime.now(timezone.utc).isoformat(),error=type(error).__name__+': '+str(error),status=getattr(error,'code',None))
    print(name,result.get('status'),result.get('bytes',0),flush=True)
    return result


def normalize(k):return re.sub('[^a-z0-9]','',k.lower())


def main():
    PRIVATE.mkdir(parents=True,exist_ok=True)
    core.save(OUT/'freeze.json',dict(before_acquisition=True,protocol_sha256=core.digest(PROTOCOL),script_sha256=core.digest(Path(__file__)),scope='2017–2024 TFF futures only code209742; no fit'))
    tasks=[(f'fut_fin_txt_{y}.zip',f'https://www.cftc.gov/files/dea/history/fut_fin_txt_{y}.zip') for y in range(2017,2025)]
    tasks += [(name+'.html',url) for name,url in DOCS.items()]
    with ThreadPoolExecutor(max_workers=4) as pool:downloads=list(pool.map(fetch,tasks))
    annual={};ledger=[];errors=[]
    for y in range(2017,2025):
        name=f'fut_fin_txt_{y}.zip';path=PRIVATE/name
        if not path.exists():continue
        try:
            with zipfile.ZipFile(path) as archive:
                members=[n for n in archive.namelist() if n.lower().endswith(('.txt','.csv'))];assert len(members)==1,members
                raw=archive.read(members[0]);text=raw.decode('utf-8-sig') if raw.startswith(b'\xef\xbb\xbf') else raw.decode('cp1252')
            rows=[]
            for row in csv.DictReader(io.StringIO(text)):
                norm={normalize(k):v.strip() for k,v in row.items() if k is not None and v is not None}
                if norm.get('cftccontractmarketcode','').strip('"')!='209742':continue
                day=norm['reportdateasyyyymmdd'].strip('"');dt=datetime.strptime(day,'%Y-%m-%d').date();assert dt.year==y
                rows.append(dict(day=day,open_interest=int(norm['openinterestall']),leveraged_long=int(norm['levmoneypositionslongall']),leveraged_short=int(norm['levmoneypositionsshortall']),raw=row))
            assert len({r['day'] for r in rows})==len(rows) and rows
            rows.sort(key=lambda r:r['day']);annual[y]=rows
            core.save(PRIVATE/f'Nasdaq209742_{y}.json',rows)
            dl=next(d for d in downloads if d['name']==name)
            for r in rows:ledger.append(dict(report_date=r['day'],market_code='209742',family='TFF_FuturesOnly',annual_url=dl['url'],annual_received_at=dl['received_at'],annual_sha256=dl['sha256'],
                published_at=None,historical_value_version_proven=False,fully_PIT_admissible=False,publication_proof=None,reason='current annual copy; actual historical publication and first-release value version not yet proven'))
        except Exception as error:errors.append(dict(year=y,error=type(error).__name__+': '+str(error)))
    tasks=[]
    for y,rows in annual.items():
        for day in sorted({rows[0]['day'],rows[-1]['day']}):
            d=datetime.strptime(day,'%Y-%m-%d');tasks.append((f'weekly_{day}.html',f'https://www.cftc.gov/sites/default/files/files/dea/cotarchives/{y}/futures/financial_lf{d:%m%d%y}.htm'))
    with ThreadPoolExecutor(max_workers=4) as pool:downloads.extend(pool.map(fetch,tasks))
    comparisons=[]
    for name,url in tasks:
        path=PRIVATE/name
        if not path.exists():continue
        day=name[7:17];text=html.unescape(re.sub('<[^>]+>',' ',path.read_text(encoding='utf-8',errors='replace')))
        pattern=r'CFTC\s+Code\s*#209742\s+Open\s+Interest\s+is\s+([\d,]+)\s+Positions\s+((?:[\d,]+\s+){7}[\d,]+)'
        match=re.search(pattern,text,re.I)
        item=dict(report_date=day,url=url,parsed=False)
        if match:
            values=[int(v.replace(',','')) for v in match[2].split()];current=dict(open_interest=int(match[1].replace(',','')),leveraged_long=values[6],leveraged_short=values[7])
            original=next(r for r in annual[int(day[:4])] if r['day']==day)
            item.update(parsed=True,fields_match_current_annual=all(original[k]==v for k,v in current.items()))
        comparisons.append(item)
    for name in DOCS:
        path=PRIVATE/(name+'.html')
        if path.exists():
            text=html.unescape(re.sub('<[^>]+>',' ',path.read_text(encoding='utf-8',errors='replace')))
            with (PRIVATE/(name+'.txt')).open('x',encoding='utf-8') as f:f.write(text)
    core.save(OUT/'download_inventory.json',downloads);core.save(OUT/'report_ledger.json',sorted(ledger,key=lambda r:r['report_date']));core.save(OUT/'sample_comparisons.json',comparisons)
    core.save(OUT/'source_counts.json',dict(annual_requested=8,annual_acquired=sum((PRIVATE/f'fut_fin_txt_{y}.zip').exists() for y in range(2017,2025)),years_parsed={str(y):len(r) for y,r in annual.items()},
        reports_inventoried=len(ledger),fully_PIT_admissible=0,not_demonstrated=len(ledger),documents_requested=len(DOCS),documents_acquired=sum((PRIVATE/(n+'.html')).exists() for n in DOCS),
        weekly_requested=len(tasks),weekly_acquired=sum((PRIVATE/n).exists() for n,u in tasks),weekly_compared=sum(r['parsed'] for r in comparisons),schema_errors=errors,no_NQ_price_join=True,no_feature_fit_or_score=True))
    print('CFTC source acquisition complete',len(ledger),'reports;0PITcertified',flush=True)


if __name__=='__main__':main()
