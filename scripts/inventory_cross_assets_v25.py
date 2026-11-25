"""Inspect only timestamps and schemas of bounded local cross-asset candidates."""
import hashlib,json,sys
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
CANDIDATES=[*(('D:/Projets/PKiller/data/bars/'+s+'_'+tf+'.csv','time',s)
    for s in ['ES','YM','RTY'] for tf in ['1m','5m']),
    ('D:/Projets/lod_hod_final/data/es_5m.parquet','ts','ES'),
    ('D:/Projets/lod_hod_final/data/es_1m.parquet','ts','ES'),
    ('D:/Projets/lod_hod_final/data/raw/ES1_5m_20260924.csv','time','ES'),
    ('C:/Users/John/Downloads/PEPPERSTONE_EURUSD, 12.csv','time','EURUSD'),
    ('D:/Projets/sct/data/market/PEPPERSTONE_EURUSD_2m.csv','time','EURUSD'),
    ('D:/Projets/luxalgo/data_cfd/blackbull_eurusd_p_m1.parquet','__index_level_0__','EURUSD'),
    ('D:/Projets/luxalgo/data_cfd/blackbull_xauusd_m1.parquet','__index_level_0__','XAUUSD'),
    ('D:/Projets/luxalgo/data_cfd/blackbull_ger40_m1.parquet','__index_level_0__','GER40')]


def main():
    records=[]
    for filename,column,symbol in CANDIDATES:
        assert symbol in ['ES','YM','RTY','EURUSD','XAUUSD','GER40'] and 'nq' not in Path(filename).name.lower()
        p=Path(filename)
        if not p.exists():
            records.append(dict(path=p.as_posix(),symbol=symbol,status='missing'));continue
        if p.suffix=='.parquet':
            pf=pq.ParquetFile(p);columns=pf.schema_arrow.names
            values=pf.read(columns=[column]).column(column).to_pandas()
        else:
            columns=pd.read_csv(p,nrows=0).columns.tolist()
            values=pd.read_csv(p,usecols=[column])[column]
        numeric=pd.api.types.is_numeric_dtype(values)
        times=pd.to_datetime(values,unit='s',utc=True,errors='raise') if numeric else pd.to_datetime(values,utc=True,format='mixed',errors='raise')
        assert times.notna().all()
        with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        records.append(dict(path=p.as_posix(),symbol=symbol,status='time_column_checked',
            timestamp_column=column,timestamp_interpretation='epoch_seconds' if numeric else 'stored_datetime_UTC_or_naive_assumed_UTC',
            rows=len(times),minimum=str(times.min()),maximum=str(times.max()),
            before_2025=int((times<pd.Timestamp('2025-01-01',tz='UTC')).sum()),
            between_2017_2024=int(((times>=pd.Timestamp('2017-01-01',tz='UTC'))&(times<pd.Timestamp('2025-01-01',tz='UTC'))).sum()),
            columns=columns,sha256=digest,price_columns_decoded=0,
            historical_receipts_certified=False,contract_adjustment_policy_verified=False))
    output=dict(scope='Bounded named local ES/YM/RTY/EURUSD/XAUUSD/GER40 candidates after filename inventory',
        records=records,price_columns_decoded=0,nq_final_test_rows_decoded=0,
        limitations=['Not an exhaustive inventory of all drives, archives, files or remote accounts',
            'Timestamp coverage alone does not establish availability, source license, contract policy or useful predictive information',
            'Naive external datetimes assumed UTC for inventory only, not approved as model features',
            'Hashes read file bytes without decoding any price column; no licensed observations redistributed'])
    (ROOT/'data/manifests/cross_asset_inventory_v25.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([dict(symbol=r['symbol'],path=r['path'],minimum=r.get('minimum'),maximum=r.get('maximum'),before_2025=r.get('before_2025')) for r in records],indent=2))


if __name__=='__main__':main()
