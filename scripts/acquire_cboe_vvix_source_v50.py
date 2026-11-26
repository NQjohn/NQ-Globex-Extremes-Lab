"""Personal noncommercial CSV date/header feasibility; no numerical price parsing."""
import csv,hashlib,io,json,sys,subprocess
from collections import Counter
from datetime import datetime,date,timedelta,timezone
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
URL='https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VVIX_History.csv'
TERMS='https://www.cboe.com/terms/'
HISTORICAL_PAGE='https://www.cboe.com/tradable-products/vix/vix-historical-data'
DEST='data/raw/public_cboe_v50/VVIX_2016_2024.csv'
OUTPUT='data/manifests/cboe_vvix_source_v50.json'
START=date(2016,1,1);END=date(2024,12,31)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def filter_dates(raw):
    """Parse DATE only; numeric cells remain unparsed strings and stay private."""
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
    header=next(reader)
    if header!=['DATE','VVIX']:raise ValueError('Unexpected official VVIX CSV header')
    retained=[];dates=[];outside=0;blank=0
    for row in reader:
        if not row or not any(row):blank+=1;continue
        observation=None
        for pattern in ['%m/%d/%Y','%Y-%m-%d']:
            try:observation=datetime.strptime(row[0].strip(),pattern).date();break
            except ValueError:pass
        if observation is None:raise ValueError('Unparseable source DATE')
        if observation<START or observation>END:outside+=1;continue
        # No numeric parsing anywhere, including after the date fence.
        if len(row)!=len(header):raise ValueError('Malformed retained CSV row')
        dates.append(observation);retained.append(row)
    if not dates or len(set(dates))!=len(dates):raise ValueError('Empty or duplicated retained dates')
    if dates!=sorted(dates):raise ValueError('Retained dates not chronological')
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(header);writer.writerows(retained)
    return stream.getvalue().encode(),header,dates,dict(out_of_budget_rows_discarded=outside,blank_rows=blank,
        retained_missing_value_cells=sum(r[1].strip().upper() in ('','.','NA','N/A','NAN') for r in retained))


def metadata(raw,response_headers=None):
    filtered,header,dates,extras=filter_dates(raw);observed=set(dates)
    weekdays=[];day=START
    while day<=END:
        if day.weekday()<5:weekdays.append(day)
        day+=timedelta(days=1)
    gaps=Counter((b-a).days for a,b in zip(dates,dates[1:]))
    absent=[d for d in weekdays if d not in observed]
    result=dict(headers=header,date_field='DATE',value_identity='Cboe VVIX Index',
        retained_start=dates[0].isoformat(),retained_end=dates[-1].isoformat(),retained_rows=len(dates),
        rows_by_year=dict(sorted(Counter(str(d.year) for d in dates).items())),
        duplicate_dates=0,dates_monotonic=True,weekend_rows=sum(d.weekday()>=5 for d in dates),
        consecutive_observation_calendar_day_gap_histogram=dict(sorted(gaps.items())),
        weekday_reference_dates=len(weekdays),weekday_reference_dates_absent=len(absent),
        weekday_reference_absent_by_year=dict(sorted(Counter(str(d.year) for d in absent).items())),
        gap_interpretation='Weekday reference includes Cboe holidays; absences are NOT certified missing exchange observations',
        numerical_cells_parsed=0,numerical_statistics_calculated=0,**extras)
    return filtered,result


def main():
    # Authorization is the explicit limited personal noncommercial research task.
    ignored=subprocess.run(['git','check-ignore','--',DEST],cwd=ROOT,capture_output=True,text=True)
    if ignored.returncode!=0:raise ValueError('Private filtered destination must be Git-ignored')
    if (ROOT/OUTPUT).exists():raise FileExistsError('Immutable acquisition manifest already exists')
    response=requests.get(URL,timeout=60);response.raise_for_status()
    if 'csv' not in response.headers.get('Content-Type','').lower():raise ValueError('Expected public CSV content type')
    filtered,audit=metadata(response.content,response.headers)
    retrieved=datetime.now(timezone.utc).isoformat()
    manifest=dict(version='cboe_vvix_source_v50',source=URL,final_source_url=response.url,
        historical_source_page=HISTORICAL_PAGE,terms_url=TERMS,retrieved_at=retrieved,
        usage_scope='explicitly_authorized_personal_noncommercial_view_download_only',
        commercial_or_production_use_authorized=False,raw_redistribution_authorized=False,
        http_status=response.status_code,content_type=response.headers.get('Content-Type'),
        etag=response.headers.get('ETag'),last_modified=response.headers.get('Last-Modified'),
        downloaded_bytes=len(response.content),downloaded_bytes_sha256=sha(response.content),
        download_sha_note='Full transport bytes hash only; out-of-budget numeric cells never parsed or retained',
        output=DEST,output_sha256=sha(filtered),retained_date_budget=[START.isoformat(),END.isoformat()],
        raw_filtered_output_private=True,raw_filtered_output_git_ignored=True,
        date_filter_before_any_numeric_parsing=True,out_of_budget_values_printed=0,
        attribution='Source: Cboe Global Markets; Cboe VVIX Index; copyright and other rights retained by Cboe',
        archived_publication_receipts_available=False,historical_vintages_certified=False,
        candidate_availability_convention='observation_date+2BDay at18hAmerica/New_York is an assumption, not vintage/publication certification',
        NQ_price_rows_read=0,final_NQ_opened=False,features_built=0,fits=0,predictive_scores=0,
        code='scripts/acquire_cboe_vvix_source_v50.py',code_sha256=sha(Path(__file__).read_bytes()),**audit)
    destination=ROOT/DEST;destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.exists():
        if destination.read_bytes()!=filtered:raise FileExistsError('Immutable private filtered CSV differs')
    else:destination.write_bytes(filtered)
    (ROOT/OUTPUT).write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    # Metadata only; no source numerical observation is printed.
    print(json.dumps({k:manifest[k] for k in ['version','headers','retained_start','retained_end','retained_rows',
        'rows_by_year','duplicate_dates','retained_missing_value_cells','weekday_reference_dates_absent',
        'consecutive_observation_calendar_day_gap_histogram','output_sha256','numerical_cells_parsed','features_built','fits','predictive_scores']},indent=2))


if __name__=='__main__':main()
