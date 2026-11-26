"""Independent documentary source audit. Synthetic until separately frozen.

No producer parser/resolver imports, PolicyEvent objects, market cache or model.
"""
from datetime import date, datetime, time, timedelta
from fractions import Fraction
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo('America/New_York')
PROTOCOL = 'docs/FED_POLICY_GLOBAL_SOURCE_AUDIT_V54_PROTOCOL.md'
SCRIPT = 'scripts/audit_fed_source_v54.py'
TESTS = 'tests/test_audit_fed_source_v54.py'
PRIVATE = 'data/processed/fed_source_candidate_versions_v54.json'
PUBLIC = 'data/manifests/fed_source_independent_proof_v54.json'
HTML = 'data/processed/fed_primary_candidates_2016_2024_v54r1_comparator_R2.json'
HTML_PUBLIC = 'data/manifests/fed_primary_extraction_2016_2024_v54r1_comparator_R2.json'
PDF = 'data/processed/fed_pdf_text_r2_candidates_v54.json'
PDF_PUBLIC = 'data/manifests/fed_pdf_text_r2_extraction_v54.json'
FORMAT = 'data/manifests/fed_policy_version_pdf_format_review_v54.json'
INVENTORY = 'data/manifests/fed_statement_url_inventory_2016_2024_v54.json'
SCOPE = 'data/manifests/fed_ancillary_scope_reconciliation_v54.json'
CORRECTIONS = 'data/manifests/fed_policy_correction_discovery_v54.json'
MIDNIGHTS = 'data/manifests/cpi_required_midnights_v51.json'
BINDINGS = {
 'data/manifests/fed_source_audit_masked_leadins_v54.json':'ec65f366938924ae7ccebdb149bec197e8da10a99b54861e6220e5429f683592',
 HTML:'5076bdd46d90a7002c6d33c29400dabeb624ea7b6ed9ca923396883bcc6a5c18',
 HTML_PUBLIC:'339749798c9431c919ff9282e10f9c1504212dc213f6e75c9a847ee439928730',
 PDF:'afc1c50450459c999b3e6fac78028f83ffb94a82957fd22f3d2ec3acee0ec7de',
 PDF_PUBLIC:'f3b494a5f99b76ab54c4ca865819679bf86323c3954da133e2364476ee4cca9d',
 FORMAT:'239c225c2085500e5e04a700af05e33f61418ee2bcedc18bbd45669db55f52c9',
 INVENTORY:'7068f0850c4e57bba411c390e45a18da9898331a739bf566346acfd4b99b87cd',
 'data/manifests/fed_statement_url_inventory_2016_2019_v54.json':'79f89ca62b5c8794bd5f0087e6f51c7ac7994df55a79e229c7dd17dd519b54e4',
 'data/manifests/fed_statement_url_inventory_2020_2024_v54.json':'eccd68c2102000591961a374d3d1060ccfafb78a2e116a003781258ee6175cd0',
 SCOPE:'552363659a02349e86f1cfe186d8f6a386caeff50536af90bac2f03550b4bbaf',
 CORRECTIONS:'504582512778e3ad1b5e73720a24502d117fff09443c36ccaa4d27bf20e9cfb1',
 MIDNIGHTS:'c19b0288e286c4d044e1d5f6b6a7b01a8817264709967d4bc6295ef14bd7980d',
}
V8_SHA = '0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
MONTHS = 'January February March April May June July August September October November December'.split()
DATE = r'(?:'+'|'.join(MONTHS)+r')\s+\d{1,2},\s+\d{4}'
NUMBER = r'\d+(?:[-\u2011]\d+/\d+|/\d+|\.\d+)?'
POSITIVE_PREFIXES = ('Given the economic outlook, the Committee decided to maintain', 'Against this backdrop, the Committee decided to maintain', 'In view of realized and expected labor market conditions and inflation, the Committee decided to raise', 'In view of realized and expected labor market conditions and inflation, the Committee decided to maintain', 'Consistent with its statutory mandate, the Committee seeks to foster maximum employment and price stability. In support of these goals, the Committee decided to maintain', 'Consistent with its statutory mandate, the Committee seeks to foster maximum employment and price stability. In light of the implications of global developments for the economic outlook as well as muted inflation pressures, the Committee decided to lower', 'In connection with these plans, the Federal Open Market Committee voted unanimously to authorize and direct', 'Consistent with its statutory mandate, the Committee seeks to foster maximum employment and price stability. The Committee decided to maintain', 'The fundamentals of the U.S. economy remain strong. However, the coronavirus poses evolving risks to economic activity. In light of these risks and in support of achieving its maximum employment and price stability goals, the Federal Open Market Committee decided today to lower', 'Consistent with its statutory mandate, the Committee seeks to foster maximum employment and price stability. The effects of the coronavirus will weigh on economic activity in the near term and pose risks to the economic outlook. In light of these developments, the Committee decided to lower', 'In connection with these plans, the Committee voted unanimously to authorize and direct', 'The ongoing public health crisis will weigh heavily on economic activity, employment, and inflation in the near term, and poses considerable risks to the economic outlook over the medium term. In light of these developments, the Committee decided to maintain', 'The path of the economy will depend significantly on the course of the virus. The ongoing public health crisis will weigh heavily on economic activity, employment, and inflation in the near term, and poses considerable risks to the economic outlook over the medium term. In light of these developments, the Committee decided to maintain', 'The Committee decided to keep', 'The Committee seeks to achieve maximum employment and inflation at the rate of # percent over the longer run. In support of these goals, the Committee decided to keep', 'The Committee seeks to achieve maximum employment and inflation at the rate of # percent over the longer run. With appropriate firming in the stance of monetary policy, the Committee expects inflation to return to its # percent objective and the labor market to remain strong. In support of these goals, the Committee decided to raise', 'The Committee seeks to achieve maximum employment and inflation at the rate of # percent over the longer run. In support of these goals, the Committee decided to raise', 'The Committee seeks to achieve maximum employment and inflation at the rate of # percent over the longer run. In support of these goals, the Committee decided to maintain', 'In support of its goals, the Committee decided to maintain', 'In light of the progress on inflation and the balance of risks, the Committee decided to lower', 'In support of its goals, the Committee decided to lower')
PDF_URLS = {'https://www.federalreserve.gov/monetarypolicy/files/monetary20180131a1.pdf':date(2018,1,31),
            'https://www.federalreserve.gov/monetarypolicy/files/monetary20191011a1.pdf':date(2019,10,11)}


