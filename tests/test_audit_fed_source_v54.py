"""Independent-source audit preparation: invented records and callbacks only."""
from datetime import date,datetime
from fractions import Fraction as F
from pathlib import Path
import ast
import pytest

from scripts import audit_fed_source_v54 as audit


URL='https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm'


def html(clause=None):
    clause=clause or 'Given the economic outlook, the Committee decided to maintain the target range for the federal funds rate at 7-1/8 to 8-1/4 percent.'
    rows=['## Press Release','March 03, 2020','### Federal Reserve issues FOMC statement',
          'For release at 10:00 a.m. EST',clause,'Voting for the action were invented people.',
          'A dissenter preferred a target range for the federal funds rate at 90 to 91 percent.',
          'Last Update: March 03, 2020']
    return 'Invented ('+URL+')\nTotal lines: '+str(len(rows))+'\n'+'\n'.join('L'+str(i)+': '+t for i,t in enumerate(rows))


def parse(text):return audit.independent_target(text,URL,{URL})


def test_independent_positive_target_identity_and_dissent_exclusion():
    result=parse(html());assert result['pair']==(F(57,8),F(33,4))
    assert result['announcement_date']==date(2020,3,3)
    assert result['routes'][0]['locators']==[{'line':4}]


@pytest.mark.parametrize('action',['raise','lower','maintain','keep'])
def test_all_observed_action_roles(action):
    prefix=next(p for p in audit.POSITIVE_PREFIXES if p.endswith('to '+action))
    text=prefix.replace('#','9')+' the target range for the federal funds rate at 7.125 to 8.25 percent.'
    assert parse(html(text))['pair']==(F(57,8),F(33,4))


@pytest.mark.parametrize('alter',[
 lambda s:s.replace('L4:', 'L5:'),
 lambda s:s.replace('March 03, 2020','March 04, 2020',1),
 lambda s:s.replace('10:00 a.m. EST','10:00 a.m. EDT'),
 lambda s:s.replace('Federal Reserve issues FOMC statement','Unrelated title'),
 lambda s:s.replace('Committee decided','Committee considered'),
 lambda s:s.replace('7-1/8','7-1 /8'),
 lambda s:s.replace('7-1/8','7-l/8'),
 lambda s:s.replace('the Committee decided','> "the Committee decided'),
])
def test_bad_identity_or_target_fails(alter):
    with pytest.raises(ValueError):parse(alter(html()))


def test_directive_after_voting_requires_positive_authorization_and_agreement():
    authorization=('In connection with these plans, the Committee voted unanimously to authorize and direct the Federal Reserve Bank of New York, until instructed otherwise, '
       'to execute transactions in the System Open Market Account in accordance with the following domestic policy directive: '
       '> "Effective March 04, 2020, the Federal Open Market Committee directs the Desk to undertake open market operations as necessary '
       'to maintain the federal funds rate in a target range of 7-1/8 to 8-1/4 percent. Further instructions."')
    text=html().replace('A dissenter preferred',authorization+' A dissenter preferred')
    result=parse(text);assert len(result['routes'])==2
    assert result['routes'][1]['effective_date']==date(2020,3,4)
    with pytest.raises(ValueError):parse(text.replace('7-1/8 to 8-1/4 percent. Further','7 to 8 percent. Further'))
    with pytest.raises(ValueError):parse(text.replace('instructions."','instructions.'))


def version(announced,event,pair,identity):
    return {'announcement_date':date.fromisoformat(announced),'event_date':date.fromisoformat(event),'payload':lambda:pair,'id':identity}


def resolve(v,day):
    cut=datetime.combine(date.fromisoformat(day),datetime.min.time(),audit.NY)
    return audit.reconstruct(v,day,cut)


def test_unchanged_confirmations_preserve_actual_change_age():
    a=(F(1),F(2));b=(F(2),F(3))
    rows=[version('2020-01-01','2020-01-01',a,'jan'),version('2020-01-10','2020-01-10',b,'change'),version('2020-01-20','2020-01-20',b,'confirm')]
    got=resolve(rows,'2020-01-21')
    assert got['active_id']=='confirm' and got['change_date']==date(2020,1,10) and got['age']==11


def test_later_old_correction_changes_age_evidence_without_regressing_active_target():
    a=(F(1),F(2));b=(F(2),F(3))
    rows=[version('2020-01-01','2020-01-01',a,'jan'),version('2020-02-01','2020-02-01',b,'feb'),version('2020-03-01','2020-03-01',b,'mar'),version('2020-02-01','2020-04-01',a,'feb-corrected')]
    before=resolve(rows,'2020-04-01');after=resolve(rows,'2020-04-02')
    assert before['change_date']==date(2020,2,1) and after['change_date']==date(2020,3,1)
    assert after['active_id']=='mar' and after['upper_pct']==F(3)
    assert after['available_at']==audit.admission(date(2020,4,1))
    assert after['active_target_available_at']==audit.admission(date(2020,3,1))


