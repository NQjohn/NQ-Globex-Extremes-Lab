import copy
import numpy as np
import pandas as pd
import pytest
import pyarrow as pa
import pyarrow.parquet as pq
from src.features.path_transition_v49 import make_archive_row,calendar_blocks
from src.models.path_transition_v49 import (PathTransitionRectangle,UNIFORMS,closed_payload,
    fit_transition_library,choose_donors,simulate_paths)
from src.models.smooth_rectangle_v12 import SmoothRectangle
from scripts.build_path_transition_v49 import preflight_source
from tests.test_honest_density_v11 import sample_rows


def source_fixture():
    cut=pd.Timestamp('2019-01-03',tz='America/New_York');start=cut-pd.Timedelta(hours=6);end=cut+pd.Timedelta(hours=2)
    calendar=dict(start=start,end=end,segments=[(start,end)])
    t=pd.date_range(start,end-pd.Timedelta(minutes=5),freq='5min').as_unit('ns')
    bars=pd.DataFrame(dict(timestamp=t,available_at=t+pd.Timedelta(minutes=5),contract='NQH9',open=10000.,high=10010.,low=9990.,close=10000.))
    row=dict(mode='midnight',session='2019-01-03',contract='NQH9',cutoff=cut,end=end,
        anchor=10000.,atr=100.,observed=[10020.,9980.],training_valid=True)
    return row,calendar,bars


def model_fixture(n=210):
    history,q=sample_rows();history=history[-n:];q=copy.deepcopy(q)
    q['cutoff']=pd.Timestamp(q['session'],tz='America/New_York');q['end']=q['cutoff']+pd.Timedelta(hours=2)
    archive=[]
    for i,row in enumerate([*history,q]):
        header={k:row.get(k) for k in ['session','mode','contract','anchor','atr','observed','cutoff']}
        cut=pd.Timestamp(row['session'],tz='America/New_York');header['cutoff']=cut
        header['end']=cut+pd.Timedelta(hours=2)
        initial=dict(available=True,reason=None,signature='initial_23:00_60m_gap0m',
            C=.01,U=.1,D=.1,close=row['anchor'],high=row['anchor']+1,low=row['anchor']-1,source_latest=cut)
        template=[dict(signature=f'{j:02}:00_60m_gap0m',start=cut+pd.Timedelta(hours=j),end=cut+pd.Timedelta(hours=j+1)) for j in range(2)]
        blocks=[dict(signature=t['signature'],G=.001,C=.01,U=.05,D=.04,source_latest=t['end']) for t in template]
        archive.append(dict(header=header,known_initial=initial,calendar=dict(future_blocks=template),
            private_future=dict(available_at=header['end'],training_valid=True,complete=True,reason=None,blocks=blocks)))
    return history,q,archive


def test_source_initial_future_independence_and_gap_composition():
    row,c,b=source_fixture();baseline=make_archive_row(row,c,b)
    future_missing=make_archive_row({**row,'training_valid':False},c,b[b.timestamp<row['cutoff']])
    assert future_missing['known_initial']==baseline['known_initial']
    assert baseline['known_initial']['available'] and not future_missing['private_future']['complete']
    modified=b.copy();mask=modified.timestamp>=row['cutoff'];modified.loc[mask,['open','high','low','close']]=[10001.,10003.,10000.,10002.]
    result=make_archive_row(row,c,modified);quad=result['private_future']['blocks'][0]
    assert [quad[k] for k in ['G','C','U','D']]==[.01,.01,.02,.01]
    assert quad['G']*row['atr']+row['anchor']==10001.
    invalid=make_archive_row({**row,'observed':[None,None]},c,b)
    assert invalid['known_initial']['reason']=='invalid_prefix_snapshot' and not invalid['private_future']['complete']


def test_source_grid_pause_utcns_and_future_guard(tmp_path):
    row,c,b=source_fixture();p=tmp_path/'source.parquet';pq.write_table(pa.Table.from_pandas(b),p)
    arrow=pq.ParquetFile(p).read().to_pandas()
    assert make_archive_row(row,c,arrow)==make_archive_row(row,c,b)
    bad=b.copy();bad.loc[bad.timestamp==row['cutoff'],'timestamp']+=pd.Timedelta(nanoseconds=1)
    result=make_archive_row(row,c,bad);assert result['known_initial']['available'] and not result['private_future']['complete']
    stop=row['cutoff']+pd.Timedelta(minutes=15);resume=row['cutoff']+pd.Timedelta(minutes=30)
    cc={**c,'segments':[(c['start'],stop),(resume,c['end'])]};blocks=calendar_blocks(row,cc)
    assert blocks[1]['signature']=='00:00_15m_gap0m' and blocks[2]['signature']=='00:30_30m_gap15m'
    class Unreadable(dict):
        def __getitem__(self,key):raise AssertionError('Unclosed future inspected')
    with pytest.raises(ValueError,match='Unclosed'):closed_payload({'header':{'end':row['end']},'private_future':Unreadable()},row['cutoff'])
    final=tmp_path/'final.parquet';pd.DataFrame({'timestamp':[pd.Timestamp('2025-01-01T00:00Z')]}).to_parquet(final)
    with pytest.raises(AssertionError):preflight_source(final)


