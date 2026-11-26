"""Independent event-key selection and arithmetic for next-quarter context.

The original expiry parser and Arrow I/O are shared. Selection is reconstructed
with timestamp dictionaries; no feature-builder helpers are used for values.
"""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data.rollovers import expiry_key

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-053'
FIELDS=['next_curve_available','next_curve_pair_fraction','next_curve_bucket_age_minutes',
        'next_curve_last_gap_atr','next_curve_mean_gap_atr','next_curve_gap_change_atr','next_curve_log_paired_volume_ratio']


def read(filename):return json.loads((ROOT/filename).read_text(encoding='utf-8'))


def sha(filename):return hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()


def select_records(row,records,start):
    meta=dict(next_curve_source_latest=None,next_curve_source_available_at=None,next_curve_next_contract=None,
        next_curve_aligned_count=0,next_curve_expected_count=None,next_curve_reason='no_current_closed_prefix')
    if row['mode']!='midnight':return [],meta
    cut=pd.Timestamp(row['cutoff']);start=pd.Timestamp(start)
    expected={t for t in pd.date_range(start,cut-pd.Timedelta(minutes=5),freq='5min')
              if t+pd.Timedelta(minutes=6)<=cut}
    meta['next_curve_expected_count']=len(expected)
    try:next_key=expiry_key(row.get('contract'),cut)+3
    except (TypeError,ValueError):
        meta['next_curve_reason']='invalid_front_contract';return [],meta
    available=[r for r in records if r.timestamp>=start and r.timestamp<cut
               and r.available_at+pd.Timedelta(seconds=60)<=cut
               and r.timestamp+pd.Timedelta(minutes=6)<=cut]
    symbols={r.contract for r in available if expiry_key(r.contract,cut)==next_key}
    if len(symbols)!=1:
        meta['next_curve_reason']='ambiguous_next_alias' if len(symbols)>1 else 'next_absent';return [],meta
    nxt=next(iter(symbols));meta['next_curve_next_contract']=nxt
    sides=[]
    for symbol in [row['contract'],nxt]:
        selected=[r for r in available if r.contract==symbol]
        lookup={r.timestamp:r for r in selected}
        if len(lookup)!=len(selected):
            meta['next_curve_reason']='duplicate_5m_timestamp';return [],meta
        sides.append(lookup)
    common=sorted(set(sides[0])&set(sides[1])&expected)
    if not common:meta['next_curve_reason']='no_paired_5m';return [],meta
    result=[]
    for stamp in common:
        first,second=sides[0][stamp],sides[1][stamp]
        if not all(stamp<=r.last_event<stamp+pd.Timedelta(minutes=5) for r in [first,second]):
            meta['next_curve_reason']='invalid_last_event';return [],meta
        bucket=second.last_event.floor('5s')
        assert bucket+pd.Timedelta(seconds=65)<=cut
        result.append((stamp,first,second,bucket))
    meta['next_curve_reason']='native_anchor_absent'
    return result,meta


