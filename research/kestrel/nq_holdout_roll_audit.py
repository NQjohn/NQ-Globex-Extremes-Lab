"""Additional nonprice metadata audit; raw NQ parquet row groups are never decoded."""
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from .nq_n01 import ROOT,DATA,OUT,PRIVATE,save,digest

MONTHS=dict(zip('FGHJKMNQUVXZ',range(1,13)))

def maturity(symbol,day):
    match=re.fullmatch(r'NQ([FGHJKMNQUVXZ])(\d{1,2})',symbol)
    if not match:return None
    suffix=int(match[2]);year=pd.Timestamp(day).year
    if len(match[2])==2:yyyy=2000+suffix
    else:
        yyyy=year//10*10+suffix
        if yyyy<year-1:yyyy+=10
    return yyyy*12+MONTHS[match[1]]

def main():
    audit=json.loads((OUT/'data_audit.json').read_text(encoding='utf-8'))
    d=pd.read_parquet(DATA,columns=['instrument_id','contract','timestamp','available_at'])
    assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    pairs=d[['instrument_id','contract']].drop_duplicates()
    unique=bool((pairs.groupby('instrument_id').contract.nunique()==1).all())
    assert unique,'Date-aware mapping required before accepting reused instrument IDs'
    symbols=dict(zip(pairs.instrument_id.astype(int),pairs.contract));transitions=[];previous=None
    for r in audit['sessions']:
        if r['contract'] is None:continue
        symbol=symbols[r['contract']]
        if previous is not None and previous['symbol']!=symbol:
            old=maturity(previous['symbol'],r['day']);new=maturity(symbol,r['day'])
            transitions.append(dict(day=r['day'],previous=previous['symbol'],selected=symbol,backward=bool(new<old)))
        previous=dict(symbol=symbol)
    raw=Path('C:/Users/John/Documents/NQ.parquet');p=pq.ParquetFile(raw);column=p.schema.names.index('ts_event')
    fence=pd.Timestamp('2025-01-01',tz='UTC');safe=mixed=later=0;last=None
    for i in range(p.metadata.num_row_groups):
        s=p.metadata.row_group(i).column(column).statistics
        if not s or not s.has_min_max:continue
        minimum=pd.Timestamp(s.min);maximum=pd.Timestamp(s.max)
        if maximum<fence:safe+=1
        elif minimum<fence:mixed+=1
        else:later+=1
        last=maximum
    ages={}
    for clock in ['18:00','00:00']:
        rr=[]
        for name in ['development.json','evaluation_private.json']:
            rows=json.loads((PRIVATE/name).read_text(encoding='utf-8'))
            rr.extend(r['anchor_age_seconds'] for r in rows if r['clock']==clock and r['method']=='median' and r['anchor_age_seconds'] is not None)
        ages[clock]=dict(n=len(rr),quantiles_seconds=np.quantile(rr,[0,.5,.9,1]).tolist())
    result=dict(status='metadata_audit_not_global_holdout_integrity_certificate',
        selected_contract_changes=len(transitions),backward_maturity_changes=sum(t['backward'] for t in transitions),
        unique_ID_symbol_mapping=unique,distinct_contracts=len(pairs),transitions=transitions,anchor_age=ages,
        isolated_data_sha256=digest(DATA),raw_metadata=dict(path=str(raw),rows=p.metadata.num_rows,row_groups=p.metadata.num_row_groups,
            groups_entirely_before2025=safe,boundary_groups=mixed,groups_starting2025plus=later,last_timestamp=str(last),price_row_groups_decoded=0),
        final_test_opened=False,global_all2025plus_unseen=False,
        known_prior_exposure='Existing Kestrel NQ fixtures in November2026; these dates are outside this raw file ending August2026',
        conclusion='No designated holdout consumed here. Global integrity cannot be certified from filesystem metadata; scope and prior access inventory required before any use.',
        source_sha256=digest(Path(__file__)))
    save(OUT/'holdout_rollover_metadata.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ['transitions']},indent=2))

if __name__=='__main__':main()
