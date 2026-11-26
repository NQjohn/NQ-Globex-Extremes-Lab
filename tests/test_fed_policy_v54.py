"""Invented statements/pairs only; no real probes, inventory or rate history read."""
from datetime import date, datetime, timedelta
from fractions import Fraction
import hashlib

import pytest

from src.data.fed_policy_v54 import (
    NY, PolicyEvent, admissible_at, parse_snapshot, rate_fraction, resolve_policy,
)


URL='https://www.federalreserve.gov/newsevents/pressreleases/monetary20180131a.htm'
OPERATIVE='In support of its goals, the Committee decided to raise the target range for the federal funds rate by 1/3 percentage point, to 7-1/3 to 8\u20112/3 percent.'
AUTHORIZATION=('In connection with these plans, the Committee voted unanimously to authorize and direct '
    'the Federal Reserve Bank of New York, until instructed otherwise, to execute transactions in the '
    'System Open Market Account in accordance with the following domestic policy directive:')
DIRECTIVE=('> "Effective February 1, 2018, the Federal Open Market Committee directs the Desk to undertake '
    'open market operations as necessary to maintain the federal funds rate in a target range of '
    '7-1/3 to 8\u20112/3 percent. The Committee directs other operations at an offering rate of 9 percent."')


def fixture(body=None, title='Federal Reserve issues FOMC statement', day='January 31, 2018',clock='2:00 p.m. EST',url=URL):
    body=[OPERATIVE,'Voting for the monetary policy action were Synthetic Members.'] if body is None else body
    lines=['Navigation','## Press Release','',day,'### '+title,'','For release at '+clock,*body,
           '', 'Last Update: January 31, 2018','###### Board of Governors']
    return ('Synthetic Board statement ('+url+')\nTotal lines: '+str(len(lines))+'\n'
            +'\n'.join('L'+str(i)+': '+t for i,t in enumerate(lines)))


def parse(s=None,**kwargs):
    return parse_snapshot(fixture() if s is None else s,URL,observed_urls={URL},**kwargs)


@pytest.mark.parametrize('literal,expected',[
    ('0',Fraction(0)),('7',Fraction(7)),('7.25',Fraction(29,4)),
    ('1/3',Fraction(1,3)),('7-1/3',Fraction(22,3)),('8\u20112/3',Fraction(26,3)),
])
def test_exact_rational_rate_grammar(literal,expected):
    assert rate_fraction(literal)==expected


@pytest.mark.parametrize('literal',['7 1/3','7\u20131/3','7\ufffd1/3','1 / 3','-1/3','+1/3',
                                    '1/0','7-4/3','7-0/3','l/3','1/three','nan','1.2.3'])
def test_no_digit_letter_sign_or_fraction_repair(literal):
    with pytest.raises(ValueError):rate_fraction(literal)


def test_operative_literals_locators_hash_and_no_readiness_backdating():
    source=fixture();p=parse(source)
    assert p['target_lower_pct']==Fraction(22,3) and p['target_upper_pct']==Fraction(26,3)
    assert p['range_routes'][0]['lower_literal']=='7-1/3'
    assert p['range_routes'][0]['upper_literal']=='8\u20112/3'
    assert p['range_routes'][0]['target_locators']==[7]
    assert p['snapshot_string_sha256']==hashlib.sha256(source.encode('utf-8')).hexdigest()
    assert p['initial_announcement_date']==date(2018,1,31)
    assert p['printed_release_time']=='14:00' and p['printed_timezone']=='EST'
    assert p['readiness'] is False and p['version_event_date'] is None and p['version_admissible_at'] is None


@pytest.mark.parametrize('actor',['the Committee','the Federal Open Market Committee'])
@pytest.mark.parametrize('today',['',' today'])
@pytest.mark.parametrize('action,connector',[('raise','to'),('lower','to'),('maintain','at')])
def test_observed_operative_grammar_variants(actor,today,action,connector):
    text=f'{actor} decided{today} to {action} the target range for the federal funds rate {connector} 7.25 to 7.5 percent.'
    assert parse(fixture([text]))['target_upper_pct']==Fraction(15,2)


def test_dissent_and_other_administered_rates_do_not_replace_operative_pair():
    dissent='A dissenter preferred to maintain the target range for the federal funds rate at 9 to 10 percent.'
    source=fixture(['Reserve balances earn 99 percent.',OPERATIVE,
                    'Voting for the action were Synthetic Members. '+dissent,
                    'The Committee decided to lower the target range for the federal funds rate to 2 to 3 percent.'])
    assert parse(source)['target_upper_pct']==Fraction(26,3)


