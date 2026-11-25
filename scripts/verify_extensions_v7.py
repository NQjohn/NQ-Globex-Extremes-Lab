"""Independent artifact, causal-state and width checks for experiments011/012."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.prediction.zones import width
from src.evaluation.metrics import evaluate
from experiments.run_extensions_v7 import state_report

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    exp=sys.argv[1];run=read(f'results/{exp}.json');manifest=read(f'data/manifests/{exp}.json')
    fm=read(manifest['feature_manifest'])
    incident=read(run['resume_incident'])
    for item in incident['journals']:
        if Path(item['file']).name.startswith(exp):assert sha(item['file'])==item['sha256'],'Resumed journal changed'
    if run.get('threading_resume_incident'):
        for item in read(run['threading_resume_incident'])['journals']:
            assert sha(item['file'])==item['sha256'],'Performance resume changed a journal'
    assert sha(manifest['feature_input'])==manifest['feature_input_sha256']==fm['output_sha256']
    assert sha(fm['bar_cache'])==fm['bar_cache_sha256']
    assert manifest['holdout_price_rows_read']==fm['holdout_price_rows_read']==0
    raw=read(fm['input']);extended=read(fm['output'])
    for a,b in zip(raw,extended):
        for key in ['anchor','atr','observed','hod','lod','valid','training_valid','cutoff','end']:
            assert a[key]==b[key]
        for key,value in a['features'].items():assert b['features'][key]==value
        if b['feature_source_latest']:assert pd.Timestamp(b['feature_source_latest'])<=pd.Timestamp(b['cutoff'])
    lookup={(r['mode'],r['model'],r['width_model']):r for r in run['results']}
    count=published=formed=0
    for item in manifest['journals']:
        assert sha(item['file'])==item['sha256'];rows=read(item['file']);assert len(rows)==1551
        mode=rows[0]['mode'];model=rows[0]['feature_set'];wm=Path(item['file']).stem.split('_')[-2]
        for r in rows:
            count+=1;cut=pd.Timestamp(r['cutoff'])
            assert r['session']<'2025-01-01' and cut<pd.Timestamp('2025-01-01T00:00Z')
            assert cut.tz_convert('America/New_York').hour==(18 if mode=='globex_open' else 0)
            for key in ['feature_source_latest','training_latest_end','model_fit_cutoff','external_source_available_at']:
                if r.get(key) is not None:assert pd.Timestamp(r[key])<=cut
            if mode=='globex_open':assert r['true_extension_state'] is None and r['state_probabilities'] is None
            if r['true_extension_state'] is not None:
                assert r['hod'] is not None and r['lod'] is not None
                h,l=r['observed'];assert r['hod']>=h and r['lod']<=l
                expected=int(r['hod']>h+1e-9)+2*int(r['lod']<l-1e-9)
                assert r['true_extension_state']==expected
                formed+=1
            p=r['state_probabilities']
            if p is not None:
                assert len(p)==4 and np.isfinite(p).all() and min(p)>=-1e-12 and abs(sum(p)-1)<1e-9
            if r['hod_zone'] is None:assert r['lod_zone'] is None and r['reason'];continue
            published+=1;cap=width(wm,r['anchor']);assert cap==r['width_cap']
            assert -1e-9<=r['predictive_rectangle_mass']<=1+1e-9
            for key in ['hod_zone','lod_zone']:
                lo,hi=r[key];assert 0<=hi-lo<=cap+1e-9 and lo*4==round(lo*4) and hi*4==round(hi*4)
            if mode=='midnight':assert r['hod_zone'][0]>=r['observed'][0] and r['lod_zone'][1]<=r['observed'][1]
        actual=evaluate(rows);expected=lookup[(mode,model,wm)]
        for key in ['sessions','valid_predictions','missing_predictions','unscorable_targets','joint_accuracy','hod_accuracy','lod_accuracy']:
            assert actual[key]==expected['metrics'][key]
        recomputed=state_report(rows)
        assert recomputed==expected['formation_probability_metrics']
    report=dict(experiment_id=exp,journals=len(manifest['journals']),rows_verified=count,forecasts_verified=published,
        realized_states_verified=formed,metric_recomputation='passed',probability_recomputation='passed',
        hashes='passed',width_violations=0,tick_violations=0,publication_fence_violations=0,holdout_price_rows_read=0)
    (ROOT/f'results/{exp}_VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report,flush=True)

if __name__=='__main__':main()
