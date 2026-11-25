"""Independent data-lineage, width, cutoff and control-parity audit for batch013."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from src.evaluation.metrics import evaluate
from src.prediction.zones import width
from experiments.run_extensions_v7 import state_report

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-013'
def read(p):return json.loads((ROOT/p).read_text())
def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    global EXP
    if len(sys.argv)>1:EXP=sys.argv[1]
    assert EXP in ['EXP-20261125-013','EXP-20261125-014']
    fm=read('data/manifests/market_math_features_v8.json')
    assert sha(fm['input'])==fm['input_sha256'] and sha(fm['output'])==fm['output_sha256']
    assert sha(fm['bar_cache'])==fm['bar_cache_sha256']
    assert sha('configs/macro_schedules_v8.json')==fm['macro_config_sha256']
    old=read(fm['input']);new=read(fm['output'])
    assert len(old)==len(new)==4130
    for a,b in zip(old,new):
        assert a['session']==b['session']<'2025-01-01'
        for key in a:
            if key not in ['features','feature_source_latest']:assert a[key]==b[key],key
        for key,v in a['features'].items():assert b['features'][key]==v,key
        cut=pd.Timestamp(b['cutoff'])
        for key in ['feature_source_latest','math_gjr_fit_end']:
            if b[key] is not None:assert pd.Timestamp(b[key])<=cut
        for k in ['CPI','PPI','NFP']:
            if b['features']['macro_bls_known']==0:assert b['features']['macro_'+k] is None
        if b['features']['macro_fomc_known']==0:assert b['features']['macro_FOMC'] is None
    manifest=read(f'data/manifests/{EXP}.json');run=read(f'results/{EXP}.json')
    assert manifest['feature_input_sha256']==fm['output_sha256']
    config='configs/market_math_v8.json' if EXP.endswith('013') else 'configs/market_math_scaled_v8.json'
    assert manifest['config_sha256']==sha(config)
    assert manifest['holdout_price_rows_read']==fm['holdout_price_rows_read']==0
    lookup={(r['mode'],r['model'],r['width_model']):r for r in run['results']}
    count=published=0;controls=[]
    for item in manifest['journals']:
        assert sha(item['file'])==item['sha256']
        rows=read(item['file']);assert len(rows)==1551
        mode=rows[0]['mode'];model=rows[0]['feature_set'];wm=Path(item['file']).stem.split('_')[-2]
        for r in rows:
            count+=1;cut=pd.Timestamp(r['cutoff'])
            assert r['session']<'2025-01-01' and cut<pd.Timestamp('2025-01-01T00:00Z')
            for key in ['feature_source_latest','math_gjr_fit_end','training_latest_end','model_fit_cutoff']:
                if r.get(key) is not None:assert pd.Timestamp(r[key])<=cut,key
            if r['state_probabilities'] is not None:
                p=np.array(r['state_probabilities']);assert np.isfinite(p).all() and (p>=0).all() and abs(p.sum()-1)<1e-9
            if r['hod_zone'] is None:assert r['lod_zone'] is None and r['reason'];continue
            if EXP.endswith('014'):
                assert r['target_scale'] in ['ewma94','gjr_sigma','har_range','mad20']
                assert np.isfinite(r['target_scale_factor']) and r['target_scale_factor']>0
            published+=1;cap=width(wm,r['anchor']);assert cap==r['width_cap']
            for key in ['hod_zone','lod_zone']:
                lo,hi=r[key];assert lo<=hi and hi-lo<=cap+1e-9
                assert lo*4==round(lo*4) and hi*4==round(hi*4)
            if mode=='midnight':assert r['hod_zone'][0]>=r['observed'][0] and r['lod_zone'][1]<=r['observed'][1]
        result=lookup[(mode,model,wm)]
        assert evaluate(rows)==result['metrics']
        assert state_report(rows)==result['formation_probability_metrics']
        if model=='leaf_forest__control':
            oldname='path' if mode=='globex_open' else 'liquidity'
            previous=read(f'data/processed/EXP-20261124-012_{mode}_leaf_forest__{oldname}_{wm}_journal.json')
            for a,b in zip(previous,rows):
                for k in ['session','anchor','atr','hod','lod','hod_zone','lod_zone','width_cap','state_probabilities']:
                    assert a.get(k)==b.get(k),(mode,wm,k,a['session'])
            controls.append([mode,wm,'identical_forecasts'])
    result=dict(experiment_id=EXP,journals=len(manifest['journals']),rows_verified=count,
        forecasts_verified=published,feature_rows_verified=len(new),legacy_features_unchanged=True,
        controls=controls,metric_and_state_recomputation='passed',sha256='passed',
        width_violations=0,tick_violations=0,publication_fence_violations=0,holdout_price_rows_read=0)
    (ROOT/f'results/{EXP}_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