def test_authorized_directive_after_voting_and_technical_title_are_valid():
    p=parse(fixture(['Voting (by notation) for the action were Synthetic Members.',AUTHORIZATION,DIRECTIVE],
                    title='Statement Regarding Monetary Policy Implementation'))
    assert p['range_routes'][0]['kind']=='committee_authorized_domestic_directive'
    assert p['range_routes'][0]['authorization_locators'] and p['target_upper_pct']==Fraction(26,3)
    assert p['initial_announcement_date']==date(2018,1,31)
    assert p['range_routes'][0]['directive_effective_date_literal']=='February 1, 2018'


def test_operative_and_authorized_directive_must_agree_exactly():
    p=parse(fixture([OPERATIVE,'Voting for the action were Synthetic Members.',AUTHORIZATION,DIRECTIVE]))
    assert len(p['range_routes'])==2
    with pytest.raises(ValueError,match='agreed'):
        parse(fixture([OPERATIVE,AUTHORIZATION,DIRECTIVE.replace('8\u20112/3','9')]))
    with pytest.raises(ValueError,match='attached'):
        parse(fixture([OPERATIVE,AUTHORIZATION,'A broken or unavailable quoted directive.']))


@pytest.mark.parametrize('body',[
    [DIRECTIVE],
    [AUTHORIZATION,'Unrelated intervening paragraph.',DIRECTIVE],
    [AUTHORIZATION.replace('the Committee','a private committee'),DIRECTIVE],
    [AUTHORIZATION,DIRECTIVE.replace('federal funds rate','reserve balance rate')],
    [AUTHORIZATION,DIRECTIVE,AUTHORIZATION,DIRECTIVE],
    ['> "'+OPERATIVE+'"'],
    ['Voting against this action were dissenters. '+OPERATIVE],
    ['The target range is unknown.'],
])
def test_generic_quotes_unauthorized_ranges_and_unknown_target_fail(body):
    with pytest.raises(ValueError):parse(fixture(body))


@pytest.mark.parametrize('change',[
    lambda s:s.replace('January 31, 2018\nL4:','January 30, 2018\nL4:'),
    lambda s:s.replace('p.m. EST','p.m. EDT'),
    lambda s:s.replace('## Press Release','## Implementation Note'),
    lambda s:s.replace('### Federal Reserve issues FOMC statement','### Implementation Note issued January 31, 2018'),
    lambda s:s.replace('L2: \n',''),
    lambda s:s.replace('Total lines: 12','Total lines: 13'),
    lambda s:s.replace('7-1/3 to 8\u20112/3','9 to 8'),
    lambda s:s.replace('federal funds rate','discount rate'),
])
def test_strict_header_source_coverage_identity_and_bounds(change):
    with pytest.raises(ValueError):parse(change(fixture()))


def test_wrapped_words_keep_raw_hash_and_all_target_locators():
    body=[OPERATIVE.replace('target range','target\nrange').replace('8\u20112/3 percent','8\u20112/3\npercent')]
    # Render genuine wrapped source lines with a newly contiguous locator stream.
    wrapped=fixture(body[0].splitlines())
    p=parse(wrapped)
    assert p['range_routes'][0]['target_locators']==[7,8,9]


@pytest.mark.parametrize('url',[
    'https://www.federalreserve.gov/newsevents/pressreleases/monetary20250129a.htm',
    'https://www.federalreserve.gov/newsevents/pressreleases/monetary20180131a1.htm',
    'https://www.federalreserve.gov/newsevents/pressreleases/monetary20180131a.htm?tracking=1',
    'https://example.com/newsevents/pressreleases/monetary20180131a.htm',
    'https://www.federalreserve.gov/newsevents/pressreleases/monetary20180231a.htm',
])
def test_url_budget_and_source_kind_before_payload_access(url):
    class Poison:
        def __str__(self):raise AssertionError('Body touched before URL budget')
    with pytest.raises(ValueError):parse_snapshot(Poison(),url,observed_urls={url})
    with pytest.raises(ValueError,match='inventory'):
        parse_snapshot(Poison(),URL,observed_urls=set())


def event(announced,event_day=None,lo=7,hi=8,proven=True,order=None,payload=None):
    announced=date.fromisoformat(announced);event_day=date.fromisoformat(event_day) if event_day else announced
    return PolicyEvent(announced,event_day,payload or (lambda:(Fraction(lo),Fraction(hi))),order,proven)


def poison():raise AssertionError('Unselected/future payload read')


def resolve(events,day='2020-03-18',gate=True):
    return resolve_policy(events,datetime.fromisoformat(day).replace(tzinfo=NY),global_audit_passed=gate)


def test_global_literal_gate_before_all_metadata_and_payload_reads():
    for gate in (False,None,1,'true'):
        with pytest.raises(ValueError,match='pending'):resolve(None,gate=gate)


