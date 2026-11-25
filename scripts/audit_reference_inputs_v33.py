"""Audit pinned private reference copies and preserved native input provenance."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUTPUT='data/manifests/reference_input_audit_v33.json'


def blob_hash(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def pinned_copy_transform(raw,expected):
    if blob_hash(raw)==expected:return 'byte_exact'
    if raw.endswith(b'\n') and blob_hash(raw[:-1])==expected:return 'one_appended_LF'
    raise ValueError('Pinned source content mismatch beyond the declared single appended LF')


def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read(p):return json.loads((ROOT/p).read_text())


def reconstruct_audit():
    refs=read('research/indicators/reference_sources_v4.json');copies=[]
    for r in refs:
        raw=(ROOT/r['local_path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r['local_sha256']
        transform=pinned_copy_transform(raw,r['git_blob_sha'])
        copies.append(dict(repository=r['repository'],path=r['path'],git_blob_sha=r['git_blob_sha'],
            local_sha256=r['local_sha256'],local_copy_transform=transform,raw_source_redistributed=False))
    assert {r['repository'] for r in refs}=={'NQjohn/indicators_TV','NQjohn/Kestrel','NQjohn/josh_hod_lod'}
    old_manifest=read('data/manifests/indicator_features_v4.json');new_manifest=read('data/manifests/market_math_features_v8.json')
    assert sha(old_manifest['output'])==old_manifest['output_sha256']
    assert sha(new_manifest['output'])==new_manifest['output_sha256']
    old=read(old_manifest['output']);new=read(new_manifest['output'])
    groups=read('configs/market_math_feature_groups_v8.json');columns=groups['quant']+groups['kestrel']
    assert len(columns)==20 and len(old)==len(new)==4130
    previous={(r['mode'],r['session']):r for r in old}
    for r in new:
        assert r['session']<'2025-01-01'
        before=previous[(r['mode'],r['session'])]
        assert all(r['features'][k]==before['features'][k] for k in columns)
    events_file='data/processed/indicator_events_v4.parquet';events=pd.read_parquet(ROOT/events_file)
    assert events.available_at.max()<pd.Timestamp('2025-01-01T00:00Z')
    events=events[events.family.isin(['kestrel_15s','kestrel_5s'])]
    by_contract={c:g.sort_values('available_at') for c,g in events.groupby('contract')}
    checks=unavailable=latest_after_minute=0
    for r in old:
        if r['atr'] is None or r['anchor'] is None or r['atr']<=0:
            unavailable+=1;continue
        cut=pd.Timestamp(r['cutoff']);e=by_contract.get(r['contract'],events.iloc[:0])
        e=e[(e.available_at<=cut)&(e.available_at>cut-pd.Timedelta(hours=24))]
        if len(e) and r['feature_source_latest'] is not None:
            latest_after_minute+=int(e.available_at.max()>pd.Timestamp(r['feature_source_latest']))
        for family in ['kestrel_15s','kestrel_5s']:
            for side in ['long','short']:
                part=e[(e.family==family)&(e.side==side)];prefix=family+'_'+side+'_'
                assert r['features'][prefix+'count']==float(len(part))
                if len(part):
                    last=part.iloc[-1]
                    assert r['features'][prefix+'distance']==(last.price-r['anchor'])/r['atr']
                    assert r['features'][prefix+'age']==(cut-last.available_at).total_seconds()/86400
                    assert last.available_at<=cut
                else:
                    assert r['features'][prefix+'distance'] is None and r['features'][prefix+'age'] is None
                checks+=1
    report=dict(source_copies=copies,source_copy_count=len(copies),preserved_feature_columns=columns,
        snapshots_verified=len(new),native_event_feature_groups_recomputed=checks,
        unavailable_scale_snapshots=unavailable,native_event_cache=events_file,
        native_event_cache_sha256=sha(events_file),native_event_rows=len(events),
        old_feature_manifest='data/manifests/indicator_features_v4.json',old_feature_manifest_sha256=sha('data/manifests/indicator_features_v4.json'),
        source_feature_manifest='data/manifests/market_math_features_v8.json',source_feature_manifest_sha256=sha('data/manifests/market_math_features_v8.json'),
        source_reference_manifest='research/indicators/reference_sources_v4.json',source_reference_manifest_sha256=sha('research/indicators/reference_sources_v4.json'),
        event_later_than_minute_metadata_snapshots=latest_after_minute,
        receipt_times_certified=False,tradingview_numerical_parity_certified=False,holdout_price_rows_read=0,
        limitations=['Pinned local copies checked, not current remote HEAD or historical public publication certification',
            'Original copies contain exactly one appended LF; files preserved unchanged, canonical blob proven',
            'Kestrel already native5s/15s, gaps/confirmation-price semantics inspected against pinned personal Pine',
            'Quant is a1m research port, source host timeframe/feed parity not certified',
            'Native event availability explicitly filtered; latest-minute timestamp is not a universal receipt proof',
            'Josh personal reconstruction not active by that name in pinned layout, manual LIT anchor history unavailable'])
    return report


def main():
    report=reconstruct_audit()
    if (ROOT/OUTPUT).exists():assert read(OUTPUT)==report,'Immutable source audit changed'
    else:(ROOT/OUTPUT).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='source_copies'},indent=2))


if __name__=='__main__':main()
