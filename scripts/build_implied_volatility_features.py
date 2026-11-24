from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.features.implied_volatility import prepare_iv,iv_snapshot,IV_COLUMNS
from src.cli import json_safe

ROOT=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    output=ROOT/'data/processed/indicator_examples_iv_v6.json'
    if output.exists():raise FileExistsError('Immutable snapshots')
    source=ROOT/'data/raw/fred_vxn_vix_2016_2024.csv'
    d=prepare_iv(pd.read_csv(source))
    rows=json.loads((ROOT/'data/processed/indicator_examples_v4.json').read_text())
    used=0
    for e in rows:
        cutoff=pd.Timestamp(e['cutoff']);f,available,date=iv_snapshot(d,cutoff,e['anchor'],e['atr'],e['features'])
        e['features'].update(f);e['external_source_available_at']=available;e['external_source_observation_date']=date
        if available is not None:
            assert available<=cutoff;used+=1
            e['feature_source_latest']=max(available,pd.Timestamp(e['feature_source_latest'])) if e['feature_source_latest'] else available
    output.write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/indicator_feature_groups_v4.json').read_text());groups['external']=IV_COLUMNS
    (ROOT/'configs/indicator_feature_groups_iv_v6.json').write_text(json.dumps(groups,indent=2)+'\n')
    manifest=dict(source='FRED / CBOE VXNCLS and VIXCLS',source_csv=str(source.relative_to(ROOT)),source_sha256=digest(source),
        urls=['https://fred.stlouisfed.org/series/VXNCLS','https://fred.stlouisfed.org/series/VIXCLS'],
        downloaded_on='2026-11-24',retained_dates=['2016-01-01','2024-12-31'],rows=len(rows),rows_with_iv=used,
        output=str(output.relative_to(ROOT)),output_sha256=digest(output),input='data/processed/indicator_examples_v4.json',
        input_sha256=digest(ROOT/'data/processed/indicator_examples_v4.json'),holdout_NQ_price_rows_read=0,
        availability='observation date + 2 business dates at 18h NY, conservative assumption not a vintage certificate',
        limitations=['FRED historical series may be revised; historical vintages and exact publication times not certified',
            'server ignored date-range parameters; response dates filtered before numerical parsing, out-of-range rows not retained',
            'CBOE copyrighted series: raw observations not redistributed; source cited',
            'VXN multiplier inherited from Kestrel rebuild, not re-estimated on this validation'])
    (ROOT/'data/manifests/implied_volatility_v6.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('IV snapshots',len(rows),'with lagged source',used,flush=True)

if __name__=='__main__':main()