def sha(blob): return hashlib.sha256(blob).hexdigest()
def load(path): return json.loads((ROOT/path).read_bytes())
def named_day(text):
    return datetime.strptime(' '.join(text.split()), '%B %d, %Y').date()
def admission(day): return datetime.combine(day+timedelta(days=1),time(),NY)


def rational(token):
    """Independent spelling; exact Fraction arithmetic is shared mathematics."""
    if not isinstance(token,str) or not re.fullmatch(NUMBER,token):
        raise ValueError('Unsupported unrepaired rational literal')
    parts=re.split('[-\u2011]',token)
    if len(parts)==2:
        part=Fraction(parts[1])
        if not 0 < part < 1: raise ValueError('Improper mixed fraction')
        return Fraction(parts[0])+part
    return Fraction(token)


def checked_pair(low,high):
    result=rational(low),rational(high)
    if not 0<=result[0]<result[1]: raise ValueError('Invalid target pair')
    return result


def observed_day(url,allowlist):
    if url not in allowlist: raise ValueError('Unobserved source URL')
    if url in PDF_URLS: return PDF_URLS[url]
    m=re.fullmatch(r'https://www\.federalreserve\.gov/newsevents/pressreleases/monetary(\d{8})a\.htm',url)
    if not m: raise ValueError('Invalid primary source identity')
    day=datetime.strptime(m[1],'%Y%m%d').date()
    if not date(2016,1,1)<=day<=date(2024,12,31):raise ValueError('Reserve/date budget')
    return day


