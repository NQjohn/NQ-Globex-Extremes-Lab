"""Audit only: no fitting, scoring, or final-test access."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.data.cme_calendar import build_calendar,calendar_rows_for_csv
from src.data.audited_dataset import prepare_snapshots

ROOT=Path(__file__).resolve().parents[1]


def main():
    calendar=build_calendar()
    data=pd.read_parquet(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet')
    examples,ledger,rolls=prepare_snapshots(data,calendar)
    folder=ROOT/'results/audit_calendar_rollovers_v2'
    folder.mkdir(exist_ok=True)
    calendar_rows_for_csv(calendar).to_csv(ROOT/'configs/cme_nq_calendar_2017_2024_v2.csv',index=False)
    closed=calendar[~calendar.is_open][['session','status','evidence']]
    closed.to_csv(folder/'closed_dates.csv',index=False)
    ledger.to_csv(folder/'session_audit.csv',index=False)
    rolls.to_csv(folder/'rollover_audit.csv',index=False)
    summary={'scope':'2017-2024 only; no predictive metrics used to audit rules',
        'holdout_start':'2025-01-01','holdout_price_rows_read':0,
        'calendar_status':'CME regular rules reviewed; holiday exceptions not fully annual-CME-certified',
        'open_sessions':len(ledger),'target_complete':int(ledger.target_complete.sum()),
        'regular_target_complete':int(ledger.loc[ledger.calendar_verified,'target_complete'].sum()),
        'rollovers':len(rolls),'rollovers_without_atr_reset':int((~rolls.atr_warmup_reset).sum()),
        'features_valid':{m:int(ledger[m+'_feature_valid'].sum()) for m in examples},
        'validation':{},'missing_data_dates':ledger.loc[~ledger.target_complete,'session'].tolist(),
        'input_cache_sha256':hashlib.file_digest((ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet').open('rb'),'sha256').hexdigest()}
    val=ledger[ledger.session>='2019-01-01']
    summary['validation']={'sessions':len(val),'complete_targets':int(val.target_complete.sum()),
        'missing_slots':int(val.missing_slots.sum()),'outside_calendar_bars':int(val.outside_calendar_bars.sum()),
        'feature_missing':{m:int((~val[m+'_feature_valid']).sum()) for m in examples},
        'rollovers':int(val.rollover.sum()),'target_incomplete_dates':val.loc[~val.target_complete,'session'].tolist()}
    for mode,ex in examples.items():
        rows=[r for r in ex if r['session']>='2019-01-01']
        summary['validation'][mode+'_reasons']=pd.Series([r['input_reason'] for r in rows if r['input_reason']]).value_counts().to_dict()
    (folder/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':
    main()
