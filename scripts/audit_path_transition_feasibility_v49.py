"""Calendar/source-metadata feasibility only; no prices, ATR, outcomes or fits."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data.cme_calendar import build_calendar,calendar_rows_for_csv

ROOT=Path(__file__).resolve().parents[1]
SOURCE='data/processed/databento_5m_all_contracts_2017_2024.parquet'
SNAPSHOTS='data/processed/market_math_examples_v8.json'
CALENDAR='configs/cme_nq_calendar_2017_2024_v2.csv'
OUTPUT='data/manifests/path_transition_feasibility_v49.json'
CODE='scripts/audit_path_transition_feasibility_v49.py'


def sha(name):
    with (ROOT/name).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def ns(values):return pd.DatetimeIndex(values).tz_convert('UTC').as_unit('ns').asi8


def blocks_for(row,calendar):
    """Return separate contiguous blocks, never fuse a pause or partial hour."""
    cut=pd.Timestamp(row['cutoff']);initial_start=cut-pd.Timedelta(hours=1)
    result=[dict(start=initial_start,end=cut,signature='initial_23:00_60m_gap0m')]
    previous_end=cut
    for left,right in calendar['segments']:
        left=max(pd.Timestamp(left),cut);right=pd.Timestamp(right)
        if left>=right:continue
        t=left
        while t<right:
            end=min(t.floor('h')+pd.Timedelta(hours=1),right)
            minutes=int((end-t).total_seconds()/60);gap=int((t-previous_end).total_seconds()/60)
            assert minutes>0 and minutes%5==0 and gap>=0
            clock=t.tz_convert('America/New_York').strftime('%H:%M')
            signature=f'{clock}_{minutes}m_gap{gap}m'
            result.append(dict(start=t,end=end,signature=signature))
            previous_end=end;t=end
    return result


def block_status(block,source):
    grid=pd.date_range(block['start'],block['end']-pd.Timedelta(minutes=5),freq='5min')
    d=source[(source.timestamp>=block['start'])&(source.timestamp<block['end'])
        &(source.available_at<=block['end'])]
    duplicate=bool(d.timestamp.duplicated().any())
    bad_availability=bool((d.available_at!=d.timestamp+pd.Timedelta(minutes=5)).any())
    exact=len(d)==len(grid) and np.array_equal(ns(d.sort_values('timestamp').timestamp),ns(grid))
    return dict(complete=bool(exact and not duplicate and not bad_availability),
        expected=len(grid),observed=int(d.timestamp.nunique()),duplicate=duplicate,bad_availability=bad_availability)


def donor_key(blocks,index):
    return blocks[index-1]['signature']+' -> '+blocks[index]['signature']


def main():
    assert sha(SOURCE)=='02a7109680991c9d3a76acf4b69b9077474511d3eacd19592ccb632d5ba10353'
    assert sha(SNAPSHOTS)=='0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
    file=pq.ParquetFile(ROOT/SOURCE);index=file.schema_arrow.names.index('timestamp')
    for i in range(file.num_row_groups):
        stat=file.metadata.row_group(i).column(index).statistics
        assert stat is not None and stat.has_min_max
        assert pd.Timestamp(stat.max)<pd.Timestamp('2025-01-01T00:00Z')
    source=file.read(columns=['timestamp','available_at','contract']).to_pandas()
    local=source.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    source['_session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups={(sid,contract):g for (sid,contract),g in source.groupby(['_session','contract'],sort=False)}
    # Header projection only: never access ATR, input validity, prices or outcomes.
    fields=['session','mode','contract','cutoff','end']
    headers=[{key:r.get(key) for key in fields} for r in json.loads((ROOT/SNAPSHOTS).read_text()) if r['mode']=='midnight']
    assert len(headers)==2065 and all(r['session']<'2025-01-01' for r in headers)
    calendar=build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
        pd.read_csv(ROOT/CALENDAR).reset_index(drop=True),check_dtype=False)
    calendars={c['session']:c for c in calendar.to_dict('records') if c['is_open']}
    records=[];signature_counts=Counter();signature_complete=Counter();templates=Counter()
    for row in headers:
        c=calendars[row['session']];assert pd.Timestamp(row['end'])==pd.Timestamp(c['end'])
        blocks=blocks_for(row,c);d=groups.get((row['session'],row['contract']),source.iloc[:0])
        statuses=[block_status(block,d) for block in blocks]
        for block,status in zip(blocks,statuses):
            signature_counts[block['signature']]+=1;signature_complete[block['signature']]+=int(status['complete'])
        templates['|'.join(b['signature'] for b in blocks[1:])]+=1
        record=dict(**row,blocks=blocks,initial_complete=statuses[0]['complete'],
            all_complete=all(s['complete'] for s in statuses),
            has_pause=any('_gap0m' not in b['signature'] for b in blocks[1:]),
            statuses=statuses)
        records.append(record)
    records.sort(key=lambda r:r['session'])
    monthly=[];cache=None;publication_counts=Counter();monthly_min_supports=[]
    for row in records:
        if row['session']<'2019-01-01':continue
        cut=pd.Timestamp(row['cutoff']);month=row['session'][:7]
        if cache is None or cache['month']!=month:
            # Select last504 CLOSED source sessions before completeness inspection.
            past=[r for r in records if pd.Timestamp(r['end'])<=cut][-504:]
            donors=[r for r in past if r['all_complete']]
            support=Counter()
            for donor in donors:
                for i in range(1,len(donor['blocks'])):support[donor_key(donor['blocks'],i)]+=1
            cache=dict(month=month,support=support)
            payload=json.dumps([r['session'] for r in donors],separators=(',',':')).encode()
            monthly.append(dict(month=month,fit_cutoff=cut.isoformat(),closed_window_sessions=len(past),
                complete_donor_sessions=len(donors),donor_session_sha256=hashlib.sha256(payload).hexdigest(),
                latest_donor_end=max((pd.Timestamp(r['end']) for r in donors),default=None),
                transition_signature_donor_counts=dict(sorted(support.items()))))
        needed=[cache['support'][donor_key(row['blocks'],i)] for i in range(1,len(row['blocks']))]
        smallest=min(needed) if needed else 0;monthly_min_supports.append(smallest)
        publication_counts['all_sessions']+=1
        publication_counts['initial_known_complete']+=int(row['initial_complete'])
        publication_counts['future_complete_after_close_diagnostic']+=int(row['all_complete'])
        publication_counts['has_future_pause']+=int(row['has_pause'])
        publication_counts['all_transition_signatures_at_least60_closed_donors']+=int(smallest>=60)
        ready=bool(row['initial_complete'] and smallest>=60)
        publication_counts['causal_ready_ignoring_price_ATR_and_jump_model']+=int(ready)
        publication_counts['causal_ready_without_pause_reopening_jump_requirement']+=int(ready and not row['has_pause'])
    assert publication_counts['all_sessions']==1551
    manifest=dict(version='path_transition_feasibility_v49',source=SOURCE,source_sha256=sha(SOURCE),
        decoded_columns=['timestamp','available_at','contract'],source_rows=len(source),
        source_footer_fences_before_decoding=True,snapshots=SNAPSHOTS,snapshots_sha256=sha(SNAPSHOTS),snapshot_fields_used=fields,
        calendar=CALENDAR,calendar_sha256=sha(CALENDAR),calendar_code_sha256=sha('src/data/cme_calendar.py'),
        calendar_certification_changed=False,source_sessions=len(records),eligible_sessions=1551,
        source_sessions_all_blocks_complete=sum(r['all_complete'] for r in records),
        signature_counts=dict(sorted(signature_counts.items())),signature_complete_counts=dict(sorted(signature_complete.items())),
        future_calendar_templates=dict(sorted(templates.items())),monthly_supports=monthly,
        publication_metadata_counts=dict(publication_counts),
        minimum_transition_donor_counts_histogram=dict(sorted(Counter(monthly_min_supports).items())),
        fit_schedule='first_midnight_snapshot_each_month_not_filtered_on_target_or_input_validity',
        donor_policy='last504closed_source_sessions_before_quality_then_require_initial_and_all_future_blocks_complete',
        fallback_policy='at_publication_fallback_original022_if_initial23to00_incomplete_or_any_required_signature_has_fewer60closed_donor_sessions; futurequerycompletenessNEVERgates_prediction',
        pause_policy='separate_contiguous_subblocks_signatures_include_duration_clock_and_reopening_gap; no returncomputed; explicit reopening_jump_model_required_or_whole_publicationfallback',
        limitations=['No ATR read, so no normalized-price feasibility or source eligibility claim',
            'Full future completeness is an after-close donor diagnostic, unavailable for current-query gating',
            'Exact runtime fit cadence may differ if first monthly input invalid; no validity/outcome flags accessed here',
            'Blocks are dependent within sessions; support counts mean distinct source sessions per signature, never independent days per block',
            'Receipt latency uncertified; exact original bar-end availability only',
            'No model architecture, kernel, transition estimator, K or path budget selected by this study'],
        price_columns_decoded=0,volume_columns_decoded=0,ATR_fields_used=0,target_fields_used=0,
        holdout_price_rows_read=0,fits=0,predictive_scores=0,code=CODE,code_sha256=sha(CODE))
    # Convert only timestamps; aggregate artifact contains no prices/individual blocks.
    for item in monthly:
        if item['latest_donor_end'] is not None:item['latest_donor_end']=item['latest_donor_end'].isoformat()
    raw=(json.dumps(manifest,indent=2,allow_nan=False)+'\n').encode();path=ROOT/OUTPUT
    if path.exists():assert path.read_bytes()==raw,'Immutable feasibility differs'
    else:path.write_bytes(raw)
    print(json.dumps(dict(output=OUTPUT,sha256=sha(OUTPUT),publication_metadata_counts=dict(publication_counts),
        signature_types=len(signature_counts),calendar_templates=len(templates),fits=0,predictive_scores=0),indent=2))


if __name__=='__main__':main()