def rendered(snapshot,url,pdf=False):
    if not isinstance(snapshot,str) or not snapshot.splitlines() or not snapshot.splitlines()[0].endswith('('+url+')'):
        raise ValueError('Exact tool source preamble required')
    total=re.findall(r'Total lines: (\d+)',snapshot)
    pattern=r'^L(\d+)@P(\d+)(?:-(\d+))?: ?(.*)$' if pdf else r'^L(\d+): ?(.*)$'
    raw=re.findall(pattern,snapshot,re.M)
    if len(total)!=1 or [int(r[0]) for r in raw]!=list(range(int(total[0]))):raise ValueError('Incomplete linear coverage')
    rows=[]
    for r in raw:
        if pdf:
            start=int(r[1]);end=int(r[2]) if r[2] else start
            if not start<=end<=start+1:raise ValueError('Invalid PDF span')
            rows.append({'line':int(r[0]),'start_page':start,'end_page':end,'text':r[3]})
        else:rows.append({'line':int(r[0]),'text':r[1]})
    if pdf:
        count=re.findall(r'Number of pages: (\d+)',snapshot)
        expected=4 if url.endswith('20180131a1.pdf') else 2
        if count!=[str(expected)] or snapshot.count('Content type: application/pdf;')!=1:raise ValueError('PDF metadata')
        if {p for r in rows for p in range(r['start_page'],r['end_page']+1)}!=set(range(expected)):raise ValueError('Missing PDF page')
        if any(a['end_page']>b['start_page'] for a,b in zip(rows,rows[1:])):raise ValueError('Backward PDF spans')
    return rows


def joined(rows):
    text=''; offsets=[]
    for row in rows:
        normalized=' '.join(row['text'].split())
        offsets.append((len(text),len(text)+len(normalized),row))
        text+=normalized+' '
    return text,offsets


def top_level_context(text, position, offsets):
    """Preserve whole quotation context, never reset at a sentence period."""
    curly=0;ascii_quote=False
    for char in text[:position]:
        if char=='\u201c':curly+=1
        elif char=='\u201d':curly=max(curly-1,0)
        elif char=='"':ascii_quote=not ascii_quote
    if curly or ascii_quote:raise ValueError('Target actor lies inside outer quotation')
    row=next((r for lo,hi,r in offsets if lo<=position<hi),None)
    if row is None or row['text'].lstrip().startswith('>'):raise ValueError('Blockquoted target actor')


def positive_paragraph(text, actor_start, prefix_end, offsets):
    """Require a complete observed positive lead-in, not an embedded claim.

    Earlier inflation-goal digits are masked ONLY for format-prefix identity;
    target literals occur after prefix_end and never pass through this mask.
    A PDF prefix may span lines but must start at a rendered line boundary.
    """
    top_level_context(text,actor_start,offsets)
    for index,(lo,_,_) in enumerate(offsets):
        if lo>actor_start:break
        candidate=' '.join(text[lo:prefix_end].split())
        masked=re.sub(r'\d','#',candidate).casefold()
        if masked in {p.casefold() for p in POSITIVE_PREFIXES}:
            preceding=text[:lo].rstrip()
            if preceding:
                token=preceding.rsplit(None,1)[-1]
                if (not preceding.endswith('.') or len(preceding)<2 or preceding[-2].isdigit()
                        or re.fullmatch(r'(?:[A-Za-z]\.){2,}|(?:Mr|Mrs|Ms|Dr|Prof|Inc|Ltd|etc|e\.g|i\.e)\.',token,re.I)):
                    raise ValueError('Positive lead-in lacks genuine sentence/body boundary')
                top_level_context(text,len(preceding)-1,offsets)
            if index:
                prior=[]
                for _,_,row in reversed(offsets[:index]):
                    if not row['text'].strip():break
                    prior.append(' '.join(row['text'].split()))
                if prior:
                    # A wrapped line is not a paragraph boundary. A positive
                    # prefix cannot complete an unfinished/negated narration.
                    if not prior[0].rstrip().endswith('.'):
                        raise ValueError('Positive anchor follows unfinished paragraph context')
                    context=' '.join(reversed(prior))
                    if re.search(r'\b(?:false|denied|historical|quotation|hypothetical|not true|did not|never decided)\b',context,re.I):
                        raise ValueError('Negative/historical whole-paragraph context')
            return
    raise ValueError('No complete positive top-level paragraph anchor')