def test_future_and_superseded_payload_poison_not_read():
    def poison():raise AssertionError('Future/superseded payload read')
    a=(F(1),F(2));b=(F(2),F(3))
    rows=[version('2020-01-01','2020-01-01',a,'a'),version('2020-01-02','2020-01-02',b,'b')]
    rows += [dict(rows[0],event_date=date(2020,1,5),payload=poison,id='future'),
             dict(rows[1],event_date=date(2020,1,1),payload=poison,id='invalid')]
    with pytest.raises(ValueError):resolve(rows,'2020-01-04')
    rows.pop();assert resolve(rows,'2020-01-04')['active_id']=='b'
    rows[0]['payload']=poison
    rows.insert(1,version('2020-01-01','2020-01-02',a,'replace'))
    assert resolve(rows,'2020-01-04')['active_id']=='b'


def test_initial_unknown_age_and_unknown_eligible_pair_fail_whole_case():
    with pytest.raises(ValueError,match='seed'):resolve([version('2020-01-01','2020-01-01',(F(1),F(2)),'a')],'2020-01-02')
    rows=[version('2020-01-01','2020-01-01',(F(1),F(2)),'a'),version('2020-01-02','2020-01-02',None,'unknown')]
    with pytest.raises(ValueError):resolve(rows,'2020-01-03')


def test_dst_weekend_and_final_fences():
    assert audit.admission(date(2020,3,8)).isoformat()=='2020-03-09T00:00:00-04:00'
    assert audit.admission(date(2020,3,15)).date()==date(2020,3,16)
    for session,cut in [('2025-01-01','2025-01-01T00:00-05:00'),('2020-01-01','2020-01-01T00:01-05:00'),('2020-01-01','2020-01-01T00:00')]:
        with pytest.raises(ValueError):audit.cutoff_stamp(session,cut)


def test_url_guard_before_payload_and_new_freeze_before_files(tmp_path,monkeypatch):
    with pytest.raises(ValueError):audit.independent_target(object(),URL.replace('20200303','20250303'),set())
    monkeypatch.setattr(audit,'ROOT',tmp_path)
    with pytest.raises(ValueError):audit.preflight('HEAD')


def test_no_producer_parser_or_resolver_imports():
    tree=ast.parse(Path(audit.__file__).read_text())
    imported=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert not any(m and m.startswith('src.') for m in imported)


def test_future_announcement_metadata_poison_not_accessed():
    class Poison:
        def __gt__(self,other):raise AssertionError('Future announcement compared')
        def __lt__(self,other):raise AssertionError('Future announcement compared')
        def __hash__(self):raise AssertionError('Future announcement hashed')
    rows=[version('2020-01-01','2020-01-01',(F(1),F(2)),'a'),version('2020-01-02','2020-01-02',(F(2),F(3)),'b')]
    rows.append({'event_date':date(2020,1,10),'announcement_date':Poison(),
                 'payload':lambda:(_ for _ in ()).throw(AssertionError('Future pair read'))})
    assert resolve(rows,'2020-01-04')['active_id']=='b'


@pytest.mark.parametrize('cutoff',['2020-01-01T00:00:00.000000001-05:00',
    '2020-01-01T00:00.000000001-05:00','2020-01-01T00:00:00,000000001-05:00'])
def test_submicrosecond_string_cutoff_not_silently_truncated(cutoff):
    with pytest.raises(ValueError):audit.cutoff_stamp('2020-01-01',cutoff)


def test_pandas_nanosecond_cutoff_not_silently_truncated():
    import pandas as pd
    with pytest.raises(ValueError):audit.cutoff_stamp('2020-01-01',pd.Timestamp('2020-01-01T00:00:00.000000001-05:00'))


def test_zero_highprecision_fraction_is_still_exact_midnight():
    assert audit.cutoff_stamp('2020-01-01','2020-01-01T00:00:00.000000000-05:00').hour==0


@pytest.mark.parametrize('url',list(audit.PDF_URLS))
def test_independent_pdf_section_and_wrapped_fraction_identity(url):
    # Import only an invented text fixture, never its producer parse function.
    import runpy
    fixture=runpy.run_path(str(Path(__file__).with_name('test_fed_policy_pdf_v54.py')))['snapshot']
    text=fixture(url).replace('In view of conditions, the','In view of realized and expected labor market conditions and inflation, the')
    result=audit.independent_target(text,url,set(audit.PDF_URLS))
    assert result['pair']==(F(57,8),F(33,4))
    if '20180131' in url:
        assert all(loc['end_page']<2 for route in result['routes'] for loc in route['locators'])
        with pytest.raises(ValueError):audit.independent_target(text.replace('Committee decided','Committee hoped'),url,set(audit.PDF_URLS))
    else:
        assert result['routes'][0]['effective_date']==date(2019,10,15)
        with pytest.raises(ValueError):audit.independent_target(text.replace('to authorize and direct','to consider'),url,set(audit.PDF_URLS))