def reference_features(row,records,native_lookup,start):
    result=dict.fromkeys(FIELDS);result[FIELDS[0]]=0.
    pairs,meta=select_records(row,records,start)
    if row['mode']!='midnight':return result,meta
    if meta['next_curve_reason'] not in ['next_absent','no_paired_5m','native_anchor_absent']:return result,meta
    expected=meta['next_curve_expected_count'];result[FIELDS[1]]=0. if expected else None
    aligned=[]
    for stamp,front,nxt,bucket in pairs:
        values=native_lookup.get((row['session'],row['contract'],bucket),[])
        if len(values)>1:
            meta['next_curve_reason']='duplicate_native_anchor';return result,meta
        if values:aligned.append((stamp,front,nxt,bucket,values[0]))
    count=len(aligned);meta['next_curve_aligned_count']=count
    result[FIELDS[1]]=float(count/expected) if expected else None
    if not count:return result,meta
    cut=pd.Timestamp(row['cutoff']);latest=max(r[3] for r in aligned)
    source_latest=max(max(front.available_at+pd.Timedelta(seconds=60),nxt.available_at+pd.Timedelta(seconds=60),
                          stamp+pd.Timedelta(minutes=6),bucket+pd.Timedelta(seconds=65))
                      for stamp,front,nxt,bucket,_ in aligned)
    assert source_latest<=cut
    meta['next_curve_source_latest']=source_latest.isoformat()
    meta['next_curve_source_available_at']=source_latest.isoformat()
    result[FIELDS[2]]=float((cut-latest-pd.Timedelta(seconds=5)).total_seconds()/60)
    atr=row.get('atr')
    if atr is None or not math.isfinite(atr) or atr<=0:
        meta['next_curve_reason']='invalid_atr';return result,meta
    if not all(math.isfinite(price) and price>0 for _,_,nxt,_,anchor in aligned for price in [nxt.close,anchor]):
        meta['next_curve_reason']='invalid_price';return result,meta
    if not all(math.isfinite(volume) and volume>=0 for _,front,nxt,_,_ in aligned for volume in [front.volume,nxt.volume]):
        meta['next_curve_reason']='invalid_volume';return result,meta
    try:
        gaps=[(float(nxt.close)-float(anchor))/atr for _,_,nxt,_,anchor in aligned]
        front_volume=math.fsum(float(front.volume) for _,front,_,_,_ in aligned)
        next_volume=math.fsum(float(nxt.volume) for _,_,nxt,_,_ in aligned)
        ratio=math.log(next_volume)-math.log(front_volume) if front_volume>0 and next_volume>0 else None
        values=[gaps[-1],math.fsum(gaps)/count,gaps[-1]-gaps[0] if count>=2 else None,ratio]
    except (OverflowError,ValueError):
        meta['next_curve_reason']='numeric_invalid';return result,meta
    if not all(math.isfinite(v) for v in gaps+[front_volume,next_volume]) or not all(v is None or math.isfinite(v) for v in values):
        meta['next_curve_reason']='numeric_invalid';return result,meta
    result.update(dict(zip(FIELDS[3:],values)));result[FIELDS[0]]=1.
    meta['next_curve_reason']='available' if ratio is not None else 'available_zero_volume_ratio_unknown'
    return result,meta


def safe_parquet(filename):
    file=pq.ParquetFile(ROOT/filename);index=file.schema_arrow.names.index('timestamp')
    for i in range(file.num_row_groups):
        stats=file.metadata.row_group(i).column(index).statistics
        assert stats is not None and stats.has_min_max
        assert pd.Timestamp(stats.max)<pd.Timestamp('2025-01-01T00:00Z')
    return file