def unique_records(records,expected,key='url'):
    ids=[r[key] for r in records]
    if len(ids)!=len(expected) or len(set(ids))!=len(ids) or set(ids)!=set(expected):
        raise ValueError('Exact complete unique source identity set required')


def required_graph(rows,source_binding):
    if source_binding.get('data/processed/market_math_examples_v8.json')!=V8_SHA or len(rows)!=2065:
        raise ValueError('Required graph metadata binding/count')
    keys=[(r['session'],cutoff_stamp(r['session'],r['cutoff']).isoformat()) for r in rows]
    if (len(set(keys))!=2065 or len({s for s,_ in keys})!=2065 or keys!=sorted(keys)
            or any(s<'2017-01-01' or s>'2024-12-31' for s,_ in keys)
            or sum(s<'2019-01-01' for s,_ in keys)!=514
            or sum(s>='2019-01-01' for s,_ in keys)!=1551):
        raise ValueError('Canonical2065 unique chronological NY keys with514/1551 split required')
    return keys


def independent_target(snapshot,url,allowlist):
    """Inspect positive primary clauses independently of producer functions."""
    day=observed_day(url,allowlist);pdf=url in PDF_URLS
    rows=rendered(snapshot,url,pdf)
    if pdf:
        headers=[]
        for r in rows:
            headers += [(r,m) for m in re.finditer(r'For release at (\d{1,2}(?::\d{2})?) (a\.m\.|p\.m\.) (EST|EDT) ('+DATE+')',r['text'])]
        if len(headers)!=(4 if day.year==2018 else 1):raise ValueError('Printed PDF headers')
        first_header=headers[0][0]
        expected_first=0 if day.year==2018 else 1
        if (first_header['line'],first_header['start_page'],first_header['end_page'])!=(expected_first,0,0):
            raise ValueError('Printed PDF first-header locator identity')
        expected_clock=('2','p.m.','EST') if day.year==2018 else ('11:00','a.m.','EDT')
        for _,m in headers:
            if named_day(m[4])!=day or m.groups()[:3]!=expected_clock:raise ValueError('PDF release day/clock mismatch')
        if day.year==2018:
            boundaries=[r for r in rows if r['text']=='Decisions Regarding Monetary Policy Implementation']
            if len(boundaries)!=1 or boundaries[0]['start_page']!=2:raise ValueError('Primary/implementation separation')
            if not snapshot.startswith('Federal Reserve issues FOMC statement ('):raise ValueError('Primary catalog identity')
            rows=[r for r in rows if r['end_page']<2 and r['line']<boundaries[0]['line']]
            rows=[r for r in rows if r['line']>0]
        else:
            titles=[r for r in rows if r['text']=='Statement Regarding Monetary Policy Implementation']
            if len(titles)!=1 or (titles[0]['line'],titles[0]['start_page'],titles[0]['end_page'])!=(2,0,0):
                raise ValueError('Unique technical primary title')
            if any('Decisions Regarding Monetary Policy Implementation' in r['text'] for r in rows):
                raise ValueError('Unexpected separate implementation section')
            rows=[r for r in rows if r['line']>2]
    else:
        press=[i for i,r in enumerate(rows) if r['text']=='## Press Release']
        titles=[i for i,r in enumerate(rows) if r['text'].startswith('### ')]
        if len(press)!=1 or len(titles)!=1 or press[0]>=titles[0]:raise ValueError('HTML primary header order')
        if rows[titles[0]]['text'][4:] not in {'Federal Reserve issues FOMC statement','Statement Regarding Monetary Policy Implementation'}:raise ValueError('Primary title')
        dates=[r['text'] for r in rows[press[0]+1:titles[0]] if re.fullmatch(DATE,r['text'])]
        if len(dates)!=1 or named_day(dates[0])!=day:raise ValueError('Printed HTML release day')
        body=rows[titles[0]+1:]
        clocks=[i for i,r in enumerate(body) if re.fullmatch(r'For release at \d{1,2}(?::\d{2})? (?:a\.m\.|p\.m\.) (?:EST|EDT)',r['text'])]
        ends=[i for i,r in enumerate(body) if r['text'].startswith(('Last Update:','###### Board of Governors'))]
        if len(clocks)!=1 or not ends or min(ends)<=clocks[0]:raise ValueError('Release clock/footer')
        clock=re.fullmatch(r'For release at (\d{1,2})(?::(\d{2}))? (a\.m\.|p\.m\.) (EST|EDT)',body[clocks[0]]['text'])
        hour=int(clock[1]);minute=int(clock[2] or 0)
        if not 1<=hour<=12 or not 0<=minute<=59:raise ValueError('Invalid release clock')
        local=datetime.combine(day,time(hour%12+(12 if clock[3]=='p.m.' else 0),minute),NY)
        if local.tzname()!=clock[4]:raise ValueError('Clock timezone/date mismatch')
        rows=body[clocks[0]+1:min(ends)]
    text,offsets=joined(rows)
    before_vote=text.split('Voting',1)[0]
    # Independent two-stage decision recognition: identify the Committee action,
    # then bind the federal-funds range immediately in that same clause.
    actor=r'(?:the Federal Open Market Committee|the Committee)'
    decision=actor+r' decided(?: today)? to (?:raise|lower|maintain|keep) the target range for the federal funds rate (?:by '+NUMBER+r' percentage points?,? )?(?:to|at) ('+NUMBER+') to ('+NUMBER+r') percent\b'
    routes=[]
    for m in re.finditer(decision,before_vote,re.I):
        action_end=m.start()+re.search(r'\bthe target range\b',m[0],re.I).start()
        positive_paragraph(text,m.start(),action_end,offsets)
        prefix=before_vote[:m.start()].rsplit('.',1)[-1]
        if any(c in prefix for c in ('>','"','\u201c')):raise ValueError('Quoted decision excluded')
        routes.append((checked_pair(m[1],m[2]),'operative',m.start(),m.end(),None))
    auth=actor+r' voted(?: unanimously)? to authorize and direct the Federal Reserve Bank of New York, until instructed otherwise, to execute transactions in the System Open Market Account in accordance with the following domestic policy directive:'
    authorizations=list(re.finditer(auth,text,re.I))
    if len(authorizations)>1:raise ValueError('Duplicate authorization')
    for a in authorizations:
        prefix_end=a.start()+re.search(r'\bauthorize and direct\b',a[0],re.I).end()
        positive_paragraph(text,a.start(),prefix_end,offsets)
        quote=re.match(r'\s*(?:>\s*)?["\u201c](.*?)["\u201d]',text[a.end():],re.S)
        if not quote:raise ValueError('Missing complete immediately attached directive quote')
        directive=r'^Effective ('+DATE+r'), the Federal Open Market Committee directs the Desk to undertake open market operations as necessary to maintain the federal funds rate in a target range of ('+NUMBER+') to ('+NUMBER+r') percent\b'
        targets=list(re.finditer(directive,quote[1],re.I))
        if len(targets)!=1 or len(re.findall('maintain the federal funds rate in a target range',quote[1],re.I))!=1:raise ValueError('Directive target identity')
        m=targets[0];start=a.end()+quote.start(1)+m.start()
        routes.append((checked_pair(m[2],m[3]),'authorized_directive',start,start+len(m[0]),named_day(m[1])))
    if not routes or len([r for r in routes if r[1]=='operative'])>1 or any(r[0]!=routes[0][0] for r in routes):raise ValueError('Missing/ambiguous/disagreeing positive target clauses')
    return {'announcement_date':day,'pair':routes[0][0],
            'routes':[{'kind':kind,'effective_date':effective,
                'locators':[{k:v for k,v in row.items() if k!='text'} for lo,hi,row in offsets if lo<end and hi>start]}
                for _,kind,start,end,effective in routes], 'source_url':url}


