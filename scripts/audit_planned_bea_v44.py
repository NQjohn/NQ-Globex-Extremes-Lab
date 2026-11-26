"""Independent visual-table facts and causal feature checks for planned BEA dates.

Expected dates were transcribed from complete rendered page3 tables, not from
the feature builder's extraction. These are initial plans, not actual releases.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261126-052'
EXPECTED={
    2019:{'GDP':[(1,30),(2,28),(3,28),(4,26),(5,30),(6,27),(7,26),(8,29),(9,26),(10,30),(11,27),(12,20)],
          'PIO':[(1,31),(3,1),(3,29),(4,29),(5,31),(6,28),(7,30),(8,30),(9,27),(10,31),(11,27),(12,20)]},
    2021:{'GDP':[(1,28),(2,25),(3,25),(4,29),(5,27),(6,24),(7,29),(8,26),(9,30),(10,28),(11,24),(12,22)],
          'PIO':[(1,29),(2,26),(3,26),(4,30),(5,28),(6,25),(7,30),(8,27),(10,1),(10,29),(11,24),(12,23)]},
    2022:{'GDP':[(1,27),(2,24),(3,30),(4,28),(5,26),(6,29),(7,28),(8,25),(9,29),(10,27),(11,30),(12,22)],
          'PIO':[(1,28),(2,25),(3,31),(4,29),(5,27),(6,30),(7,29),(8,26),(9,30),(10,28),(12,1),(12,23)]}}
FIELDS=['planned_bea_known']+[f'planned_bea_{kind}_{suffix}' for kind in ['GDP','PIO']
                           for suffix in ['today','days_until','days_since']]


def read(filename):return json.loads((ROOT/filename).read_text(encoding='utf-8'))


def sha(filename):return hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()


def manual_values(row,plans):
    day=pd.Timestamp(row['session']).normalize();cut=pd.Timestamp(row['cutoff'])
    result=dict.fromkeys(FIELDS);result[FIELDS[0]]=0.
    plan=plans.get(str(day.year))
    if plan is None or pd.Timestamp(plan['conservative_known_at'])>cut:return result
    result[FIELDS[0]]=1.
    for family in ['GDP','PIO']:
        dates=[pd.Timestamp(year=day.year,month=month,day=date) for month,date in EXPECTED[day.year][family]]
        before=[int((day-date).days) for date in dates if date<=day]
        after=[int((date-day).days) for date in dates if date>=day]
        result[f'planned_bea_{family}_today']=float(day in dates)
        result[f'planned_bea_{family}_days_since']=float(min(min(before),31)) if before else None
        result[f'planned_bea_{family}_days_until']=float(min(min(after),31)) if after else None
    return result


def verify_source_facts(schedules):
    assert schedules['exact_historical_pdf_bytes_certified'] is False
    assert set(schedules['years'])=={str(y) for y in EXPECTED}
    sources={str(r['year']):r for r in read('data/manifests/public_omb_v16.json')['sources']}
    evidence=read('data/manifests/omb_publication_evidence_v16.json')
    assert evidence['exact_historical_pdf_bytes_certified'] is False
    editions={str(r['year']):r for r in evidence['sources']}
    count=0
    for year,families in EXPECTED.items():
        cfg=schedules['years'][str(year)];source=sources[str(year)]
        assert cfg['source_page']==3 and cfg['source_url']==source['url']
        assert sha(cfg['source_file'])==cfg['source_sha256']==source['sha256']
        assert cfg['conservative_known_at']==editions[str(year)]['conservative_known_at']
        assert pd.Timestamp(cfg['conservative_known_at'])==pd.Timestamp(f'{year}-01-01T00:00:00-05:00')
        assert pd.Timestamp(editions[str(year)]['release_date']).year<year
        for family,values in families.items():
            dates=[f'{year}-{month:02d}-{day:02d}' for month,day in values]
            assert cfg[family]==dates,(year,family,'visual table facts differ')
            assert len(dates)==len(set(dates))==12;count+=len(dates)
    assert count==72
    return count


def verify_feature_lineage(manifest,fm):
    from scripts.verify_midnight_target30_v9 import verify_features,check_fences,timestamp
    assert fm['new_columns']==FIELDS and fm['rows']==4130 and fm['date_facts']==72
    assert sha(fm['input'])==fm['input_sha256']
    assert sha(fm['output'])==fm['output_sha256']==manifest['feature_input_sha256']
    assert str(fm['output']).replace('\\','/')==str(manifest['feature_input']).replace('\\','/')
    assert sha(fm['parent_feature_manifest'])==fm['parent_manifest_sha256']
    verify_features(dict(feature_manifest=fm['parent_feature_manifest'],feature_input=fm['input'],
        feature_input_sha256=fm['input_sha256'],holdout_price_rows_read=0))
    for file_key,hash_key in [('calendar_config','calendar_sha256'),('evidence_manifest','evidence_sha256'),
        ('source_manifest','source_manifest_sha256'),('feature_groups','feature_groups_sha256'),
        ('parent_feature_groups','parent_feature_groups_sha256'),('protocol','protocol_sha256')]:
        assert sha(fm[file_key])==fm[hash_key]
    for mapping in ['source_files_sha256','code_files_sha256']:
        for filename,digest in fm[mapping].items():assert sha(filename)==digest
    schedules=read(fm['calendar_config']);facts=verify_source_facts(schedules)
    groups=read(fm['feature_groups']);parent_groups=read(fm['parent_feature_groups'])
    assert groups=={**parent_groups,'planned_bea':FIELDS}
    assert fm['exact_historical_pdf_bytes_certified'] is False
    assert fm['holdout_price_rows_read']==manifest['holdout_price_rows_read']==0
    old,new=read(fm['input']),read(fm['output']);assert len(old)==len(new)==4130
    counts={};known=0
    for a,b in zip(old,new):
        assert a['session']==b['session']<'2025-01-01'
        for key,value in a.items():
            if key=='features':
                assert all(b[key][column]==v for column,v in value.items())
                assert set(b[key])==set(value)|set(FIELDS)
            else:assert b[key]==value,(b['session'],key,'legacy field changed')
        expected=manual_values(a,schedules['years'])
        assert {key:b['features'][key] for key in FIELDS}==expected,(b['session'],b['mode'])
        edition=schedules['years'].get(b['session'][:4])
        if expected[FIELDS[0]]:
            assert edition is not None
            assert pd.Timestamp(b['planned_bea_source_known_at'])==pd.Timestamp(edition['conservative_known_at'])<=pd.Timestamp(b['cutoff'])
        else:assert b['planned_bea_source_known_at'] is None
        check_fences(b,timestamp(b['cutoff']),('planned BEA feature',b['session']))
        mode=counts.setdefault(b['mode'],dict(rows=0,known_rows=0))
        mode['rows']+=1;mode['known_rows']+=int(expected[FIELDS[0]]);known+=int(expected[FIELDS[0]])
    assert known==fm['known_rows'] and counts==fm['counts_by_mode']
    result=dict(rows_reconstructed=4130,date_facts_checked_against_visual_tables=facts,
        counts_by_mode=counts,known_rows=known,legacy_fields_unchanged=True,
        source_availability_gate_recomputed=True,within_year_distances_recomputed=True,
        initial_plan_only=True,exact_historical_pdf_bytes_certified=False,holdout_price_rows_read=0)
    (ROOT/'results/PLANNED_BEA_V44_FEATURE_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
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
    from threadpoolctl import threadpool_limits
    from experiments.run_extensions_v7 import publication_query
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth,manual_candidates,manual_scores
    cfg=read('configs/midnight_planned_bea_v44.json');run=read(f'results/{EXP}.json')
    assert cfg==run['config']
    assert sha(cfg['feature_input'])==cfg['planned_bea_feature_sha256']
    assert sha(cfg['feature_manifest'])==cfg['planned_bea_manifest_sha256']
    assert sha('src/models/planned_bea_v44.py')==cfg['planned_bea_model_sha256']
    fm=read(cfg['feature_manifest']);facts=verify_source_facts(read(fm['calendar_config']))
    data=[r for r in read(cfg['feature_input']) if r['mode']=='midnight']
    for r in data:
        assert r['session']<'2025-01-01'
        for key in ['cutoff','end','feature_source_latest']:
            if r.get(key) is not None:r[key]=pd.Timestamp(r[key])
        availability=independent_mask(r,'availability')
        assert [r['features'][k] is None for k in FIELDS]==[availability['features'][k] is None for k in FIELDS]
    groups=read(cfg['feature_groups_file'])
    columns=[c for g in cfg['feature_sets']['planned_context'] for c in groups[g]]
    outputs={kind:{wm:{r['session']:r for r in read(f'data/processed/{EXP}_midnight_bea_{kind}__planned_context_{wm}_journal.json')}
                    for wm in ['W1','W2']} for kind in ['blank','availability','calendar']}
    count=0;queries=0;max_mass_error=0.
    with threadpool_limits(limits=1):
        for kind in ['blank','availability','calendar']:
            model=SmoothRectangle(columns,'scott')
            masked=[independent_mask(r,kind) for r in data]
            for i,current in enumerate(masked):
                if current['session']<cfg['evaluation_start']:continue
                history=[r for r in masked[:i] if r['training_valid'] and r['end']<=current['cutoff']][-504:]
                if not current['valid'] or len(history)<60:continue
                query=publication_query(current)
                for wm in ['W1','W2']:
                    prediction=model.forecast(history,query,wm)
                    stored=outputs[kind][wm][current['session']]
                    for key in ['hod_zone','lod_zone','width_cap','state_probabilities']:
                        assert np.array_equal(prediction[key],stored[key]),(kind,wm,current['session'],key)
                    bands=manual_bandwidth(model.y,model.w,current['atr'])
                    assert np.allclose(bands,stored['kernel_bandwidth_atr'],rtol=0,atol=1e-12)
                    assert stored['effective_support']==float(1/np.sum(model.w*model.w))
                    high,low=manual_candidates(model.y,model.w,query,wm)
                    scores=manual_scores(model.y,model.w,bands,query,wm,high,low)
                    u,v=np.unravel_index(np.argmax(scores),scores.shape)
                    assert stored['hod_zone'][0]==float(high[u]) and stored['lod_zone'][1]==float(low[v])
                    error=abs(float(scores[u,v])-stored['predictive_rectangle_mass'])
                    max_mass_error=max(max_mass_error,error);assert error<1e-12
                    assert stored['planned_bea_mode']==kind
                    assert stored['planned_bea_initial_planned_dates_only'] is True
                    assert stored['planned_bea_exact_historical_pdf_bytes_certified'] is False
                    assert stored['planned_bea_context_known']==bool(data[i]['features'][FIELDS[0]]==1)
                    count+=1
                queries+=1
            print('planned BEA replay',kind,count,flush=True)
    assert count==9270 and queries==4635
    result=dict(experiment_id=EXP,matched_outputs_recomputed=count,ready_model_queries=queries,
        max_rectangle_mass_error=max_mass_error,source_date_facts_verified=facts,holdout_price_rows_read=0,
        initial_plan_only=True,exact_historical_pdf_bytes_certified=False,
        disclosure='Forest and Scott replay shared; masks and missingness, visual-table date facts, causal calendar features, bandwidth, candidate grids and CDF arithmetic independently checked')
    (ROOT/f'results/{EXP}_BEA_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