@pytest.mark.parametrize('which',['first_header','duplicate_title','implementation_section'])
def test_pdf_positive_identity_cannot_drift_to_another_section(which):
    import runpy
    fixture=runpy.run_path(str(Path(__file__).with_name('test_fed_policy_pdf_v54.py')))['snapshot']
    url=list(audit.PDF_URLS)[1];text=fixture(url).replace('In view of conditions, the','In view of realized and expected labor market conditions and inflation, the')
    if which=='first_header':
        text=text.replace('L0@P0: Page 1 of 2','L0@P0: For release at 11:00 a.m. EDT October 11, 2019').replace('L1@P0: For release at 11:00 a.m. EDT October 11, 2019','L1@P0: Page 1 of 2')
    elif which=='duplicate_title':text=text.replace('L12@P1: More information on the website.','L12@P1: Statement Regarding Monetary Policy Implementation')
    else:text=text.replace('L12@P1: More information on the website.','L12@P1: Decisions Regarding Monetary Policy Implementation')
    with pytest.raises(ValueError):audit.independent_target(text,url,set(audit.PDF_URLS))


@pytest.mark.parametrize('prefix',[
    'It is false that ', 'Historical quotation: “An earlier sentence. ',
    'The following historical claim was denied. ', 'It is not true that ',
    '> ', '"Earlier discussion. ',
])
def test_negative_historical_or_multisentence_outer_quotes_never_supply_decision(prefix):
    text=html().replace('Given the economic outlook,',prefix+'Given the economic outlook,')
    with pytest.raises(ValueError):parse(text)


def test_authorized_directive_inside_historical_outer_quote_rejected():
    quoted=('Historical quotation: “An earlier sentence. In connection with these plans, the Committee voted unanimously to authorize and direct '
        'the Federal Reserve Bank of New York, until instructed otherwise, to execute transactions in the System Open Market Account '
        'in accordance with the following domestic policy directive: > "Effective March 04, 2020, the Federal Open Market Committee '
        'directs the Desk to undertake open market operations as necessary to maintain the federal funds rate in a target range of '
        '7 to 8 percent. Further instructions."”')
    with pytest.raises(ValueError):parse(html('No primary decision supplied.').replace('A dissenter preferred',quoted+' A dissenter preferred'))


def test_exact_source_sets_reject_duplicates_omissions_and_extras():
    audit.unique_records([{'url':'a'},{'url':'b'}],{'a','b'})
    for rows in [[{'url':'a'},{'url':'a'}],[{'url':'a'}],[{'url':'a'},{'url':'c'}]]:
        with pytest.raises(ValueError):audit.unique_records(rows,{'a','b'})


def graph():
    from datetime import timedelta
    days=[date(2017,1,1)+timedelta(days=i) for i in range(514)]
    days += [date(2019,1,1)+timedelta(days=i) for i in range(1551)]
    return [{'session':str(d),'cutoff':datetime.combine(d,datetime.min.time(),audit.NY).isoformat()} for d in days]


def test_required_graph_exact_canonical_unique_keys_and_fixed_split():
    rows=graph();binding={'data/processed/market_math_examples_v8.json':audit.V8_SHA}
    assert len(audit.required_graph(rows,binding))==2065
    duplicate=[dict(r) for r in rows];duplicate[1]=dict(duplicate[0])
    # Same instant expressed with another offset is still the same NY key.
    duplicate[1]['cutoff']='2017-01-01T05:00:00+00:00'
    with pytest.raises(ValueError):audit.required_graph(duplicate,binding)
    wrongsplit=[dict(r) for r in rows];wrongsplit[513]={'session':'2019-01-01','cutoff':'2019-01-01T00:00:00-05:00'}
    with pytest.raises(ValueError):audit.required_graph(wrongsplit,binding)
    with pytest.raises(ValueError):audit.required_graph(rows,{'data/processed/market_math_examples_v8.json':'bad'})


def test_future_announcement_key_is_not_even_accessed():
    class Future(dict):
        def __getitem__(self,key):
            if key in ('announcement_date','payload'):raise AssertionError('Future dependent metadata read')
            return super().__getitem__(key)
    rows=[version('2020-01-01','2020-01-01',(F(1),F(2)),'a'),version('2020-01-02','2020-01-02',(F(2),F(3)),'b'),Future(event_date=date(2020,1,10))]
    assert resolve(rows,'2020-01-04')['active_id']=='b'


