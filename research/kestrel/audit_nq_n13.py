"""Independent modal optima via sorted-endpoint counts, split and query audit."""
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_n13 as model
from .nq_q01_cases import cases

def independent_mode(y,e):
    lo=np.maximum(0,y-e[:,None]);hi=y+e[:,None];ys=np.unique(lo[:,1]);best=-1;point=None
    for a in np.unique(lo[:,0]):
        active=(lo[:,0]<=a+1e-12)&(hi[:,0]>=a-1e-12)
        lower=np.sort(lo[active,1]);upper=np.sort(hi[active,1])
        score=np.searchsorted(lower,ys+1e-12,side='right')-np.searchsorted(upper,ys-1e-12,side='left')
        b=int(np.argmax(score));count=int(score[b])
        if count>best:best=count;point=np.array([a,ys[b]])
    return point,best

def main():
    model.verify();cc=[c for c in cases() if c['clock']=='00:00'];lookup={c['day']:c for c in cc};fits=json.loads((model.PRIVATE/'fit_archive.json').read_text());fitby={f['month']:f for f in fits}
    queries=json.loads((model.PRIVATE/'queries.json').read_text());rows={}
    for name in ['development.json','evaluation_private.json']:rows.update({(r['day'],r['method']):r for r in json.loads((model.PRIVATE/name).read_text())})
    nodes=leaves=0;history=[];prior={}
    for c in cc:
        prior[c['day']]=history[-252:].copy()
        if c['y'] is not None:history.append(c)
    for f in fits:
        fitday=next(c['day'] for c in cc if c['pub']==f['fit_cutoff']);expected=prior[fitday];hh=f['history']
        assert [h['day'] for h in hh]==[c['day'] for c in expected]
        for h,c in zip(hh,expected):
            assert h['end']<f['fit_cutoff'] and h['publication']<h['end']
            np.testing.assert_array_equal(h['x'],c['features']);assert h['D20']==c['scale']
            y=[(c['target'][0]-c['past'][0])/c['scale'],(c['past'][1]-c['target'][1])/c['scale']];np.testing.assert_array_equal(h['y'],y)
        x=np.array([h['x'] for h in hh]);y=np.array([h['y'] for h in hh]);e=20/np.array([h['D20'] for h in hh]);cache={}
        def mode(ids):
            key=tuple(ids)
            if key not in cache:cache[key]=independent_mode(y[ids],e[ids])
            return cache[key]
        def sse(ids):return float(np.sum((y[ids]-y[ids].mean(axis=0))**2))
        def walk(t,ids,depth,kind):
            nonlocal nodes,leaves
            nodes+=1;assert t['indices']==ids.tolist() and t['n']==len(ids)
            p,k=mode(ids);np.testing.assert_array_equal(t['point'],p);assert t['count']==k
            best=0.;winner=None
            if depth<3 and len(ids)>=80:
                parent=sse(ids) if kind=='l2_modal' else k
                for feature in range(11):
                    threshold=float(np.median(x[ids,feature]));left=ids[x[ids,feature]<=threshold];right=ids[x[ids,feature]>threshold]
                    if min(len(left),len(right))<40:continue
                    gain=parent-sse(left)-sse(right) if kind=='l2_modal' else mode(left)[1]+mode(right)[1]-parent
                    if gain>best:best=float(gain);winner=(feature,threshold,left,right)
            if winner is None:assert 'feature' not in t;leaves+=1
            else:
                feature,threshold,left,right=winner;assert t['feature']==feature and t['threshold']==threshold and abs(t['gain']-best)<1e-8
                walk(t['left'],left,depth+1,kind);walk(t['right'],right,depth+1,kind)
        for kind in model.METHODS[1:]:walk(f['trees'][kind],np.arange(len(hh)),0,kind)
    for q in queries:
        c=lookup[q['day']];r=rows[(q['day'],q['method'])];assert q['active']==r['tree_active']
        if q['active']:
            f=fitby[q['fit_month']];assert f['fit_cutoff']<=c['pub'] and f['max_label_end']<c['pub'];t=f['trees'][q['method']]
            while 'feature' in t:t=t['left'] if c['features'][t['feature']]<=t['threshold'] else t['right']
            p=np.array(t['point']);np.testing.assert_array_equal(p,q['theta']);levels=np.round((c['past']+[p[0]*c['scale'],-p[1]*c['scale']])/.25)*.25
            np.testing.assert_array_equal(levels,r['levels'])
        else:
            b=rows[(q['day'],'control')];assert r['levels']==b['levels'] and r['forecast']==b['forecast']
        hit=bool(c['target_known'] and r['levels'] is not None and np.all(abs(np.array(r['levels'])-c['target'])<=20+1e-8));assert r['joint']==(r['forecast'] and hit)
        if not r['forecast']:assert not r['joint'] and not r['strict_joint']
    # Exact control archive replay, including unknown/fallback flags.
    for name in ['development.json','evaluation_private.json']:
        for r in json.loads((model.control.PRIVATE/name).read_text()):
            if r['clock']!='00:00':continue
            n=rows[(r['day'],'control')]
            assert all(n[k]==v for k,v in r.items() if k!='method')
    out=dict(source_sha256=core.digest(Path(__file__)),monthly_fits=len(fits),nodes=nodes,leaves=leaves,queries=len(queries),
        all_modal_optima_splits_histories_levels_captures_reconstructed=True,control_archive_exact=True,
        independent_optimizer='sorted lower/upper interval endpoint counts, no RangeMaximum reuse',holdout_price_rows_read=0)
    core.save(model.OUT/'independent_audit.json',out);print(json.dumps(out))

if __name__=='__main__':main()
