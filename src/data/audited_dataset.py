"""Build causal snapshots and separately quality-gated labels from local raw bars."""
import math
import numpy as np
import pandas as pd
from src.data.cme_calendar import expected_grid,local_time
from src.data.rollovers import choose_contract,same_contract_tr,WilderState


def finite(value):
    return value is not None and math.isfinite(float(value))


def prepare_snapshots(data,calendar,quality_policy='strict',max_missing_tr=0):
    if quality_policy not in {'strict','extrema_invariant_v3'}:
        raise ValueError('Unknown quality policy')
    if (data.timestamp>=pd.Timestamp('2025-01-01T00:00:00Z')).any() or (calendar.session>='2025-01-01').any():
        raise ValueError('Final-test boundary violated')
    data=data.sort_values(['timestamp','contract']).copy()
    if data.duplicated(['timestamp','contract']).any():
        raise ValueError('Ambiguous contract/instrument or duplicate bars')
    if ((data.high<data[['open','close']].max(axis=1))|(data.low>data[['open','close']].min(axis=1))|
        (data.high<data.low)|(data.volume<0)).any():
        raise ValueError('Invalid market OHLCV')
    wall=data.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    data['session']=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups={s:g.set_index('timestamp',drop=False) for s,g in data.groupby('session',sort=False)}
    empty=data.iloc[:0].set_index('timestamp',drop=False)
    previous_bars=empty
    previous_summary={}
    chosen=None
    state=WilderState(14,max_missing=max_missing_tr)
    examples={m:[] for m in ['globex_open','midnight']}
    ledger=[]; rolls=[]
    for row in calendar.to_dict('records'):
        if not row['is_open']:
            continue
        sid=row['session']; full_grid=expected_grid(row)
        raw=groups.get(sid,empty)
        in_window=raw[(raw.timestamp>=row['start'])&(raw.timestamp<row['start']+pd.Timedelta(hours=24))]
        all_bars=raw[raw.timestamp.isin(full_grid)]
        old=chosen
        chosen=choose_contract(previous_bars,sid,chosen)
        rollover=old is not None and chosen!=old
        bars=all_bars[all_bars.contract==chosen] if chosen else empty
        actual=pd.DatetimeIndex(bars.timestamp)
        missing=len(full_grid.difference(actual))
        extra=int(((in_window.contract==chosen)&~in_window.timestamp.isin(full_grid)).sum()) if chosen else 0
        outside=in_window[(in_window.contract==chosen)&~in_window.timestamp.isin(full_grid)] if chosen else empty
        invariant=bool(len(bars) and len(outside) and outside.high.max()<=bars.high.max() and outside.low.min()>=bars.low.min())
        embargo=False
        if quality_policy=='extrema_invariant_v3':
            # Conservative UTC-day interpretation of the vendor's degraded-date list.
            degraded=['2017-11-13','2019-01-15','2019-02-22','2019-03-13','2019-03-26',
                      '2020-02-27','2020-02-28','2020-06-30','2020-07-01']
            embargo=any(row['start']<pd.Timestamp(t,tz='UTC')+pd.Timedelta(days=1) and row['end']>pd.Timestamp(t,tz='UTC') for t in degraded)
        complete=chosen is not None and missing==0 and len(bars)==len(full_grid) and (extra==0 or (quality_policy=='extrema_invariant_v3' and invariant)) and not embargo
        prior=previous_summary.get(chosen)
        prior_close=prior['close'] if prior and prior['close_fresh'] else None
        known_atr=state.value
        target_h=float(bars.high.max()) if complete else None
        target_l=float(bars.low.min()) if complete else None
        daily_audit=dict(session=sid,contract=chosen,rollover=rollover,calendar_status=row['status'],
            calendar_verified=row['verified'],expected_bars=len(full_grid),observed_bars=len(bars),
            missing_slots=missing,outside_calendar_bars=extra,target_complete=complete,
            outside_extrema_invariant=invariant,vendor_degraded_date_embargo=embargo,
            volatility_missing_age=state.missing_age,volatility_policy='strict_Wilder14' if not max_missing_tr else 'bounded_missing_TR_Wilder_proxy',
            prior_same_contract_close_available=prior_close is not None,atr_available=finite(known_atr))
        for mode in examples:
            cutoff=row['start'] if mode=='globex_open' else local_time(sid,'00:00')
            before=bars[bars.available_at<=cutoff]
            prefix_grid=expected_grid(row,until=cutoff)
            prefix_missing=len(prefix_grid.difference(pd.DatetimeIndex(before.timestamp)))
            reasons=[]
            if chosen is None:
                reasons.append('no_prior_contract_choice')
            if not finite(known_atr):
                reasons.append('atr_history_incomplete')
            if mode=='globex_open':
                anchor=prior_close
                if anchor is None:
                    reasons.append('no_fresh_prior_same_contract_close')
                observed=None
            else:
                anchor=float(before.close.iloc[-1]) if len(before) else None
                if prefix_missing or not len(before):
                    reasons.append('midnight_prefix_incomplete')
                observed=(float(before.high.max()),float(before.low.min())) if len(before) else None
            valid=not reasons
            future=bars[bars.timestamp>=cutoff]
            examples[mode].append(dict(session=sid,cutoff=cutoff,end=row['end'],contract=chosen,
                anchor=anchor,atr=known_atr,valid=valid,training_valid=valid and complete,input_reason=';'.join(reasons) if reasons else None,
                volatility_missing_age=state.missing_age,volatility_policy='strict_Wilder14' if not max_missing_tr else 'bounded_missing_TR_Wilder_proxy',
                hod=target_h,lod=target_l,observed=observed,
                future_hod=float(future.high.max()) if complete and len(future) else None,
                future_lod=float(future.low.min()) if complete and len(future) else None))
            daily_audit[mode+'_feature_valid']=valid
            daily_audit[mode+'_reason']=';'.join(reasons)
            daily_audit[mode+'_missing_prefix_slots']=prefix_missing
        tr=same_contract_tr(target_h,target_l,prior_close) if complete else np.nan
        if rollover:
            old_prior=previous_summary.get(old)
            naive= same_contract_tr(target_h,target_l,old_prior['close']) if complete and old_prior else None
            rolls.append(dict(session=sid,old_contract=old,new_contract=chosen,decision='previous_completed_session_volume_monotone_expiry',
                known_at=row['start'].isoformat(),prior_same_contract_close_available=prior_close is not None,
                true_range_corrected=float(tr) if finite(tr) else None,naive_cross_contract_tr=naive,
                artificial_gap_removed=(float(naive-tr) if finite(naive) and finite(tr) else None),
                atr_warmup_reset=not finite(tr)))
        daily_audit['tr_available']=finite(tr)
        # Update AFTER the snapshots. A missing day cannot silently supply a label or ATR.
        state.update(tr)
        summaries={}
        for contract,g in all_bars.groupby('contract',sort=False):
            final=g.iloc[-1]
            summaries[contract]=dict(close=float(final.close),close_fresh=bool(row['end']-final.available_at<=pd.Timedelta(minutes=15)))
        previous_summary=summaries
        previous_bars=all_bars
        ledger.append(daily_audit)
    return examples,pd.DataFrame(ledger),pd.DataFrame(rolls)