def test_exact_d2_ties_canonical_identity_and_nonfinite():
    n=100;entry=dict(ids=[str(i) for i in range(n)],x=np.zeros((n,2)),scale=np.ones(2),K_nominal=60)
    query=np.zeros((512,2));a,counts=choose_donors(entry,query,UNIFORMS[:,0],'markov');b,_=choose_donors(entry,query,UNIFORMS[:,0],'independent')
    assert np.array_equal(a,b) and (counts==n).all()
    entry['x'][60:]=2.;chosen,counts=choose_donors(entry,query,UNIFORMS[:,0],'markov')
    assert (counts==60).all() and (chosen<60).all()
    entry['x'][60]=0.;assert (choose_donors(entry,query,UNIFORMS[:,0],'markov')[1]==61).all()
    entry['x'][0]=np.inf
    with pytest.raises(FloatingPointError):choose_donors(entry,query,UNIFORMS[:,0],'markov')


def test_source_window_selection_before_quality_and_no_backfill():
    h,q,archive=model_fixture();many=[]
    for i in range(510):
        r=copy.deepcopy(archive[0]);cut=pd.Timestamp('2017-01-01',tz='America/New_York')+pd.DateOffset(days=i)
        r['header'].update(session=str(cut.date()),cutoff=cut,end=cut+pd.Timedelta(hours=2))
        r['known_initial']['source_latest']=cut
        for j,(b,t) in enumerate(zip(r['private_future']['blocks'],r['calendar']['future_blocks'])):
            t.update(start=cut+pd.Timedelta(hours=j),end=cut+pd.Timedelta(hours=j+1));b['source_latest']=t['end']
        r['private_future']['available_at']=r['header']['end']
        if i>=500:r['private_future'].update(training_valid=False,reason='invalid_fixture')
        many.append(r)
    library=fit_transition_library(many,pd.Timestamp('2019-01-01T00:00Z'))
    assert len(library['source_window_ids'])==504 and library['source_window_ids'][0]==many[6]['header']['session']
    assert len(library['donor_ids'])==494


def test_baseline_exact_separate_renderer_and_all_ties_path_render_identity():
    h,q,archive=model_fixture();columns=['x'];base=SmoothRectangle(columns,'scott');control=PathTransitionRectangle(columns,'baseline')
    a=PathTransitionRectangle(columns,'independent',archive_rows=archive);b=PathTransitionRectangle(columns,'markov',archive_rows=archive)
    for wm in ['W2','W1']:
        old=base.forecast(h,q,wm);same=control.forecast(h,q,wm)
        for key in ['hod_zone','lod_zone','state_probabilities','predictive_rectangle_mass','width_cap']:assert np.array_equal(old[key],same[key])
        x=a.forecast(h,q,wm);y=b.forecast(h,q,wm)
        assert x['metadata']['path_fallback_reason'] is None and x['metadata']['path_simulated_paths']==512
        assert x['metadata']['path_scenarios_sha256']==y['metadata']['path_scenarios_sha256']
        assert x['metadata']['path_choices_sha256']==y['metadata']['path_choices_sha256']
        assert x['hod_zone']==y['hod_zone'] and x['lod_zone']==y['lod_zone']
        for field in ['hod_zone','lod_zone','state_probabilities']:assert np.array_equal(a.baseline.forecast(h,q,wm)[field],old[field])
    fitted=a.baseline.model.forest;library=a.library;a.forecast(h,q,'W1')
    assert a.baseline.model.forest is fitted and a.library is library


@pytest.mark.parametrize('kind',['independent','markov'])
def test_fresh_future_current_poison_caps_method_order_and_fallback(kind):
    h,q,archive=model_fixture();poisoned=copy.deepcopy(archive)
    class Unreadable(dict):
        def get(self,*a):raise AssertionError('Future payload read')
        def __getitem__(self,*a):raise AssertionError('Future payload read')
    poisoned[-1]['private_future']=Unreadable()
    future=copy.deepcopy(archive[-1]);future['header'].update(session='2019-01-02',cutoff=q['cutoff']+pd.Timedelta(days=1),end=q['end']+pd.Timedelta(days=1))
    future['known_initial']=Unreadable();future['private_future']=Unreadable();poisoned.append(future)
    a=PathTransitionRectangle(['x'],kind,archive_rows=archive);b=PathTransitionRectangle(['x'],kind,archive_rows=poisoned)
    x=a.forecast(h,q,'W1');y=b.forecast(h,{**q,'hod':1e40,'lod':-1e40,'training_valid':False},'W2')
    assert x['metadata']['path_scenarios_sha256']==y['metadata']['path_scenarios_sha256']
    xx=a.forecast(h,q,'W2');yy=b.forecast(h,q,'W1')
    assert x['hod_zone']==yy['hod_zone'] and xx['lod_zone']==y['lod_zone']
    for key in ['hod_zone','lod_zone']:
        lo,hi=x[key];assert hi-lo<=x['width_cap'] and lo*4==round(lo*4) and hi*4==round(hi*4)
    bad=copy.deepcopy(archive);bad[-1]['known_initial']['available']=False
    fallback=PathTransitionRectangle(['x'],kind,archive_rows=bad).forecast(h,q,'W1')
    baseline=SmoothRectangle(['x'],'scott').forecast(h,q,'W1')
    assert fallback['hod_zone']==baseline['hod_zone'] and fallback['metadata']['path_fallback_reason']=='initial_invalid'
    assert fallback['metadata']['path_fit_cutoff'].month==q['cutoff'].month


