"""Audit frozen candidate grids, monthly pools, day weights, labels and decisions."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits
from . import nq_n18 as run
from . import nq_n01 as core
from .nq_q01_cases import cases


def own_inputs(c):
    d=c['scale'];p=c['past'];x=c['features'];anchor=c['anchor']
    if d is None or not np.isfinite(d) or d<=0 or anchor is None or not np.isfinite(anchor) or anchor<=0:return None
    if p is None or np.shape(p)!=(2,) or not np.isfinite(p).all() or p[0]<p[1]:return None
    if x is None or np.shape(x)!=(11,) or not np.isfinite(x).all():return None
    distances=[20.*k for k in range(int(np.floor(4*d/20))+1)]
    distances.append(np.floor(4*d/.25+1e-9)*.25)
    gh=np.array(sorted(set(np.ceil(p[0]/.25-1e-9)*.25+v for v in distances)))
    gl=np.array(sorted(set(np.floor(p[1]/.25+1e-9)*.25-v for v in distances)))
    xx=[np.array([list(x)+[(float(v)-anchor)/d,20/d] for v in g]) for g in [gh,gl]]
    return [gh,gl],xx


def expand(pool):
    xx=[[],[]];weights=[[],[]];yy={name:[] for name in run.classifier.TARGETS}
    counts={name:dict(positive_days=0,negative_days=0) for name in yy};sizes=[]
    for c in pool:
        grids,matrices=own_inputs(c);sizes.append(dict(day=c['day'],sizes=[len(g) for g in grids]))
        for j,s in enumerate(['H','L']):
            g=grids[j];xx[j].append(matrices[j]);weights[j].append(np.repeat(1/len(g),len(g)))
            full=np.array([int(abs(v-c['target'][j])<=20+1e-8) for v in g])
            for name,labels in [('full_'+s,full),('future_'+s,full*int(c['first'][j]>c['pub']))]:
                yy[name].append(labels)
                counts[name]['positive_days']+=int(any(labels))
                counts[name]['negative_days']+=int(any(labels==0))
    return [np.concatenate(x) for x in xx],[np.concatenate(w) for w in weights],{k:np.concatenate(v) for k,v in yy.items()},counts,sizes


def main():
    run.verify();cc=[c for c in cases() if c['clock']=='00:00'];byday={c['day']:c for c in cc}
    fits=json.loads((run.PRIVATE/'fit_archive.json').read_text());scores=json.loads((run.PRIVATE/'score_archive.json').read_text());gridlog=json.loads((run.PRIVATE/'structural_grid.json').read_text())
    rows=[r for name in ['development.json','evaluation_private.json'] for r in json.loads((run.PRIVATE/name).read_text())]
    rowmap={(r['day'],r['method']):r for r in rows};fitmap={f['month']:f for f in fits}
    assert len(scores)==len(gridlog)==2065 and len(rowmap)==len(rows)==6195
    references={r['day']:r for name in ['development.json','evaluation_private.json'] for r in json.loads((run.n14.PRIVATE/name).read_text()) if r['clock']=='00:00' and r['method']=='marginal_sum'}
    months={}
    for c in cc:months.setdefault(c['day'][:7],c)
    assert set(months)==set(fitmap)
    # Refit the first ready calendar month in every year. Rule fixed before scores.
    refits={};pool=[];history=[];max_score_difference=0.;models_count=0;peryear=set()
    for month,c in months.items():
        f=fitmap[month];cut=c['pub']
        h=[r for r in cc if r['end']<cut and r['target_known'] and own_inputs(r) is not None][-252:]
        assert f['cutoff']==cut and f['fit_days']==[r['day'] for r in h]
        assert f['latest_end']==max((r['end'] for r in h),default=None)
        if len(h)<120:
            assert not f['models_ready'] and f['reason']=='min120days';continue
        xx,w,y,counts,sizes=expand(h)
        assert f['class_days']==counts and f['grid_sizes']==sizes
        assert f['expanded_side_rows']==[len(x) for x in xx]
        np.testing.assert_allclose(f['side_total_weights'],[len(h)]*2,rtol=0,atol=1e-10)
        for j in [0,1]:
            n=0
            for s in sizes:
                z=s['sizes'][j];assert abs(w[j][n:n+z].sum()-1)<1e-12;n+=z
        ready=all(v['positive_days']>=10 and v['negative_days']>=10 for v in counts.values())
        assert f['models_ready']==ready,month
        if ready and month[:4] not in peryear:
            peryear.add(month[:4]);models={}
            with threadpool_limits(limits=1):
                for name in run.classifier.TARGETS:
                    j=0 if name.endswith('_H') else 1
                    model=HistGradientBoostingClassifier(**run.classifier.PARAMS).fit(xx[j],y[name],sample_weight=w[j]);models[name]=model;models_count+=1
            refits[month]=models
        print('N18 audit monthly pool',month,flush=True)
    for entry,glog in zip(scores,gridlog):
        c=byday[entry['day']];assert entry['day']==glog['day'];f=fitmap[c['day'][:7]];inp=own_inputs(c)
        assert entry['fit_cutoff']==f['cutoff']<=c['pub']
        expected_fallback=not f['models_ready'] or inp is None
        assert entry['fallback']==expected_fallback,c['day']
        assert glog['grid_available']==(inp is not None)
        if inp is not None:
            grids,matrices=inp;assert glog['sizes']==[len(g) for g in grids]
            assert glog['admissible_pairs']==len(grids[0])*len(grids[1])
            hit=[bool(c['target_known'] and np.any(abs(grids[j]-c['target'][j])<=20+1e-8)) for j in [0,1]]
            future=[hit[j] and c['first'][j]>c['pub'] for j in [0,1]] if c['target_known'] else [False,False]
            assert [glog[k] for k in ['H','L','joint','future_union','strict_joint']]==[hit[0],hit[1],all(hit),any(future),all(future)]
        if not entry['fallback']:
            for j in [0,1]:np.testing.assert_array_equal(entry['grids'][j],grids[j])
            if entry['month'] in refits:
                with threadpool_limits(limits=1):
                    for name,model in refits[entry['month']].items():
                        j=0 if name.endswith('_H') else 1;pred=model.predict_proba(matrices[j])[:,1]
                        diff=float(np.max(abs(pred-np.array(entry['scores'][name]))));max_score_difference=max(diff,max_score_difference);assert diff<1e-10
        for method,prefix in [('full_label','full'),('future_label','future')]:
            r=rowmap[(c['day'],method)];ref=references[c['day']]
            assert r['common_fallback']==entry['fallback']
            if entry['fallback']:
                assert r['levels']==ref['levels'] and r['forecast']==ref['forecast']
            else:
                levels=[]
                for j,s in enumerate(['H','L']):
                    sc=np.array(entry['scores'][prefix+'_'+s]);best=min(grids[j][sc==sc.max()]);levels.append(float(best))
                assert r['levels']==levels and r['forecast']
            lev=r['levels'];hit=[False,False] if lev is None or not c['target_known'] else (abs(np.array(lev)-c['target'])<=20+1e-8).tolist()
            assert r['hit']==hit and r['joint']==bool(r['forecast'] and all(hit))
            assert r['strict_joint']==bool(r['forecast'] and all(hit) and c['target_known'] and np.all(c['first']>c['pub']))
            for j,s in enumerate(['H','L']):
                assert r['first_'+s+'_future']==bool(c['target_known'] and c['first'][j]>c['pub'])
                assert r['first_past'][j]==bool(c['target_known'] and c['first'][j]<c['pub'])
                assert r['first_boundary'][j]==bool(c['target_known'] and c['first'][j]==c['pub'])
                post=c['post']
                contact=bool(lev is not None and len(post) and np.any((post[:,2]<=lev[j]+1e-8)&(post[:,1]>=lev[j]-1e-8)))
                zone=bool(lev is not None and len(post) and np.any((post[:,2]<=lev[j]+20+1e-8)&(post[:,1]>=lev[j]-20-1e-8)))
                assert r['level_touch'][j]==contact and r['zone_touch'][j]==zone
            if lev is not None:assert lev[0]>=lev[1] and all(x*4==round(x*4) for x in lev)
        for k,v in references[c['day']].items():
            if k!='method':assert rowmap[(c['day'],'reference11')][k]==v
    core.save(run.OUT/'independent_audit.json',dict(status='PASS_local_reconstruction_not_supplier_certification',cases=2065,monthly_pools=len(fits),scored_methods_rows=4130,
        independent_refit_months=list(refits),independent_binary_refits=models_count,max_probability_difference=max_score_difference,
        all_day_weights_and_labels_verified=True,all_grid_maxima_and_fallbacks_verified=True,N14_references_exact=True,no2025plus_read=True,
        audit_sha256=core.digest(Path(__file__))))
    print('N18 independent audit PASS',len(refits),'months',max_score_difference)


if __name__=='__main__':main()
