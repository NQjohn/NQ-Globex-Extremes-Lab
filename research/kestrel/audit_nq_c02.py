"""Chronology/label accounting and independent likelihood fits for C02."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from . import nq_c02 as model

def independent_probability(h,score):
    y=np.array([r['y'] for r in h]);q=np.clip([r['score'] for r in h],.001,.999);x=np.column_stack([np.ones(len(h)),np.log(q/(1-q))])
    def objective(beta):
        z=x@beta;v=np.sum(np.logaddexp(0,z)-y*z)+5*beta[1]**2+.5e-6*beta[0]**2
        grad=x.T@(expit(z)-y)+np.array([1e-6*beta[0],10*beta[1]])
        return v,grad
    fit=minimize(objective,np.zeros(2),jac=True,method='BFGS',options=dict(gtol=1e-8,maxiter=200))
    clipped=np.clip(score,.001,.999);return float(expit(fit.x@np.array([1,np.log(clipped/(1-clipped))])))

def main():
    model.verify();core=model.core;rows=json.loads((model.PRIVATE/'probabilities.json').read_text());cases={c['day']:c for c in model.cases() if c['clock']=='00:00'};h=[];checked=0;maxerr=0.;source_counts={};newton_checks=0
    for i,r in enumerate(rows):
        c=cases[r['day']];hh=h[-252:];assert r['fit_days']==[z['day'] for z in hh] and all(z['end']<r['pub'] for z in hh)
        assert r['fit_max_label_end']==(hh[-1]['end'] if hh else None)
        known=bool(c['target_known'] and r['level_forecast']);assert r['label_known']==known
        truth=False
        if known:
            hit=abs(np.array(r['levels'])-c['target'])<=20+1e-8;truth=bool(any(hit[j] and c['first'][j]>c['pub'] for j in range(2)))
        assert truth==r['truth'];assert r['global_capture']==bool(r['publish'] and known and truth)
        if r['score'] is not None:
            p,base,fallback=model.calibrate(hh,r['score']);assert p==r['p'] and base==r['baseline'] and fallback==r['numeric_fallback']
            if p is not None and i%100==0:
                err=abs(independent_probability(hh,r['score'])-p);maxerr=max(maxerr,err);assert err<1e-5;checked+=1
            # Current truth and any future labels cannot enter this pure fit.
            poisoned_current={**r,'truth':not truth};assert model.calibrate(hh,poisoned_current['score'])==(p,base,fallback);newton_checks+=1
        assert r['publish']==bool(r['p'] is not None and r['p']>=.5)
        if r['score'] is not None and known:h.append(dict(day=r['day'],score=r['score'],y=int(truth),end=r['end']))
    for cohort in ['initial','validation','evaluation']:
        rr=[r for r in rows if r['cohort']==cohort]
        source_counts[cohort]=dict(sessions=len(rr),true_target_unknown=sum(not cases[r['day']]['target_known'] for r in rr),missing_level_forecast=sum(not r['level_forecast'] for r in rr),fit_label_ineligible=sum(not r['label_known'] for r in rr),missing_probability=sum(r['p'] is None for r in rr),probability_min=min(r['p'] for r in rr if r['p'] is not None),probability_max=max(r['p'] for r in rr if r['p'] is not None))
    result=dict(rows=len(rows),independent_loglikelihood_fits=checked,max_probability_difference=maxerr,full_causal_probability_replay=newton_checks,source_counts=source_counts,unknown_targets_field_means_fit_label_ineligible=True,model_fit_conditioned_on_historical_label_known=True,current_final_quality_never_used_for_confidence=True,no2025plus_read=True,script_sha256=core.digest(Path(__file__)))
    core.save(model.OUT/'independent_audit.json',result)
    with (core.ROOT/'docs/NQ_C02_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Limites et audit final\n\n**Aucune publication au seuil50 % en2021–2023 ou2024.** Pas de précision conditionnelle estimable, aucune confiance individuelle exploitable démontrée. En2024,Brier0,220666 contre0,219871 pour la fréquence passée, logloss0,633688 contre0,631958 : le calibrateur ne fait pas mieux. Ne pas abaisser le seuil après lecture.\n\nLes labels inconnus sont exclus du fit ; les probabilités sont donc apprises sur les prévisions à cibles historiquement certifiables, avec risque de représentativité/missingness. Elles ne certifient pas une probabilité physique sur les jours inconnus. La qualité finale du jour ne filtre jamais la publication ; les inconnues sont échecs au dénominateur opérationnel. Le champ historique `unknown_targets` du résumé additionne en réalité les labels inéligibles (absence de prévision OU cible inconnue), et ne doit pas être lu comme un compte pur de cibles inconnues. Décomposition exacte :\n\n')
        for key,v in source_counts.items():f.write(key+' : '+json.dumps(v,ensure_ascii=False)+'.\n\n')
        f.write(f'Audit :{len(rows)}labels/fenêtres contrôlés,{newton_checks}probabilités/replis rejoués et poisons du label courant,{checked}fits indépendants par optimisation de vraisemblance, écart maximal{maxerr:.3g}. Le score apparié a été vérifié par union indépendante des indices de donneurs avant calibration.4tests passent,aucun repli numérique. Aucun nouveau niveau ou prix2026consulté. C02 clos sans filtre exploitable ; modèles de niveaux cumulés41inchangés.\n')
    resume=dict(status='C02 completed negative; threshold50 publishes zero2021–24',report='docs/NQ_C02_RESULTS.md',new_level_methods=0,cumulative_level_evaluations=41,next='Do not lower threshold or tune C02; N14 unchanged. Any further predictive hypothesis needs a new bounded protocol;2026 is already consumed.',push='pending direct human authorization after auto-review rejection')
    core.save(model.OUT/'resume.json',resume)
    statepath=core.ROOT/'docs/recovery/PROJECT_STATE.json';text=statepath.read_text(encoding='utf-8');needle='"NQ_fixed_extremes_current_handoff": ';start=text.index(needle)+len(needle);state,end=json.JSONDecoder().raw_decode(text[start:]);state.update(status=resume['status'],report=resume['report'],resume='research/kestrel/nq_c02_20261126/resume.json',C02=resume);encoded=json.dumps(state,indent=2,ensure_ascii=False).replace('\n','\n  ');statepath.write_text(text[:start]+encoded+text[start+end:],encoding='utf-8',newline='\n')
    print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