def test_numeric_whole_publication_fallback_no_redraw():
    h,q,archive=model_fixture();m=PathTransitionRectangle(['x'],'independent',archive_rows=archive)
    m.forecast(h,q,'W1')
    for entry in m.library['transitions'].values():entry['quadruples'][:,0]=1e200
    p=m.forecast(h,q,'W1');base=m.baseline.forecast(h,q,'W1')
    assert p['metadata']['path_fallback_reason']=='numerical_simulation' and p['hod_zone']==base['hod_zone']


def test_unexpected_simulator_error_aborts_instead_of_copying_baseline(monkeypatch):
    h,q,archive=model_fixture()
    def broken_simulator(*args,**kwargs):
        raise ValueError('Unexpected simulation schema error')
    monkeypatch.setattr('src.models.path_transition_v49.simulate_paths',broken_simulator)
    model=PathTransitionRectangle(['x'],'independent',archive_rows=archive)
    with pytest.raises(ValueError,match='Unexpected simulation schema'):
        model.forecast(h,q,'W1')


def test_no_truncated_horizon_and_per_block_source_fence():
    h,q,archive=model_fixture();bad=copy.deepcopy(archive)
    bad[-1]['calendar']['future_blocks']=bad[-1]['calendar']['future_blocks'][:1]
    result=PathTransitionRectangle(['x'],'independent',archive_rows=bad).forecast(h,q,'W1')
    assert result['metadata']['path_fallback_reason']=='unsupported_calendar'
    bad=copy.deepcopy(archive)
    bad[0]['private_future']['blocks'][0]['source_latest']=bad[0]['header']['end']
    with pytest.raises(ValueError,match='Future closed'):fit_transition_library(bad,q['cutoff'])


def test_closed_range_overflow_rejected_and_active_small_baseline_metadata():
    h,q,archive=model_fixture(100);bad=copy.deepcopy(archive)
    bad[0]['private_future']['blocks'][0].update(U=1e308,D=1e308)
    library=fit_transition_library(bad,q['cutoff'])
    assert library['rejected']['nonfinite_closed_state']==1
    result=PathTransitionRectangle(['x'],'markov',archive_rows=archive).forecast(h,q,'W1')
    assert result['metadata']['path_fallback_reason'] is None
    assert result['metadata']['training_samples']==100 and result['metadata']['fallback'] is False
    assert result['metadata']['model_fit_cutoff']==q['cutoff']


def test_simulation_explicit_gap_composition_and_state_without_gap():
    h,q,archive=model_fixture();library=fit_transition_library(archive,q['cutoff'])
    for entry in library['transitions'].values():entry['quadruples'][:]=[.5,.01,.05,.04]
    scenarios,meta=simulate_paths(q,archive[-1],library,'markov')
    a=q['atr'];high=q['anchor']+a*(.5+.01+.5+.05)
    expected=max(high-q['observed'][0],0)/a
    assert np.allclose(scenarios[:,0],expected,rtol=0,atol=1e-12)
    assert (scenarios[:,1]==0).all()
    assert len(meta['path_choices_sha256'])==len(meta['path_scenarios_sha256'])==64
    # States are the donor previous body/range, not previous G+C.
    second=list(library['transitions'].values())[1]
    assert np.allclose(second['x'][:,0],.01) and np.allclose(second['x'][:,1],.09)


def test_library_month_cache_across_publications_and_template_nanosecond_guard():
    h,q,archive=model_fixture();nextq={**q,'session':'2019-01-02','cutoff':q['cutoff']+pd.Timedelta(days=1),'end':q['end']+pd.Timedelta(days=1)}
    extra=copy.deepcopy(archive[-1]);extra['header'].update({k:nextq[k] for k in ['session','cutoff','end']})
    extra['known_initial']['source_latest']=nextq['cutoff']
    for t in extra['calendar']['future_blocks']:
        t['start']+=pd.Timedelta(days=1);t['end']+=pd.Timedelta(days=1)
    archive.append(extra);m=PathTransitionRectangle(['x'],'markov',archive_rows=archive)
    m.forecast(h,q,'W1');library=m.library;forest=m.baseline.model.forest
    m.forecast(h,nextq,'W2');assert m.library is library and m.baseline.model.forest is forest
    bad=copy.deepcopy(archive);bad[-2]['calendar']['future_blocks'][0]['end']+=pd.Timedelta(nanoseconds=1)
    p=PathTransitionRectangle(['x'],'independent',archive_rows=bad).forecast(h,q,'W1')
    assert p['metadata']['path_fallback_reason']=='unsupported_calendar'
