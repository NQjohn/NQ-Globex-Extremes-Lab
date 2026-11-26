"""Independent phase-feature reconstruction and matched Scott replay for v42."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.audit_kernel_mixture_v41 import manual_bandwidth,manual_candidates,manual_scores

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-050'
FIELDS=['prior_phase_available','prior_phase_00_0930_share',
        'prior_phase_0930_1600_share','prior_phase_1600_end_share']


def read(filename):return json.loads((ROOT/filename).read_text(encoding='utf-8'))


def sha(filename):return hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()


def independent_shares(bars,session):
    """Same-contract adjacent returns; interruptions restart at current open."""
    z=bars.sort_values('timestamp')
    close=z.close.to_numpy(dtype=float);opening=z.open.to_numpy(dtype=float)
    prior=np.r_[np.nan,close[:-1]]
    adjacent=((z.timestamp.diff()==pd.Timedelta(minutes=5))&
              (z.contract==z.contract.shift())).to_numpy()
    increments=np.log(close/np.where(adjacent,prior,opening))
    local=z.timestamp.dt.tz_convert('America/New_York')
    minutes=(local.dt.hour*60+local.dt.minute).to_numpy()
    closing_day=(local.dt.strftime('%Y-%m-%d')==session).to_numpy()
    variance=increments**2;total=float(variance.sum())
    assert np.isfinite(total) and total>0
    masks=[closing_day&(minutes<570),closing_day&(minutes>=570)&(minutes<960),
           closing_day&(minutes>=960)]
    return np.array([float(variance[m].sum())/total for m in masks])


def verify_feature_lineage(manifest,fm):
    from src.data.cme_calendar import build_calendar,expected_grid
    from scripts.verify_midnight_target30_v9 import verify_features,check_fences,timestamp
    assert fm['new_columns']==FIELDS and fm['rows']==4130
    assert sha(fm['input'])==fm['input_sha256']
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert str(fm['output']).replace('\\','/')==str(manifest['feature_input']).replace('\\','/')
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    parent=read(fm['parent_feature_manifest'])
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    assert parent['output_sha256']==fm['input_sha256']
    assert sha(fm['bar_cache'])==fm['bar_cache_sha256']==parent['bar_cache_sha256']
    assert sha(fm['feature_groups'])==fm['feature_groups_sha256']
    assert read(fm['feature_groups'])['prior_phase']==FIELDS
    for mapping in ['code_files_sha256','calendar_source_sha256']:
        for filename,digest in fm[mapping].items():assert sha(filename)==digest
    assert sha(fm['protocol'])==fm['protocol_sha256']
    assert not fm['calendar_certification_changed'] and not fm['receipt_times_certified']
    assert not fm['final_test_opened'] and not fm['predictive_metrics_calculated']
    assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    old,new=read(fm['input']),read(fm['output']);assert len(old)==len(new)==4130
    daily={r['session']:r for r in old if r['mode']=='globex_open'}
    bars=pd.read_parquet(ROOT/fm['bar_cache'])
    assert bars.timestamp.max()<pd.Timestamp('2025-01-01T00:00Z')
    local=bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    grouped={s:g for s,g in bars.groupby('session',sort=False)};empty=bars.iloc[:0]
    calendar=[r for r in build_calendar().to_dict('records') if r['is_open']]
    profiles={}
    for c in calendar:
        sid=c['session'];snapshot=daily.get(sid);end=pd.Timestamp(c['end'])
        contract=None if snapshot is None else snapshot.get('contract');grid=expected_grid(c)
        d=grouped.get(sid,empty)
        d=d[(d.contract==contract)&(d.timestamp>=c['start'])&(d.available_at<=end)]
        in_grid=d[d.timestamp.isin(grid)].sort_values('timestamp',kind='stable')
        pauses=pd.Series(False,index=d.index)
        segments=sorted(c['segments'],key=lambda pair:pair[0])
        for (_,left),(right,_) in zip(segments,segments[1:]):pauses|=(d.timestamp>=left)&(d.timestamp<right)
        outside=(~d.timestamp.isin(grid))&~pauses
        latest=in_grid.available_at.max() if len(in_grid) else None
        shares=None;reason=None
        if snapshot is None:reason='prior_snapshot_missing'
        elif contract is None:reason='prior_contract_missing'
        elif not snapshot['training_valid']:reason='prior_training_invalid'
        elif d.timestamp.duplicated().any():reason='prior_duplicate_source_bars'
        elif outside.any():reason='prior_unexpected_source_bars'
        elif len(in_grid)!=len(grid) or not pd.DatetimeIndex(in_grid.timestamp).equals(grid):reason='prior_grid_incomplete'
        elif not (in_grid.available_at==in_grid.timestamp+pd.Timedelta(minutes=5)).all():reason='prior_bar_availability_invalid'
        else:
            prices=in_grid[['open','close']].to_numpy(dtype=float)
            if not np.isfinite(prices).all() or (prices<=0).any():reason='prior_increment_prices_invalid'
            else:
                try:shares=independent_shares(in_grid,sid)
                except AssertionError:reason='prior_total_rv_nonpositive'
        profiles[sid]=dict(contract=contract,end=end,latest=latest,expected=len(grid),observed=len(in_grid),
                           outside=int(outside.sum()),pause=int(pauses.sum()),reason=reason,shares=shares,
                           verified=bool(c['verified']))
    count=0;available=0
    for a,b in zip(old,new):
        assert a['session']==b['session']<'2025-01-01'
        for k,v in a.items():
            if k=='features':
                assert all(b[k][f]==value for f,value in v.items())
                assert set(b[k])==set(v)|set(FIELDS)
            else:assert b[k]==v,(a['session'],k,'legacy changed')
        cut=pd.Timestamp(b['cutoff']);closed=[c for c in calendar if c['end']<=cut]
        previous=max(closed,key=lambda c:c['end']) if closed else None
        expected=dict(zip(FIELDS,[0.,None,None,None]))
        if previous is None:
            assert b['prior_phase_source_session'] is None and b['prior_phase_available_at'] is None
            assert b['prior_phase_reason']=='no_closed_prior_session'
        else:
            p=profiles[previous['session']]
            assert b['prior_phase_source_session']==previous['session']
            assert b['prior_phase_source_contract']==p['contract']
            assert pd.Timestamp(b['prior_phase_source_end'])==p['end']<=cut
            assert pd.Timestamp(b['prior_phase_available_at'])==p['end']
            assert (None if b['prior_phase_source_latest'] is None else pd.Timestamp(b['prior_phase_source_latest']))==p['latest']
            for key,value in [('expected_bars',p['expected']),('observed_bars',p['observed']),
                              ('outside_bars',p['outside']),('ignored_pause_bars',p['pause']),('calendar_verified',p['verified'])]:
                assert b['prior_phase_'+key]==value,(b['session'],key)
            reason=('current_contract_missing' if b.get('contract') is None else
                    'prior_contract_mismatch' if b['contract']!=p['contract'] else p['reason'])
            assert b['prior_phase_reason']==reason
            if reason is None:
                assert p['shares'] is not None
                expected=dict(zip(FIELDS,[1.,*p['shares']]))
        for key,value in expected.items():
            actual=b['features'][key]
            if value is None:assert actual is None
            else:assert abs(actual-value)<1e-12,(b['session'],key,actual,value)
        check_fences(b,timestamp(b['cutoff']),('prior feature',b['session']))
        available+=int(b['features'][FIELDS[0]]==1);count+=1
    assert count==4130
    result=dict(rows_reconstructed=count,available_rows=available,source_profiles=len(profiles),
        legacy_fields_unchanged=True,phase_shares_recomputed_independently=True,holdout_price_rows_read=0)
    (ROOT/'results/PRIOR_PHASE_V42_FEATURE_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    eligible=[r for r in new if r['mode']=='midnight' and '2019-01-01'<=r['session']<='2024-12-31']
    assert len(eligible)==1551
    return fm,eligible


def independent_mask(row,kind):
    features=dict(row['features'])
    for key in FIELDS:
        if kind=='blank':features[key]=None
        elif kind=='availability' and key!=FIELDS[0]:
            features[key]=0. if features.get(key) is not None and np.isfinite(features[key]) else None
    return {**row,'features':features}


def main():
    from experiments.run_extensions_v7 import publication_query
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    cfg=read('configs/midnight_prior_phase_v42.json')
    run=read(f'results/{EXP}.json');assert cfg==run['config']
    assert sha(cfg['feature_input'])==cfg['prior_phase_feature_sha256']
    assert sha(cfg['feature_manifest'])==cfg['prior_phase_manifest_sha256']
    assert sha('src/models/prior_phase_v42.py')==cfg['prior_phase_model_sha256']
    data=[r for r in read(cfg['feature_input']) if r['mode']=='midnight']
    for r in data:
        assert r['session']<'2025-01-01'
        for field in ['cutoff','end','feature_source_latest']:
            if r.get(field) is not None:r[field]=pd.Timestamp(r[field])
    groups=read(cfg['feature_groups_file'])
    columns=[c for g in cfg['feature_sets']['prior_context'] for c in groups[g]]
    outputs={kind:{wm:{r['session']:r for r in read(f'data/processed/{EXP}_midnight_phase_{kind}__prior_context_{wm}_journal.json')}
                   for wm in ['W1','W2']} for kind in ['blank','availability','values']}
    count=0;max_mass_error=0.;ready_queries=0
    for kind in ['blank','availability','values']:
        model=SmoothRectangle(columns,'scott')
        for i,current in enumerate(data):
            if current['session']<cfg['evaluation_start']:continue
            history=[r for r in data[:i] if r['training_valid'] and r['end']<=current['cutoff']][-504:]
            if not current['valid'] or len(history)<60:continue
            query=publication_query(current)
            masked=independent_mask(query,kind)
            fit_history=[independent_mask(r,kind) for r in history]
            if kind=='values':
                # Availability control must preserve the complete missingness pattern.
                availability=independent_mask(query,'availability')
                assert [query['features'].get(k) is None for k in FIELDS]==[availability['features'].get(k) is None for k in FIELDS]
            for wm in ['W1','W2']:
                prediction=model.forecast(fit_history,masked,wm)
                stored=outputs[kind][wm][current['session']]
                for key in ['hod_zone','lod_zone','width_cap','state_probabilities']:
                    assert np.array_equal(prediction[key],stored[key]),(kind,wm,current['session'],key)
                bands=manual_bandwidth(model.y,model.w,current['atr'])
                assert abs(float(1/np.sum(model.w**2))-stored['effective_support'])<1e-10
                assert np.allclose(bands,stored['kernel_bandwidth_atr'],rtol=0,atol=1e-12)
                high,low=manual_candidates(model.y,model.w,query,wm)
                scores=manual_scores(model.y,model.w,bands,query,wm,high,low)
                u,v=np.unravel_index(np.argmax(scores),scores.shape)
                assert stored['hod_zone'][0]==float(high[u]) and stored['lod_zone'][1]==float(low[v])
                error=abs(float(scores[u,v])-stored['predictive_rectangle_mass'])
                max_mass_error=max(max_mass_error,error);assert error<1e-12
                assert stored['prior_phase_mode']==kind
                assert stored['prior_phase_context_available']==bool(query['features'][FIELDS[0]]==1)
                count+=1
            ready_queries+=1
        print('phase replay',kind,count,flush=True)
    assert count==9270 and ready_queries==4635
    result=dict(experiment_id=EXP,matched_outputs_recomputed=count,ready_model_queries=ready_queries,
        max_rectangle_mass_error=max_mass_error,holdout_price_rows_read=0,
        disclosure='Forest and Scott replay shared; input masking, bandwidth, candidate grid and CDF arithmetic independently checked')
    (ROOT/f'results/{EXP}_PHASE_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
