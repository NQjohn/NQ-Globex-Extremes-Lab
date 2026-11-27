"""Independent all-case source/donor/payoff audit; no 2025+ input."""
import json
from pathlib import Path
import numpy as np
from . import nq_n15 as model
from .nq_n03 import scenarios
from .nq_n14_sum import candidate_grid

def main():
    model.verify();cc=[c for c in model.cases() if c['clock']=='00:00'];rows=[]
    for name in ['development.json','evaluation_private.json']:rows+=json.loads((model.PRIVATE/name).read_text())
    lookup={(r['day'],r['method']):r for r in rows};archive={r['day']:r for r in json.loads((model.PRIVATE/'decision_archive.json').read_text())};bank=[];checked=0;maxerr=0.;known_count=0
    for c in cc:
        base=lookup[(c['day'],'control')];r=lookup[(c['day'],'extension_sum')];b=bank[-252:];a=archive[c['day']];raw=None if base['raw_prediction'] is None else np.array(base['raw_prediction'])
        assert a['donors']==[d['day'] for d in b]
        assert all(d['fit_end']<d['publication']<d['end']<c['pub'] for d in b)
        assert r['forecast']==base['forecast'];assert r['target_known']==c['target_known'];assert c['day']<'2025-01-01'
        if r['forecast']:
            p=scenarios(raw+np.array([d['error'] for d in b]),c);past=c['past'];assert past is not None
            xs,ys=candidate_grid(p,past=past);activeH=p[:,0]>past[0]+1e-8;activeL=p[:,1]<past[1]-1e-8
            # Direct matrix counts: independent of optimized sort/cumsum/prefix code.
            mh=np.mean((abs(xs[:,None]-p[None,:,0])<=20+1e-8)&activeH[None,:],axis=1)
            ml=np.mean((abs(ys[:,None]-p[None,:,1])<=20+1e-8)&activeL[None,:],axis=1)
            # Prefix bounds make order automatic: every H>=pastH>=pastL>=every L.
            h=xs[np.flatnonzero(mh>=mh.max()-1e-10)[0]];l=ys[np.flatnonzero(ml>=ml.max()-1e-10)[0]]
            np.testing.assert_array_equal([h,l],r['levels']);assert h>=l
            maxerr=max(maxerr,abs(mh.max()+ml.max()-a['payoff']['expected_extension_side_captures']))
            assert abs(np.mean(activeH)-a['payoff']['extension_mass_H'])<1e-12 and abs(np.mean(activeL)-a['payoff']['extension_mass_L'])<1e-12
            checked+=1
        if c['target_known']:
            known_count+=1
            for method in model.METHODS:
                rr=lookup[(c['day'],method)];err=None if rr['levels'] is None else abs(np.array(rr['levels'])-c['target'])
                np.testing.assert_array_equal(rr['hit'],[False,False] if err is None else err<=20+1e-8)
                for j,s in enumerate(['H','L']):assert rr['first_'+s+'_future']==bool(c['first'][j]>c['pub'])
        if c['y'] is not None and raw is not None:bank.append(dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=base['max_fit_label_end']))
    result=dict(source_cases=len(cc),known_targets=known_count,independently_maximized_decisions=checked,max_payoff_error=maxerr,all_donors_original_mass=True,prefix_makes_order_constraint_automatic=True,all_forecast_statuses_identical=True,all_capture_and_first_flags_recomputed=True,no2025plus_input=True,source_sha256=model.core.digest(Path(__file__)),selection_sha256=model.core.digest(model.OUT/'selection.json'),evaluation_sha256=model.core.digest(model.OUT/'evaluation.json'))
    model.core.save(model.OUT/'independent_audit.json',result)
    with (model.core.ROOT/'docs/NQ_N15_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:f.write(f'\nAudit indépendant :{len(cc)}cas, {checked}décisions maximisées par matrices de comptage directes ; écart maximal de payoff{maxerr:.3g}, banques originales reconstituées et captures/premièresoccurrences vérifiées. Les bornes du préfixe rendent H>=L automatique, permettant un contrôle indépendant des deux maxima. Les lignes future_sum expriment des côtés capturés pour100séances, pas une probabilité ni des points de probabilité. Une utilité nulle conserve la règle de départage sur la grille compacte N14 ; aucun minimum lexicographique sur un axe non borné n’est revendiqué.\n')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