def cutoff_stamp(session,cutoff):
    if isinstance(cutoff,str):
        # datetime.fromisoformat silently truncates beyond microseconds. Reject
        # every nonzero fractional time digit BEFORE that conversion.
        time_text=re.split('[T ]',cutoff,maxsplit=1)[-1]
        if any(any(c!='0' for c in digits) for digits in re.findall(r'[.,](\d+)',time_text)):
            raise ValueError('Exact midnight fractional precision required')
    elif getattr(cutoff,'nanosecond',0):
        raise ValueError('Exact midnight nanosecond precision required')
    stamp=datetime.fromisoformat(cutoff) if isinstance(cutoff,str) else cutoff
    if not isinstance(stamp,datetime) or stamp.tzinfo is None:raise ValueError('Aware cutoff required')
    local=stamp.astimezone(NY)
    if local.year>=2025 or str(session)>= '2025-01-01':raise ValueError('Final reserve remains closed')
    if local.time().replace(tzinfo=None)!=time() or local.date().isoformat()!=session:raise ValueError('NY civil midnight/session')
    return local


def reconstruct(versions,session,cutoff):
    """Plain metadata versions; eligible payloads only, never PolicyEvent."""
    cut=cutoff_stamp(session,cutoff); selected={}
    for v in versions:
        event=v['event_date']
        if admission(event)>cut:continue
        announced=v['announcement_date']
        if event<announced:raise ValueError('Version precedes announcement')
        old=selected.get(announced)
        if old is None or event>old['event_date']:selected[announced]=v
        elif event==old['event_date']:raise ValueError('Unordered terminal-day versions')
    if not selected:raise ValueError('No announced policy')
    chosen=[selected[k] for k in sorted(selected)]
    prior=None;changed=None
    for v in chosen:
        pair=v['payload']()
        if not isinstance(pair,tuple) or len(pair)!=2 or any(not isinstance(x,Fraction) for x in pair) or not 0<=pair[0]<pair[1]:raise ValueError('Unknown/invalid eligible target')
        if prior is not None and pair!=prior:changed=v['announcement_date']
        prior=pair
    if changed is None:raise ValueError('Actual pair-change seed unknown')
    active=chosen[-1];latest=max(v['event_date'] for v in chosen)
    return {'session':session,'cutoff':cut.isoformat(),'active_id':active['id'],
            'announcement_date':active['announcement_date'],'active_version_event_date':active['event_date'],
            'upper_pct':prior[1],'change_date':changed,'age':(cut.date()-changed).days,
            'active_target_available_at':admission(active['event_date']),
            'evidence_latest_event_date':latest,'available_at':admission(latest)}


