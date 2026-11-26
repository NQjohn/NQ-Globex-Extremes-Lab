"""Invented PDF renderings only; never read captured statements."""
from fractions import Fraction
import pytest

from src.data import fed_policy_v54 as original
from src.data import fed_policy_pdf_v54 as pdf

JAN, OCT = tuple(pdf.OBSERVED)


def snapshot(url=JAN, lower='7-1/8', upper='8-1/4'):
    if url == JAN:
        header = 'For release at 2 p.m. EST January 31, 2018'
        rows = [(0, header), (0, 'Information received since the Committee met.'),
                (0, 'In view of conditions, the'),
                (0, 'Committee decided to maintain the target range for the federal funds rate at '+lower+' to'),
                (0, upper+' percent. Monetary policy remains appropriate.'),
                ('0-1', '(more)'+header), (1, '- 2 -'),
                (1, 'Voting for the FOMC monetary policy action were invented members.'),
                ('1-2', '- 0 -'+header), (2, pdf.IMPLEMENTATION),
                (2, 'The Committee decided to maintain the target range for the federal funds rate at 90 to 91 percent.'),
                ('2-3', '(more)'+header), (3, 'This information will be updated as appropriate.')]
        title = 'Federal Reserve issues FOMC statement'
        pages = 4
    else:
        rows = [(0, 'Page 1 of 2'), (0, 'For release at 11:00 a.m. EDT October 11, 2019'),
                (0, pdf.TECHNICAL),
                (0, 'In connection with these plans, the Federal Open Market Committee voted unanimously'),
                (0, 'to authorize and direct the Federal Reserve Bank of New York, until instructed otherwise,'),
                (0, 'to execute transactions in the System Open Market Account in accordance with the'),
                (0, 'following domestic policy directive:'),
                (0, '\u201cEffective October 15, 2019, the Federal Open Market Committee directs the Desk to'),
                (0, 'undertake open market operations as necessary to maintain the federal funds rate in a'),
                (0, 'target range of '+lower+' to '+upper+' percent. Additional operational instructions.'),
                ('0-1', 'Page 2 of 2'), (1, 'Further instructions.\u201d'), (1, 'More information on the website.')]
        title = ''; pages = 2
    return (title+' ('+url+')\nContent type: application/pdf; Number of pages: '+str(pages)+
            '; Total lines: '+str(len(rows))+'\n'+
            '\n'.join('L'+str(i)+'@P'+str(p)+': '+t for i,(p,t) in enumerate(rows)))


def parse(text, url=JAN):
    return pdf.parse_snapshot(text, url, observed_urls=pdf.OBSERVED)


@pytest.mark.parametrize('url',[JAN,OCT])
def test_primary_only_exact_pair_and_provenance(url):
    result = parse(snapshot(url),url)
    assert (result['target_lower_pct'],result['target_upper_pct']) == (Fraction(57,8),Fraction(33,4))
    assert result['readiness'] is False and result['version_event_date'] is None
    assert result['visual_section_verification'] == 'external_pending'
    assert result['route_locators'] and result['snapshot_string_sha256']
    if url == JAN:
        assert result['excluded_implementation_pages'] == [2,3]
        assert all(x['page'] < 2 for x in result['route_locators'])


def test_original_fraction_helpers_are_identical_objects():
    assert pdf.rate_fraction is original.rate_fraction
    assert pdf.pair is original.pair


@pytest.mark.parametrize('bad',[JAN.replace('20180131','20250131'),JAN.replace('a1.pdf','a.htm'),JAN+'?x=1',JAN.replace('www.federalreserve.gov','example.com')])
def test_url_guard_before_poison_payload(bad):
    class Poison:
        def splitlines(self): raise AssertionError('body touched')
    with pytest.raises(ValueError,match='two separately observed'):
        pdf.parse_snapshot(Poison(),bad,observed_urls={bad})


def test_observed_identity_required():
    with pytest.raises(ValueError): pdf.parse_snapshot(None,JAN,observed_urls=set())


@pytest.mark.parametrize('change',[
    lambda s:s.replace('Number of pages: 4','Number of pages: 3'),
    lambda s:s.replace('L3@P0:','L4@P0:'),
    lambda s:s.replace('@P3:', '@P2:'),
    lambda s:s.replace('January 31, 2018','January 30, 2018',1),
    lambda s:s.replace('2 p.m. EST','2 p.m. EDT',1),
    lambda s:s.replace(pdf.IMPLEMENTATION,'Other implementation heading'),
    lambda s:s.replace('L9@P2:','L9@P1:'),
    lambda s:s.replace('Federal Reserve issues FOMC statement (','Unrelated ('),
    lambda s:s.replace('Content type: application/pdf;','Content type: text/html;'),
])
def test_source_section_header_or_coverage_failure(change):
    with pytest.raises(ValueError):parse(change(snapshot()))


def test_implementation_cannot_rescue_missing_primary_target():
    text=snapshot().replace('Committee decided to maintain','Committee hopes to maintain',1)
    with pytest.raises(ValueError,match='Unique explicit'):parse(text)


@pytest.mark.parametrize('change',[
    lambda s:s.replace('voted unanimously','discussed'),
    lambda s:s.replace('to authorize and direct','to consider asking'),
    lambda s:s.replace('\u201cEffective','Effective'),
    lambda s:s.replace('instructions.\u201d','instructions.'),
    lambda s:s.replace('Effective October 15','Effective October 32'),
    lambda s:s.replace('L2@P0: '+pdf.TECHNICAL,'L2@P0: Unrelated technical note'),
])
def test_technical_directive_requires_authorization_quote_and_date(change):
    with pytest.raises(ValueError):parse(change(snapshot(OCT)),OCT)


@pytest.mark.parametrize('literal',['7 1/8','7-1 /8','7-1/ 8','7-l/8','7-1/0','7-9/8'])
def test_no_fraction_digit_or_spacing_repair(literal):
    with pytest.raises(ValueError):parse(snapshot(lower=literal))


def test_nonbreaking_hyphen_exact_fraction_supported_without_repair():
    assert parse(snapshot(lower='7\u20111/8'))['target_lower_pct'] == Fraction(57,8)


def test_duplicate_primary_clause_rejected():
    text=snapshot().replace('Voting for', 'the Committee decided to maintain the target range for the federal funds rate at 5 to 6 percent. Voting for')
    with pytest.raises(ValueError,match='Unique explicit'):parse(text)


def test_distinct_directive_effective_date_never_changes_release_identity():
    from datetime import date
    result=parse(snapshot(OCT),OCT)
    assert result['initial_announcement_date'] == date(2019,10,11)
    assert result['printed_release_date'] == date(2019,10,11)
    assert result['directive_effective_date'] == date(2019,10,15)


def test_page_spans_retained_and_boundary_crossing_header_excluded():
    result=parse(snapshot())
    spans={r['line']:(r['start_page'],r['end_page']) for r in result['rendered_page_spans']}
    assert spans[5] == (0,1) and spans[8] == (1,2) and spans[11] == (2,3)
    assert all(x['page_span'][1] < 2 for x in result['route_locators'])
    assert 8 not in [x['line'] for x in result['route_locators']]


@pytest.mark.parametrize('text',['','  ',None])
def test_empty_snapshot_valueerror(text):
    with pytest.raises(ValueError):parse(text)
