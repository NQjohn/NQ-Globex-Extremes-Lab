"""BLS release URL/header/correction metadata ONLY; no numeric CPI extraction."""
import argparse,hashlib,json,re,sys
from datetime import datetime,date,timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlparse
import requests

ROOT=Path(__file__).resolve().parents[1]
INDEX='https://www.bls.gov/bls/news-release/cpi.htm'
OUTPUT='data/manifests/cpi_release_metadata_v51.json'
START=date(2016,1,1);END=date(2024,12,31)
DEFAULT_DATES=['2024-06-12','2024-07-11']


class Visible(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.links=[]
    def handle_data(self,data):self.parts.append(data)
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.links.extend(v for k,v in attrs if k=='href')


def sha(raw):return hashlib.sha256(raw).hexdigest()


def release_date(url):
    parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.netloc!='www.bls.gov':raise ValueError('Official BLS URL required')
    match=re.fullmatch(r'/news\.release/archives/cpi_(\d{8})\.(htm|pdf)',parsed.path)
    if not match or parsed.query or parsed.fragment:raise ValueError('Dated CPI archive URL required')
    day=datetime.strptime(match.group(1),'%m%d%Y').date()
    if not START<=day<=END:raise ValueError('Outside2016-2024release-date budget')
    return day


def inventory(html):
    parser=Visible();parser.feed(html);dates={}
    for href in parser.links:
        url=urljoin(INDEX,href)
        try:day=release_date(url)
        except ValueError:continue
        if url.endswith('.htm'):dates[day.isoformat()]=url
    return dict(sorted(dates.items()))


def header_metadata(html,url):
    day=release_date(url);parser=Visible();parser.feed(html)
    text=' '.join(unescape(' '.join(parser.parts)).split())
    start=text.find('Transmission of material in this release is embargoed until')
    if start<0:raise ValueError('Missing printed embargo header')
    text=text[start:];clock=re.search(r'\b(\d{1,2}):(\d{2})\s*a\.m\.\s*\((EST|EDT|ET)\)',text[:300])
    printed=re.search(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}',text[:400])
    usd=re.search(r'\bUSDL-\d{2}-\d{4}\b',text[:500])
    if clock is None or printed is None or usd is None:raise ValueError('Incomplete printed release metadata')
    parsed_date=datetime.strptime(printed.group(0),'%B %d, %Y').date()
    if parsed_date!=day:raise ValueError('Printed date differs from URL release date')
    # Only inspect notice region BEFORE opening CPI-U narrative; do not parse its values.
    opening=text.find('The Consumer Price Index for All Urban Consumers')
    if opening<0:raise ValueError('Missing CPI-U narrative boundary')
    preamble=text[:opening];note_start=preamble.find('(NOTE:')
    notice=preamble[note_start:] if note_start>=0 else ''
    lower=notice.lower();scope=[literal for literal in ['CPI-W','inpatient hospital','tables','PDF','text version'] if literal.lower() in lower]
    return dict(release_date=day.isoformat(),printed_time=f'{clock.group(1)}:{clock.group(2)}',
        printed_timezone=clock.group(3),printed_release_date=parsed_date.isoformat(),usdl=usd.group(0),
        correction_notice_present=bool(notice),correction_notice_sha256=sha(notice.encode()) if notice else None,
        reissued_literal_present='reissued' in lower or 're-issued' in lower,
        correction_scope_literals=scope,
        explicit_text_original_correct_literal=('correct as originally published' in lower and ('text' in lower)),
        first_print_headline_proven=False,readiness='pending_independent_positive_proof',
        headline_numeric_values_parsed=0,historical_availability_mask_created=False)


def fetch_metadata(url):
    # HARD filter before any HTTP request; filename reference-year is never enough.
    day=release_date(url);record=dict(url=url,release_date=day.isoformat(),retrieved_at=datetime.now(timezone.utc).isoformat())
    try:
        response=requests.get(url,timeout=45);record['http_status']=response.status_code
        record['final_url']=response.url;record['artifact_sha256']=sha(response.content)
        record['content_type']=response.headers.get('Content-Type')
        if response.status_code!=200:
            record.update(status='access_blocked',block_reason=f'HTTP{response.status_code}');return record
        if 'html' not in response.headers.get('Content-Type','').lower():raise ValueError('HTML metadata collector does not parse PDF or other formats')
        record.update(header_metadata(response.text,url),status='metadata_collected')
    except (requests.RequestException,ValueError) as error:
        # Never print response bodies or CPI numbers in error handling.
        record.update(status='blocked_or_unparsed',block_reason=type(error).__name__,detail=str(error) if isinstance(error,ValueError) else 'network_read_failed')
    return record


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--sample-dates',nargs='+',default=DEFAULT_DATES)
    args=parser.parse_args();dates=[date.fromisoformat(s) for s in args.sample_dates]
    if any(not START<=d<=END for d in dates):raise ValueError('Sample outside release-date budget')
    if len(dates)>6:raise ValueError('Metadata sample scope only; no exhaustive fetch authorized')
    destination=ROOT/OUTPUT
    if destination.exists():raise FileExistsError('Immutable metadata inventory already exists')
    urls={};index_info={}
    try:
        index=requests.get(INDEX,timeout=45)
        index_info=dict(index_http_status=index.status_code,index_sha256=sha(index.content))
        if index.status_code==200:urls=inventory(index.text)
        else:index_info['index_block_reason']=f'HTTP{index.status_code}'
    except requests.RequestException:
        index_info=dict(index_http_status=None,index_sha256=None,index_block_reason='network_read_failed')
    samples=[]
    for day in dates:
        url=urls.get(day.isoformat())
        if url is None:
            url=f'https://www.bls.gov/news.release/archives/cpi_{day.strftime("%m%d%Y")}.htm'
        samples.append(fetch_metadata(url))
    result=dict(version='cpi_release_metadata_v51',source_index=INDEX,**index_info,
        retrieved_at=datetime.now(timezone.utc).isoformat(),release_date_budget=[START.isoformat(),END.isoformat()],
        inventory_release_count=len(urls),inventory_urls=urls,sample_records=samples,
        global_candidate_readiness='PENDING_ALL_FIRST_PRINTS_NOT_PROVEN',
        global_gate_only=True,retrospective_day_quarantine_forbidden=True,
        first_prints_globally_verified=False,headline_numeric_values_parsed=0,features_built=0,
        historical_masks_created=0,fits=0,predictive_scores=0,NQ_price_rows_read=0,final_NQ_opened=False,
        rights_source='https://www.bls.gov/opub/copyright-information.htm',
        contract='docs/CPI_HEADLINE_PIT_SOURCE_CONTRACT_V51.md',
        code='scripts/collect_cpi_release_metadata_v51.py',code_sha256=sha(Path(__file__).read_bytes()))
    destination.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['version','inventory_release_count','global_candidate_readiness',
        'headline_numeric_values_parsed','features_built','historical_masks_created','fits','predictive_scores']},indent=2))


if __name__=='__main__':main()
