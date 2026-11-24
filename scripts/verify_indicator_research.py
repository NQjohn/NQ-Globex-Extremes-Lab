"""Audit native input, snapshot fences, and optionally each experiment journal."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from src.evaluation.metrics import evaluate
from src.prediction.zones import width

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def digest(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def input_checks():
    native=read('data/manifests/native_preholdout_v4.json');features=read('data/manifests/indicator_features_v4.json')
    assert native['holdout_price_rows_read']==features['holdout_price_rows_read']==0
    assert digest(native['cache'])==native['cache_sha256']==features['input_sha256']
    assert digest(features['output'])==features['output_sha256']
    assert digest(native['contract_ledger'])==native['contract_ledger_sha256']
    source=read('data/manifests/databento_preholdout_v2.json');raw=pq.ParquetFile(source['source']);idx=raw.schema.names.index('ts_event')
    for i in native['selected_row_groups']:assert raw.metadata.row_group(i).column(idx).statistics.max<pd.Timestamp('2025-01-01T00:00Z')
    assert not set(native['unread_boundary_row_groups'])&set(native['selected_row_groups'])
    rows=read(features['output'])
    for e in rows:
        assert e['session']<'2025-01-01'
        assert e['feature_source_latest'] is None or pd.Timestamp(e['feature_source_latest'])<=pd.Timestamp(e['cutoff'])
        assert pd.Timestamp(e['cutoff'])<pd.Timestamp('2025-01-01T00:00Z')
    for mode in ['globex_open','midnight']:
        journal=read(f'data/processed/EXP-20261124-006_{mode}_conditional_joint_mass_W1_journal.json')
        existing={e['session']:e for e in rows if e['mode']==mode}
        for before in journal:
            after=existing[before['session']]
            for key in ['anchor','atr','observed','hod','lod','training_valid','valid','contract','cutoff','end']:
                assert before[key]==after[key],(mode,before['session'],key)
    # Sample both regular and anomalous days, independently reaggregate native bars.
    ledger=pd.read_csv(ROOT/native['contract_ledger']);ledger=ledger[ledger.contract.notna()]
    ledger['quarter']=ledger.session.str[:4]+'Q'+((pd.to_datetime(ledger.session).dt.month-1)//3+1).astype(str)
    dates=ledger.groupby('quarter').session.first().tolist()+['2019-03-01','2020-03-31','2020-06-30']
    fine=pd.read_parquet(ROOT/native['cache'],filters=[('session','in',dates)])
    fine['timestamp']=fine.timestamp.dt.floor('5min')
    coarse=fine.groupby(['session','contract','timestamp'],sort=True).agg(open=('open','first'),high=('high','max'),low=('low','min'),close=('close','last'),volume=('volume','sum')).reset_index()
    old=pd.read_parquet(ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet')
    old=old.merge(coarse[['contract','timestamp']],on=['contract','timestamp'],how='inner',validate='one_to_one')
    joined=coarse.merge(old,on=['contract','timestamp'],suffixes=('_native','_old'),validate='one_to_one')
    assert len(joined)==len(coarse)
    for k in ['open','high','low','close','volume']:np.testing.assert_allclose(joined[k+'_native'],joined[k+'_old'],rtol=0,atol=1e-9)
    report=dict(snapshot_rows=len(rows),validation_labels_and_anchors_unchanged=True,native_reaggregated_bars_verified=len(joined),
        sampled_sessions=len(dates),hash_checks='passed',publication_fences='passed',holdout_price_rows_read=0)
    (ROOT/'results/indicator_feature_audit_v4/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report,flush=True)

def experiment_checks(exp):
    run=read(f'results/{exp}.json');manifest=read(f'data/manifests/{exp}.json')
    assert digest(manifest['feature_input'])==manifest['feature_input_sha256']
    assert manifest['holdout_price_rows_read']==0
    lookup={(r['mode'],r['model'],r['width_model']):r for r in run['results']}
    count=published=0
    for item in manifest['journals']:
        assert digest(item['file'])==item['sha256']
        rows=read(item['file']);assert len(rows)==item['rows']==1551
        first=rows[0]
        mode=first.get('mode') or ('midnight' if '_midnight_' in item['file'] else 'globex_open')
        model=first['feature_set'];wm=Path(item['file']).stem.split('_')[-2]
        for e in rows:
            count+=1;cut=pd.Timestamp(e['cutoff'])
            assert e['session']<'2025-01-01' and cut<pd.Timestamp('2025-01-01T00:00Z')
            assert cut.tz_convert('America/New_York').hour==(18 if mode=='globex_open' else 0)
            for key in ['feature_source_latest','training_latest_end','model_fit_cutoff']:
                if e.get(key) is not None:assert pd.Timestamp(e[key])<=cut
            if e['hod_zone'] is None:assert e['lod_zone'] is None and e['reason'];continue
            published+=1;cap=width(wm,e['anchor']);assert abs(e['width_cap']-cap)<1e-9
            for key in ['hod_zone','lod_zone']:
                lo,hi=e[key];assert 0<=hi-lo<=cap+1e-9 and lo*4==round(lo*4) and hi*4==round(hi*4)
        actual=evaluate(rows);expected=lookup[(mode,model,wm)]['metrics']
        for key in ['sessions','valid_predictions','missing_predictions','unscorable_targets','joint_accuracy','hod_accuracy','lod_accuracy']:
            assert actual[key]==expected[key]
        if exp.endswith('007') and model=='base':
            old=read(f'data/processed/EXP-20261124-006_{mode}_conditional_joint_mass_{wm}_journal.json')
            for a,b in zip(old,rows):
                assert a['session']==b['session'] and a['hod_zone']==b['hod_zone'] and a['lod_zone']==b['lod_zone'],'Control must reproduce previous baseline'
    report=dict(experiment_id=exp,journals=len(manifest['journals']),rows_verified=count,forecasts_verified=published,
        holdout_price_rows_read=0,width_violations=0,tick_violations=0,metric_recomputation='passed',hash_checks='passed')
    (ROOT/f'results/{exp}_VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report,flush=True)

if __name__=='__main__':
    experiment_checks(sys.argv[1]) if len(sys.argv)>1 else input_checks()