@pytest.mark.parametrize('prefix',audit.POSITIVE_PREFIXES)
def test_every_predeclared_full_positive_prefix_with_invented_targets(prefix):
    prefix=prefix.replace('#','9')
    if prefix.endswith('authorize and direct'):
        clause=(prefix+' the Federal Reserve Bank of New York, until instructed otherwise, '
            'to execute transactions in the System Open Market Account in accordance with the following domestic policy directive: '
            '> "Effective March 04, 2020, the Federal Open Market Committee directs the Desk to undertake open market operations as necessary '
            'to maintain the federal funds rate in a target range of 7-1/8 to 8-1/4 percent. Further instructions."')
    else:clause=prefix+' the target range for the federal funds rate at 7-1/8 to 8-1/4 percent.'
    assert parse(html(clause))['pair']==(F(57,8),F(33,4))


def test_january_pdf_first_header_cannot_move_off_line_zero():
    import runpy
    fixture=runpy.run_path(str(Path(__file__).with_name('test_fed_policy_pdf_v54.py')))['snapshot']
    url=list(audit.PDF_URLS)[0];text=fixture(url)
    header='For release at 2 p.m. EST January 31, 2018'
    text=text.replace('L0@P0: '+header,'L0@P0: Information received.').replace('L1@P0: Information received since the Committee met.','L1@P0: '+header)
    with pytest.raises(ValueError):audit.independent_target(text,url,set(audit.PDF_URLS))


@pytest.mark.parametrize('prior',['It is false that','It is false that.','Historical claim.','A quotation:'])
def test_crossline_negative_context_is_not_a_new_positive_paragraph(prior):
    text=html();raw=text.splitlines();body=[r.split(': ',1)[1] for r in raw if r.startswith('L')]
    body.insert(4,prior)
    changed=raw[0]+'\nTotal lines: '+str(len(body))+'\n'+'\n'.join('L'+str(i)+': '+t for i,t in enumerate(body))
    with pytest.raises(ValueError):parse(changed)


def insert_rendered(text,marker,prior):
    import re
    raw=text.splitlines();entries=[]
    for line in raw:
        m=re.match(r'L\d+(@P\d+(?:-\d+)?)?: ?(.*)',line)
        if m:entries.append((m[1] or '',m[2]))
    index=next(i for i,(_,t) in enumerate(entries) if marker in t)
    entries.insert(index,(entries[index][0],prior))
    preamble='\n'.join(line for line in raw if not re.match(r'L\d+',line))
    preamble=re.sub(r'Total lines: \d+','Total lines: '+str(len(entries)),preamble)
    return preamble+'\n'+'\n'.join('L'+str(i)+page+': '+t for i,(page,t) in enumerate(entries))


@pytest.mark.parametrize('prior',['It is false that','Historical quotation: “An earlier sentence.'])
@pytest.mark.parametrize('url',list(audit.PDF_URLS))
def test_pdf_multiline_negative_or_quoted_historical_context(prior,url):
    import runpy
    fixture=runpy.run_path(str(Path(__file__).with_name('test_fed_policy_pdf_v54.py')))['snapshot']
    text=fixture(url).replace('In view of conditions, the','In view of realized and expected labor market conditions and inflation, the')
    marker='In view of realized' if '20180131' in url else 'In connection with these plans'
    changed=insert_rendered(text,marker,prior)
    with pytest.raises(ValueError):audit.independent_target(changed,url,set(audit.PDF_URLS))


@pytest.mark.parametrize('prior',['It is false that','Historical quotation: “An earlier sentence.'])
def test_html_multiline_authorization_is_not_embedded_historical_content(prior):
    clause=('In connection with these plans, the Committee voted unanimously to authorize and direct '
        'the Federal Reserve Bank of New York, until instructed otherwise, to execute transactions in the System Open Market Account '
        'in accordance with the following domestic policy directive: > "Effective March 04, 2020, the Federal Open Market Committee '
        'directs the Desk to undertake open market operations as necessary to maintain the federal funds rate in a target range of '
        '7 to 8 percent. Further instructions."')
    changed=insert_rendered(html(clause),'In connection with these plans',prior)
    with pytest.raises(ValueError):parse(changed)


@pytest.mark.parametrize('prior',['The economy of the U.S.','A remark by Dr.','An earlier value of 1.0.','An earlier integer 2.'])
def test_abbreviation_or_numeric_dots_are_not_certified_sentence_boundaries(prior):
    with pytest.raises(ValueError):parse(insert_rendered(html(),'Given the economic outlook',prior))
