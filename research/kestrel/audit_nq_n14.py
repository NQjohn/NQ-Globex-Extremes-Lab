import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_n14 as model
from .nq_n14_verify import verify
from .nq_q01_cases import cases

def independent_decision(p,past):
    # Construct candidates here, no import of tested optimizer/grid/marginals.
    vals=np.unique(np.r_[np.ceil((p.ravel()-20-1e-9)*4)/4,np.floor((p.ravel()+20+1e-9)*4)/4])
    if past is not None:vals=np.unique(np.r_[vals,past])
    xs=vals if past is None else vals[vals>=past[0]-1e-8];ys=vals if past is None else vals[vals<=past[1]+1e-8]
    sv=np.sort(p[:,0]);tv=np.sort(p[:,1]);hc=np.searchsorted(sv,xs+20+1e-8,'right')-np.searchsorted(sv,xs-20-1e-8,'left');lc=np.searchsorted(tv,ys+20+1e-8,'right')-np.searchsorted(tv,ys-20-1e-8,'left')
    best=-1;point=None
    for x,hits in zip(xs,hc):
        valid=ys<=x+1e-8
        if not valid.any():continue
        counts=lc[valid];k=int(np.argmax(counts));score=int(hits+counts[k])
        if score>best:best=score;point=np.array([x,ys[valid][k]])
    return point,best/len(p)

def main():
    verify();cc=cases();base={};rows={};trace={(r['day'],r['clock']):r for r in json.loads((model.PRIVATE/'decision_archive.json').read_text())}
    for name in ['development.json','evaluation_private.json']:
        base.update({(r['day'],r['clock']):r for r in json.loads((model.control.PRIVATE/name).read_text())})
        rows.update({(r['day'],r['clock'],r['method']):r for r in json.loads((model.PRIVATE/name).read_text())})
    bank={clock:[] for clock in ['18:00','00:00']};active=0;maxmass=0.
    for i in range(0,len(cc),2):
        pending=[]
        for c in cc[i:i+2]:
            key=(c['day'],c['clock']);old=base[key];r=rows[(*key,'marginal_sum')];control=rows[(*key,'control')];t=trace[key];bb=bank[c['clock']][-252:]
            assert all(control[k]==v for k,v in old.items() if k!='method');assert t['donor_days']==[b['day'] for b in bb]
            assert all(b['end']<c['pub'] and b['fit_end']<b['publication']<b['end'] for b in bb)
            raw=old['raw_prediction'];assert r['forecast']==old['forecast']
            if old['forecast']:
                z=np.array(raw)+np.array([b['error'] for b in bb]);center=c['anchor']+c['scale']*z[:,0];width=np.maximum(.25,c['scale']*np.exp(np.clip(z[:,1],-10,10)))
                p=np.column_stack([center+width/2,center-width/2])
                if c['past'] is not None:p[:,0]=np.maximum(p[:,0],c['past'][0]);p[:,1]=np.minimum(p[:,1],c['past'][1])
                levels,score=independent_decision(p,c['past']);np.testing.assert_array_equal(levels,r['levels']);hit=abs(p-levels)<=20+1e-8
                vals=dict(expected_side_count=float(hit.sum()/len(p)),marginal_H=float(hit[:,0].mean()),marginal_L=float(hit[:,1].mean()),joint=float(np.all(hit,axis=1).mean()),union=float(np.any(hit,axis=1).mean()))
                for k,v in vals.items():maxmass=max(maxmass,abs(v-t['mass'][k]));assert abs(v-t['mass'][k])<1e-12
                assert abs(score-vals['expected_side_count'])<1e-12;active+=1
            else:assert r['levels']==old['levels'] and not r['joint'] and not r['strict_joint']
            realhit=bool(c['target_known'] and r['levels'] is not None and np.all(abs(np.array(r['levels'])-c['target'])<=20+1e-8));assert r['joint']==(r['forecast'] and realhit)
            if c['y'] is not None and raw is not None:pending.append((c['clock'],dict(day=c['day'],error=c['y']-raw,end=c['end'],publication=c['pub'],fit_end=old['max_fit_label_end'])))
        for clock,b in pending:bank[clock].append(b)
    out=dict(source_sha256=core.digest(Path(__file__)),cases=len(cc),active_outputs=active,Q01_controls_exact=True,
        all_scenarios_donors_decisions_masses_captures_reconstructed=True,max_mass_error=maxmass,
        independent_decision='independent union-grid and direct per-H search over admissible L counts; full-tick synthetic tests separate',holdout_price_rows_read=0)
    core.save(model.OUT/'independent_audit.json',out);print(json.dumps(out))

if __name__=='__main__':main()