def verify_feature_lineage(manifest,fm):
    from scripts.verify_midnight_target30_v9 import verify_features,check_fences,timestamp
    assert fm['rows']==4130 and fm['new_columns']==FIELDS and fm['assumed_lag_seconds']==60
    assert fm['receive_time_certified'] is False and fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    assert sha(fm['input'])==fm['input_sha256'] and sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert str(fm['output']).replace('\\','/')==str(manifest['feature_input']).replace('\\','/')
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    for name,key in [('bar_cache','bar_cache_sha256'),('native_cache','native_cache_sha256'),('calendar','calendar_sha256'),
                     ('feature_groups','feature_groups_sha256'),('parent_feature_groups','parent_feature_groups_sha256'),('protocol','protocol_sha256')]:
        assert sha(fm[name])==fm[key]
    for mapping in ['code_files_sha256','evidence_files_sha256']:
        for filename,digest in fm[mapping].items():assert sha(filename)==digest
    assert read(fm['feature_groups'])=={**read(fm['parent_feature_groups']),'next_curve':FIELDS}
    five_file=safe_parquet(fm['bar_cache']);native_file=safe_parquet(fm['native_cache'])
    assert five_file.metadata.num_rows==fm['source_rows'] and native_file.metadata.num_rows==fm['native_source_rows']
    old,new=read(fm['input']),read(fm['output']);assert len(old)==len(new)==4130
    starts=pd.read_csv(ROOT/fm['calendar']).groupby('session').start.min().to_dict()
    five=five_file.read(columns=['timestamp','available_at','contract','last_event','close','volume']).to_pandas()
    local=five.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    five['_session']=(local+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    records={s:list(g.drop(columns='_session').itertuples(index=False)) for s,g in five.groupby('_session',sort=False)}
    wanted=set()
    for row in old:
        pairs,_=select_records(row,records.get(row['session'],[]),starts[row['session']])
        for _,_,_,bucket in pairs:wanted.add((row['session'],row['contract'],bucket))
    keys=pd.DataFrame(sorted(wanted),columns=['session','contract','timestamp'])
    predicate=ds.field('timestamp').isin(pa.array(keys.timestamp))
    native=ds.dataset(ROOT/fm['native_cache'],format='parquet').to_table(
        columns=['session','contract','timestamp','close'],filter=predicate).to_pandas()
    lookup={}
    for r in native.itertuples(index=False):
        key=(r.session,r.contract,r.timestamp)
        if key in wanted:lookup.setdefault(key,[]).append(r.close)
    available=0;max_error=0.;reasons={};by_mode={}
    for original,row in zip(old,new):
        assert original['session']==row['session']<'2025-01-01'
        for field,value in original.items():
            if field=='features':
                assert all(row[field][k]==v for k,v in value.items())
                assert set(row[field])==set(value)|set(FIELDS)
            else:assert row[field]==value,(row['session'],field,'legacy changed')
        expected,meta=reference_features(original,records.get(row['session'],[]),lookup,starts[row['session']])
        for key,value in expected.items():
            actual=row['features'][key]
            if value is None:assert actual is None,(row['session'],key)
            else:
                error=abs(actual-value);max_error=max(max_error,error);assert error<1e-11,(row['session'],key,actual,value)
        for key,value in meta.items():
            if key in ['next_curve_source_latest','next_curve_source_available_at'] and value is not None:
                assert pd.Timestamp(row[key])==pd.Timestamp(value)
            else:assert row[key]==value,(row['session'],key,row[key],value)
        check_fences(row,timestamp(row['cutoff']),('next curve',row['session']))
        available+=int(expected[FIELDS[0]]);reasons[meta['next_curve_reason']]=reasons.get(meta['next_curve_reason'],0)+1
        mode=by_mode.setdefault(row['mode'],dict(rows=0,available_rows=0));mode['rows']+=1;mode['available_rows']+=int(expected[FIELDS[0]])
    assert by_mode==fm['counts_by_mode'] and reasons==fm['reason_counts']
    result=dict(rows_reconstructed=4130,available_rows=available,counts_by_mode=by_mode,
        independently_selected_native_keys=len(wanted),max_feature_absolute_error=max_error,
        independent_dictionary_selection=True,raw_unadjusted_pair_policy=True,
        source_footer_fences_before_price_decoding=True,assumed_delivery_lag_seconds=60,
        receive_time_certified=False,holdout_price_rows_read=0,
        disclosure='Existing expiry parser and Arrow I/O shared; dictionary event-key selection, bucket availability, arithmetic gaps and observed-sample volume ratios independently reconstructed')
    (ROOT/'results/NEXT_CURVE_V45_FEATURE_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    eligible=[r for r in new if r['mode']=='midnight' and '2019-01-01'<=r['session']<='2024-12-31']
    assert len(eligible)==1551
    return fm,eligible


def independent_mask(row,kind):
    features=dict(row['features'])
    for key in FIELDS:
        if kind=='blank':features[key]=None
        elif kind=='quality' and key in FIELDS[3:]:
            features[key]=0. if features.get(key) is not None and np.isfinite(features[key]) else None
    return {**row,'features':features}


def main():
    from threadpoolctl import threadpool_limits
    from experiments.run_extensions_v7 import publication_query
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth,manual_candidates,manual_scores
    cfg=read('configs/midnight_next_curve_v45.json');run=read(f'results/{EXP}.json')
    assert cfg==run['config']
    assert sha(cfg['feature_input'])==cfg['next_curve_feature_sha256']
    assert sha(cfg['feature_manifest'])==cfg['next_curve_manifest_sha256']
    assert sha('src/models/next_curve_v45.py')==cfg['next_curve_model_sha256']
    data=[r for r in read(cfg['feature_input']) if r['mode']=='midnight']
    for r in data:
        assert r['session']<'2025-01-01'
        for key in ['cutoff','end','feature_source_latest']:
            if r.get(key) is not None:r[key]=pd.Timestamp(r[key])
        quality=independent_mask(r,'quality')
        assert [r['features'][k] is None for k in FIELDS]==[quality['features'][k] is None for k in FIELDS]
        assert {k:r['features'][k] for k in FIELDS[:3]}=={k:quality['features'][k] for k in FIELDS[:3]}
    groups=read(cfg['feature_groups_file']);columns=[c for g in cfg['feature_sets']['curve_context'] for c in groups[g]]
    outputs={kind:{wm:{r['session']:r for r in read(f'data/processed/{EXP}_midnight_curve_{kind}__curve_context_{wm}_journal.json')}
                    for wm in ['W1','W2']} for kind in ['blank','quality','values']}
    count=0;queries=0;max_error=0.
    with threadpool_limits(limits=1):
        for kind in ['blank','quality','values']:
            model=SmoothRectangle(columns,'scott');masked=[independent_mask(r,kind) for r in data]
            for i,current in enumerate(masked):
                if current['session']<cfg['evaluation_start']:continue
                history=[r for r in masked[:i] if r['training_valid'] and r['end']<=current['cutoff']][-504:]
                if not current['valid'] or len(history)<60:continue
                query=publication_query(current)
                for wm in ['W1','W2']:
                    prediction=model.forecast(history,query,wm);stored=outputs[kind][wm][current['session']]
                    for field in ['hod_zone','lod_zone','width_cap','state_probabilities']:
                        assert np.array_equal(prediction[field],stored[field]),(kind,wm,current['session'],field)
                    bands=manual_bandwidth(model.y,model.w,current['atr'])
                    assert np.allclose(bands,stored['kernel_bandwidth_atr'],rtol=0,atol=1e-12)
                    assert stored['effective_support']==float(1/np.sum(model.w*model.w))
                    high,low=manual_candidates(model.y,model.w,query,wm)
                    scores=manual_scores(model.y,model.w,bands,query,wm,high,low)
                    u,v=np.unravel_index(np.argmax(scores),scores.shape)
                    assert stored['hod_zone'][0]==float(high[u]) and stored['lod_zone'][1]==float(low[v])
                    error=abs(float(scores[u,v])-stored['predictive_rectangle_mass']);max_error=max(max_error,error);assert error<1e-12
                    assert stored['next_curve_mode']==kind
                    assert stored['next_curve_context_available']==bool(data[i]['features'][FIELDS[0]]==1)
                    assert stored['next_curve_within_5s_bucket_proxy'] is True
                    assert stored['next_curve_assumed_delay_seconds']==60
                    assert stored['next_curve_receipts_certified'] is False
                    assert stored['next_curve_security_master_certified'] is False
                    count+=1
                queries+=1
            print('next curve replay',kind,count,flush=True)
    assert count==9270 and queries==4635
    result=dict(experiment_id=EXP,matched_outputs_recomputed=count,ready_model_queries=queries,
        max_rectangle_mass_error=max_error,holdout_price_rows_read=0,
        disclosure='Forest and Scott replay shared; masks and missingness, input event-key arithmetic, bandwidth, candidate grids and CDF independently checked')
    (ROOT/f'results/{EXP}_CURVE_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