def preflight(freeze):
    if not isinstance(freeze,str) or not re.fullmatch('[0-9a-f]{40}',freeze):raise ValueError('New full reviewed freeze required')
    for path in (SCRIPT,TESTS,PROTOCOL):
        if (ROOT/path).read_bytes()!=subprocess.check_output(['git','show',freeze+':'+path],cwd=ROOT):raise ValueError('Frozen audit code/protocol mismatch')
    for path,digest in BINDINGS.items():
        if sha((ROOT/path).read_bytes())!=digest:raise ValueError('Bound audit input mismatch: '+path)
    if any((ROOT/p).exists() for p in (PRIVATE,PUBLIC)):raise FileExistsError('Preserve source audit attempt')


def capture(record,path_key='capture_file'):
    path=record[path_key];blob=(ROOT/path).read_bytes()
    if sha(blob)!=record['wrapper_sha256']:raise ValueError('Wrapper mismatch: '+path)
    wrapper=json.loads(blob);text=wrapper['result']
    if sha(text.encode())!=record['decoded_string_sha256'] or wrapper.get('url')!=record['url']:raise ValueError('Decoded/source identity mismatch')
    return text


def candidate_ledger(freeze):
    """Authorized only after a NEW freeze; always emits global False."""
    preflight(freeze)
    inventory=load(INVENTORY)['rows'];allow={r['primary_candidate_url'] for r in inventory}|set(PDF_URLS)
    html_ids={r['primary_candidate_url'] for r in inventory}
    unique_records(inventory,html_ids,'primary_candidate_url')
    if len(inventory)!=75 or len(allow)!=77:raise ValueError('Complete observed75 identities required')
    emergency={'https://www.federalreserve.gov/newsevents/pressreleases/monetary'+d+'a.htm' for d in ('20200303','20200315','20200323')}
    if not emergency<=allow:raise ValueError('Actual March2020 public emergency dates missing')
    producer_records=load(HTML)['records']
    unique_records(producer_records,html_ids)
    if any(r['status']!='parsed' for r in producer_records):raise ValueError('Every HTML source must be accepted')
    produced={r['url']:r['parsed'] for r in producer_records}
    records=load(HTML_PUBLIC)['records'];scope=load(SCOPE)
    unique_records(records,html_ids)
    if any(r['status']!='parsed' for r in records):raise ValueError('Complete accepted HTML public proof required')
    unique_records(scope['main_statement_notice_reconciliation']['records'],html_ids)
    if len(records)!=75 or set(produced)!={r['primary_candidate_url'] for r in inventory}:raise ValueError('All75 HTML identities')
    notices={r['url']:r for r in scope['main_statement_notice_reconciliation']['records']}
    if set(notices)!=set(produced):raise ValueError('Notice inventory coverage')
    versions=[];fields=[];errors=[];independent={}
    formats=load(FORMAT);updates={r['url']:r for r in formats['html_update_cases']}
    for row in records:
        try:
            text=capture(row);target=independent_target(text,row['url'],allow);p=produced[row['url']]
            if target['pair']!=tuple(Fraction(p[k]) for k in ('target_lower_pct','target_upper_pct')):raise ValueError('Independent HTML target disagreement')
            if p['initial_announcement_date']!=str(target['announcement_date']):raise ValueError('HTML initial date disagreement')
            independent[row['url']]=target
            actual_notice=[{'line':int(n),'text':t} for n,t in re.findall(r'^L(\d+): ?(.*)$',text,re.M) if re.search('NOTE|correct|revis|Last Update:',t,re.I)]
            if any(notices[row['url']][k]!=row[k] for k in ('wrapper_sha256','decoded_string_sha256')):raise ValueError('Notice source hash disagreement')
            notice_meta=notices[row['url']]['notices']
            if [n['line'] for n in actual_notice]!=[n['line'] for n in notice_meta]:raise ValueError('Notice line reconciliation')
            day=target['announcement_date'];event=date.fromisoformat(updates[row['url']]['last_update_date']) if row['url'] in updates else day
            last_updates=[named_day(n['text'].split('Last Update:',1)[1].strip()) for n in actual_notice if n['text'].startswith('Last Update:')]
            if last_updates != [event]:raise ValueError('Unreconciled HTML update version date')
            versions.append({'id':'HTML:'+str(day),'announcement_date':day,'event_date':event,'pair':target['pair'],'source_url':row['url'],'routes':target['routes']})
            fields.append({'url':row['url'],'positive_identity_and_pair':True,'route_kinds':[r['kind'] for r in target['routes']]})
        except Exception as exc:errors.append({'url':row['url'],'error':type(exc).__name__+': '+str(exc)})
    pdf_records=load(PDF)['records']
    unique_records(pdf_records,set(PDF_URLS))
    pdf_public_records=load(PDF_PUBLIC)['records']
    unique_records(pdf_public_records,set(PDF_URLS))
    if any(r['status']!='pair_agrees_pending_independent_proof' for r in pdf_records+pdf_public_records):raise ValueError('Complete PDF comparison attempts required')
    unique_records(formats['supplemental_primary_documents'],set(PDF_URLS))
    pdf_produced={r['url']:r for r in pdf_records}
    for row in formats['supplemental_primary_documents']:
        try:
            text=capture(row,'capture');target=independent_target(text,row['url'],allow)
            corresponding=next(u for u in updates if date.fromisoformat(updates[u]['announcement_date'])==target['announcement_date'])
            p=pdf_produced[row['url']]['parsed_pdf']
            if p['url']!=row['url'] or p['initial_announcement_date']!=str(target['announcement_date']):raise ValueError('PDF producer source/date identity')
            if target['pair']!=independent[corresponding]['pair'] or target['pair']!=tuple(Fraction(p[k]) for k in ('target_lower_pct','target_upper_pct')):raise ValueError('Independent PDF/BOTH HTML pair disagreement')
            day=target['announcement_date'];versions.append({'id':'PDF:'+str(day),'announcement_date':day,'event_date':day,'pair':target['pair'],'source_url':row['url'],'routes':target['routes']})
            fields.append({'url':row['url'],'positive_identity_and_pair':True,'route_kinds':[r['kind'] for r in target['routes']]})
        except Exception as exc:errors.append({'url':row['url'],'error':type(exc).__name__+': '+str(exc)})
    # Review scope evidence as positive classifications, never absence claims.
    if len(scope['requested_observations'])!=38 or len(scope['supplemental_early_observations'])!=10:errors.append({'scope':'incomplete ancillary observations'})
    for r in scope['capture_registry']:
        try:
            blob=(ROOT/r['path']).read_bytes()
            if sha(blob)!=r['wrapper_sha256'] or sha(json.loads(blob)['result'].encode())!=r['decoded_string_sha256']:raise ValueError('Ancillary raw hash')
        except Exception as exc:errors.append({'scope_capture':r['path'],'error':str(exc)})
    if any(r['eligible_as_primary_target_statement'] is not False for r in scope['requested_observations']):errors.append({'scope':'unknown ancillary eligibility'})
    correction=load(CORRECTIONS)
    correction_blob=(ROOT/correction['capture_file']).read_bytes()
    if sha(correction_blob)!=correction['wrapper_sha256'] or sha(json.loads(correction_blob)['result'].encode())!=correction['decoded_string_sha256']:
        errors.append({'corrections':'Discovery raw hash mismatch'})
    mid=load(MIDNIGHTS)
    keys=required_graph(mid['rows'],mid['source_sha256'])
    expected_versions={'HTML:'+str(observed_day(u,allow)) for u in html_ids}|{'PDF:'+str(d) for d in PDF_URLS.values()}
    if len(versions)!=77 or {v['id'] for v in versions}!=expected_versions or len({v['id'] for v in versions})!=77:
        errors.append({'versions':'Exact77 distinct expected version identities required'})
    joins=[];join_attempts=0
    if not errors:
        lazy=[dict(v,payload=lambda pair=v['pair']:pair) for v in versions]
        for session,cut in keys:
            join_attempts+=1
            try:joins.append(reconstruct(lazy,session,cut))
            except Exception as exc:errors.append({'session':session,'error':str(exc)})
        if joins and (joins[0]['announcement_date']!=date(2016,12,14) or joins[0]['change_date']!=date(2016,12,14)):
            errors.append({'seed':'First required cutoff lacks observed December2016 change seed'})
        if [(r['session'],r['cutoff']) for r in joins]!=keys:
            errors.append({'joins':'Every2065 canonical required key must reconstruct exactly once'})
    common={'freeze_commit':freeze,'readiness':False,'global_audit_passed':False,
            'evidence_level':'conditional dated-primary-text documentary support',
            'visual_verification':'PENDING','historical_bytes_certified':False,'correction_absence_proven':False,
            'independent_final_review':'PENDING','policy_events_built':0,'features_built':False,'fits':0,'scores':0}
    versions.sort(key=lambda v:(v['event_date'],v['announcement_date'],v['id']))
    def write(path,value):
        p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2,default=str);f.write('\n')
    write(PRIVATE,dict(schema='FED_SOURCE_CANDIDATE_VERSIONS_V54',**common,versions=versions,joins=joins,errors=errors))
    write(PUBLIC,dict(schema='FED_SOURCE_INDEPENDENT_PROOF_V54',**common,input_hashes=BINDINGS,
        html_sources=len(records),pdf_sources=2,positive_fields=fields,candidate_versions=len(versions),
        required_midnights=2065,joins_attempted=join_attempts,joins_reconstructed=len(joins),errors=errors,
        prejoin_blocked=join_attempts==0,prejoin_policy='Any upstream source error blocks ALL joins; never use surviving versions as fallback.',
        private_sha256=sha((ROOT/PRIVATE).read_bytes()),audit_code_sha256=sha((ROOT/SCRIPT).read_bytes()),
        unresolved=['Independent review of this candidate proof and declared documentary assumptions remains required.',
                    'No exhaustive errata catalogue or absence of unlisted edits is established.',
                    'Visual/layout/original-byte/historical-receipt certification remains unavailable.']))
    print(json.dumps({'versions':len(versions),'joins':len(joins),'errors':len(errors),'global_audit_passed':False}))


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--freeze',required=True);cli.add_argument('--build',action='store_true');args=cli.parse_args()
    if not args.build:raise ValueError('Separate root-authorized --build required')
    candidate_ledger(args.freeze)
