"""Historical minute to frozen 5m OHLCV parity; no predictive score."""
import json
from pathlib import Path
import pandas as pd
from . import nq_i05_cache as cache
from . import nq_i02 as old
from . import nq_n01 as core


def main():
    freeze=json.loads((cache.OUT/'cache_freeze.json').read_text());manifest=json.loads((cache.OUT/'cache_manifest.json').read_text());assert freeze['builder_sha256']==core.digest(Path(cache.__file__));assert manifest['cache_sha256']==core.digest(cache.CACHE)
    m=pd.read_parquet(cache.CACHE);m['timestamp']=m.timestamp.dt.floor('5min');fields=['open','high','low','close','volume']
    m=m.groupby(['timestamp','instrument_id'],sort=True).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).reset_index()
    five=pd.concat([pd.read_parquet(core.DATA),pd.read_parquet(old.source.base26.NEW)],ignore_index=True);z=m.merge(five[['timestamp','instrument_id']+fields],on=['timestamp','instrument_id'],how='left',validate='one_to_one',suffixes=('_m','_f'));assert len(z)==len(m)
    matched=z[[k+'_f' for k in fields]].notna().all(axis=1);unmatched=z[~matched]
    missing_days=sorted(set(core.daykeys(core.epoch_seconds(unmatched.timestamp))))
    known={d['day']:d['target_known'] for d in json.loads((old.PRIVATE/'development_events.json').read_text())}
    assert all(not known[d] for d in missing_days),'New raw bars absent from reference on a certified target day'
    mismatch=matched&pd.concat([(z[k+'_m']!=z[k+'_f']) for k in fields],axis=1).any(axis=1)
    boundary=z[mismatch];boundary_days=sorted(set(core.daykeys(core.epoch_seconds(boundary.timestamp))))
    assert all(not known[d] for d in boundary_days),'OHLCV mismatch on certified target day'
    old_last=five[five.timestamp<pd.Timestamp('2025-01-01',tz='UTC')].timestamp.max()
    assert len(boundary)==1 and (boundary.timestamp==old_last).all(),'Mismatch is not solely the old truncated terminal bar'
    comparable=matched&~mismatch
    diffs={k:float((z.loc[comparable,k+'_m']-z.loc[comparable,k+'_f']).abs().max()) for k in fields};assert max(diffs.values())==0,diffs
    boundary_diffs={k:float((z.loc[mismatch,k+'_m']-z.loc[mismatch,k+'_f']).abs().max()) for k in fields}
    result=dict(status='PASS_comparable_historical_minute_OHLCV_parity_with_explicit_uncertified_tail',five_minute_bars_compared=int(comparable.sum()),five_minute_bars_not_in_old_cache=len(unmatched),unmatched_session_dates=missing_days,unmatched_targets_remain_unknown=True,old_cache_last_timestamp=str(old_last),truncated_boundary_bars=len(boundary),truncated_boundary_absolute_differences=boundary_diffs,truncated_boundary_session_dates=boundary_days,max_absolute_differences=diffs,duplicate_raw_second_keys=manifest['duplicate_second_keys'],source_manifest_sha256=core.digest(cache.OUT/'cache_manifest.json'),audit_sha256=core.digest(Path(__file__)),availability='bar_end_assumption_not_historical_receipt_certification')
    core.save(cache.OUT/'cache_audit.json',result);print(result,flush=True)


if __name__=='__main__':main()