def test_unchanged_confirmation_keeps_pair_change_age_and_latest_version():
    events=[event('2020-01-15'),event('2020-02-12',lo=8,hi=9),event('2020-03-17',lo=8,hi=9)]
    p=resolve(events)
    assert p['target_upper_pct']==Fraction(9)
    assert p['last_change_date']==date(2020,2,12)
    assert p['change_age_days']==35 and p['initial_announcement_date']==date(2020,3,17)


def test_lower_bound_change_counts_even_if_upper_is_unchanged():
    p=resolve([event('2020-01-15',lo=7,hi=9),event('2020-03-17',lo=8,hi=9)])
    assert p['target_upper_pct']==Fraction(9) and p['change_age_days']==1


def test_future_and_superseded_payload_poison_not_read():
    events=[event('2020-01-15',payload=poison),event('2020-01-15','2020-01-16'),
            event('2020-02-12',lo=8,hi=9),event('2020-02-12','2020-03-19',payload=poison),
            event('2020-03-18',payload=poison)]
    assert resolve(events)['target_upper_pct']==Fraction(9)


def test_old_correction_never_regresses_latest_pair_or_resets_change_age():
    events=[event('2020-01-15'),event('2020-02-12',lo=8,hi=9),
            event('2020-01-15','2020-03-17',lo=5,hi=6)]
    p=resolve(events)
    assert p['target_upper_pct']==Fraction(9) and p['last_change_date']==date(2020,2,12)
    assert p['version_event_date']==date(2020,2,12)
    assert p['active_target_available_at']==admissible_at(date(2020,2,12))
    assert p['evidence_latest_event_date']==date(2020,3,17)
    assert p['available_at']==admissible_at(date(2020,3,17))


def test_old_correction_age_evidence_is_not_backdated_to_active_announcement():
    initial=[event('2020-01-15',lo=7,hi=8),
             event('2020-02-12',lo=8,hi=9),
             event('2020-03-17',lo=8,hi=9)]
    corrected=event('2020-02-12','2020-04-15',lo=7,hi=8)
    future=event('2020-02-12','2020-04-17',payload=poison)
    before=resolve([*initial,corrected,future],'2020-04-15')
    after=resolve([*initial,corrected,future],'2020-04-16')
    assert before['target_upper_pct']==after['target_upper_pct']==Fraction(9)
    assert before['initial_announcement_date']==after['initial_announcement_date']==date(2020,3,17)
    assert before['version_event_date']==after['version_event_date']==date(2020,3,17)
    assert before['last_change_date']==date(2020,2,12)
    assert after['last_change_date']==date(2020,3,17)
    assert before['active_target_available_at']==after['active_target_available_at']==admissible_at(date(2020,3,17))
    assert before['available_at']==admissible_at(date(2020,3,17))
    assert after['available_at']==admissible_at(date(2020,4,15))
    assert after['evidence_latest_event_date']==date(2020,4,15)


def test_current_reissue_does_not_reset_original_announcement_change_date():
    p=resolve([event('2020-01-15'),event('2020-02-12',lo=8,hi=9),
               event('2020-02-12','2020-03-17',lo=8,hi=9)])
    assert p['last_change_date']==date(2020,2,12) and p['change_age_days']==35
    assert p['version_event_date']==date(2020,3,17)


@pytest.mark.parametrize('events',[
    [event('2020-01-15')],
    [event('2020-01-15'),event('2020-02-12')],
    [event('2020-01-15'),event('2020-02-12',proven=False)],
    [event('2020-01-15'),event('2020-02-12',payload=lambda:None)],
    [event('2020-01-15'),event('2020-02-12',payload=lambda:(8.,9.))],
])
def test_unknown_seed_or_needed_pair_blocks_whole_candidate(events):
    with pytest.raises(ValueError):resolve(events)


def test_same_day_order_and_terminal_proof_are_required():
    prior=event('2020-01-15')
    a=event('2020-02-12',payload=poison,order=0)
    b=event('2020-02-12',lo=8,hi=9,order=1)
    assert resolve([prior,a,b])['target_upper_pct']==Fraction(9)
    with pytest.raises(ValueError,match='order'):
        resolve([prior,a,event('2020-02-12',lo=8,hi=9)])


def test_next_civil_midnight_weekend_dst_and_query_day_release_fence():
    assert admissible_at(date(2020,3,8)).isoformat()=='2020-03-09T00:00:00-04:00'
    assert admissible_at(date(2020,11,1)).isoformat()=='2020-11-02T00:00:00-05:00'
    assert admissible_at(date(2020,3,7))-admissible_at(date(2020,3,6))==timedelta(days=1)
    events=[event('2020-01-15'),event('2020-02-12',lo=8,hi=9),event('2020-03-18',payload=poison)]
    assert resolve(events)['initial_announcement_date']==date(2020,2,12)
    with pytest.raises(ValueError):resolve(events,'2025-01-01')
