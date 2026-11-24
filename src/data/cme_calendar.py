"""Versioned NQ research calendar, restricted to the pre-2025 study.

Regular hours are supported by CME notices. Holiday dates originate from a
pinned open-source calendar; corrected exceptions remain explicitly tagged.
This is not a claim of complete historical CME holiday certification.
"""
from datetime import timedelta
import pandas as pd
import pandas_market_calendars as pmc

PAUSE_CHANGE = '2021-06-28'
CME_PAUSE_SOURCE = 'https://www.cmegroup.com/notices/electronic-trading/2021/06/20210614.html'
LIBRARY_SOURCE = 'https://github.com/rsheftel/pandas_market_calendars/blob/master/pandas_market_calendars/calendars/cme.py'


def local_time(day, clock):
    return pd.Timestamp(f'{day} {clock}',tz='America/New_York').tz_convert('UTC')


def build_calendar(start='2017-01-01', end='2024-12-31'):
    if pd.Timestamp(end) >= pd.Timestamp('2025-01-01'):
        raise ValueError('Final holdout calendar is fenced off')
    if pd.Timestamp(start) < pd.Timestamp('2017-01-01'):
        raise ValueError('Earlier historical hours require a separate audit')
    if pmc.__version__ != '5.4.0':
        raise ValueError('Re-audit library rules before changing the pinned calendar version')
    base=pmc.get_calendar('CME_Equity').schedule(start,end)
    records=[]
    for d in pd.bdate_range(start,end):
        sid=d.strftime('%Y-%m-%d')
        # In 2024 Good Friday was not NFP day. v5.4.0 incorrectly opens every
        # post-2022 Good Friday at 08:15 CT. Preserve the explicit correction.
        closed=d not in base.index or sid=='2024-03-29'
        day_before=(d.date()-timedelta(days=1)).isoformat()
        opening=local_time(day_before,'18:00')
        if closed:
            records.append(dict(session=sid,start=opening,end=opening,segments=[],expected_bars=0,
                is_open=False,is_early_close=False,status='scheduled_closed',
                evidence='library_holiday_rules_corrected_2024_good_friday',verified=False))
            continue
        closing=base.loc[d,'market_close']
        close_ny=closing.tz_convert('America/New_York')
        # Equity Globex post-Thanksgiving, Christmas Eve and July 3 close
        # 12:15 CT, not v5.4.0's blanket 12:00 CT. Do not infer times from price outcomes.
        black_friday=d.month==11 and d.weekday()==4 and 23<=d.day<=29
        christmas_eve=d.month==12 and d.day==24
        # July 3 Friday is the OBSERVED July 4 holiday, not its early-close eve.
        july_eve=d.month==7 and d.day==3 and d.weekday()!=4
        if black_friday or christmas_eve or july_eve:
            closing=local_time(sid,'13:15')
        early=closing < local_time(sid,'17:00')
        pause_start=local_time(sid,'16:15'); pause_end=local_time(sid,'16:30')
        if sid < PAUSE_CHANGE and closing > pause_start:
            segments=[(opening,pause_start),(pause_end,closing)]
        else:
            segments=[(opening,closing)]
        records.append(dict(session=sid,start=opening,end=closing,segments=segments,
            expected_bars=sum(int((b-a)/pd.Timedelta(minutes=5)) for a,b in segments),is_open=True,
            is_early_close=bool(early),status='early_close' if early else 'regular',
            evidence='library_holiday_exception_review_pending' if early else 'CME_2021_pause_notice_and_regular_hours',
            verified=not early))
    return pd.DataFrame(records)


def expected_grid(row, until=None):
    grids=[]
    for start,end in row['segments']:
        stop=min(end,until) if until is not None else end
        if stop-start >= pd.Timedelta(minutes=5):
            grids.append(pd.date_range(start,stop-pd.Timedelta(minutes=5),freq='5min'))
    if not grids:
        return pd.DatetimeIndex([],tz='UTC')
    result=grids[0]
    for g in grids[1:]:
        result=result.union(g)
    return result


def calendar_rows_for_csv(calendar):
    rows=[]
    for r in calendar.to_dict('records'):
        for a,b in r['segments']:
            rows.append(dict(session=r['session'],start=a.isoformat(),end=b.isoformat(),
                verified=r['verified'],status=r['status'],evidence=r['evidence'],
                source_url=CME_PAUSE_SOURCE if r['verified'] else LIBRARY_SOURCE))
    return pd.DataFrame(rows)
