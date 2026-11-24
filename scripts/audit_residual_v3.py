"""Investigate residuals from preholdout cache only; never fit or score."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.data.cme_calendar import build_calendar,expected_grid

ROOT=Path(__file__).resolve().parents[1]

def main():
    d=pd.read_parquet(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet')
    assert d.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    c=build_calendar().set_index('session')
    cases=json.loads((ROOT/'results/EXP-20261124-002_RESIDUAL_CASES.json').read_text())
    for x in cases:
        r=c.loc[x['session']]
        z=d[(d.contract==x['contract'])&(d.timestamp>=r.start)&(d.timestamp<r.start+pd.Timedelta(hours=24))]
        a=z[z.timestamp.isin(expected_grid(r))]
        b=z[~z.timestamp.isin(expected_grid(r))]
        absent=expected_grid(r).difference(pd.DatetimeIndex(a.timestamp))
        other=d[(d.contract!=x['contract'])&d.timestamp.isin(absent)]
        traded_elsewhere=set(other.timestamp)
        x['missing_slots_with_other_outright_prints']=len(traded_elsewhere)
        x['missing_slots_without_any_outright_print']=len(absent)-len(traded_elsewhere)
        x['other_contract_activity_note']='Same vendor, not independent evidence of feed completeness; no substitution of contracts'
        x['outside_extrema_invariant']=bool(len(a) and (not len(b) or (b.high.max()<=a.high.max() and b.low.min()>=a.low.min())))
        x['outside_events']=[{k:str(v) for k,v in t.items()} for t in b[['timestamp','first_event','last_event','printed_seconds']].to_dict('records')]
        print(x['session'],x['missing_slots'],x['outside_calendar_bars'],x['outside_extrema_invariant'],x['outside_events'],flush=True)
    dest=ROOT/'results/audit_residual_v3'
    dest.mkdir(exist_ok=True)
    (dest/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')

if __name__=='__main__': main()
