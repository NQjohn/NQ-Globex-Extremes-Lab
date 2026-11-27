"""Descriptive closeout only; no change to decisions or frozen gate."""
import json
import numpy as np
from . import nq_i09 as run
from . import nq_n01 as core


def describe(values):
    a=np.asarray(values,float)
    return dict(n=len(a),median=float(np.median(a)) if len(a) else None,mean=float(np.mean(a)) if len(a) else None)


def main():
    run.verify();e=json.loads((run.OUT/'evaluation_pre2026.json').read_text());audit=json.loads((run.OUT/'independent_audit.json').read_text());assert not e['gate_passed'] and audit['status'].startswith('PASS')
    cases={d['day']:d for d in json.loads((run.PRIVATE/'cases2020_2023.json').read_text()) if d['day']>='2021-01-01'}
    rows=[r for r in json.loads((run.PRIVATE/'predictions2020_2023.json').read_text()) if r['day']>='2021-01-01'];details={}
    for m in ['C','F']:
        rr=[r for r in rows if r['method']==m];sides={};decomp=dict(both_past=0,mixed=0,both_future=0,uncertified=0)
        for r in rr:
            if r['metrics5m']['joint']:
                d=cases[r['day']]
                if d['first1m'] is None:decomp['uncertified']+=1
                else:
                    count=sum(d['first1m'][j]>r['signals'][j]['payload']['publication'] for j in range(2));decomp[['both_past','mixed','both_future'][count]]+=1
        for j in range(2):
            emitted=[];errors=[];signed=[];distance=[];remaining=[];past_delay=[];future_lead=[];hit=0;strict=0
            for r in rr:
                d=cases[r['day']];signal=r['signals'][j]
                if signal is None:continue
                p=signal['payload'];emitted.append(p);distance.append(abs(p['center']-p['current_close']));remaining.append((d['end']-p['publication'])/60)
                if d['target_known']:
                    err=p['center']-d['target'][j];signed.append(err);errors.append(abs(err))
                    if abs(err)<=20+1e-8:
                        hit+=1
                        if d['first1m'] is not None:
                            delta=(d['first1m'][j]-p['publication'])/60
                            if delta>0:strict+=1;future_lead.append(delta)
                            elif delta<0:past_delay.append(-delta)
            sides['H' if j==0 else 'L']=dict(signals=len(emitted),hit_full=hit,strict1m=strict,conditional_full=hit/len(emitted) if emitted else None,conditional_strict=strict/len(emitted) if emitted else None,absolute_error_points=describe(errors),signed_error_points=describe(signed),missing_error_targets=len(emitted)-len(errors),current_distance_points=describe(distance),minutes_to_close=describe(remaining),past_capture_delay_minutes=describe(past_delay),future_capture_lead_minutes=describe(future_lead))
        details[m]=dict(sides=sides,joint_timing_decomposition=decomp,days_with_any_signal=sum(any(s is not None for s in r['signals']) for r in rr),days_with_both_signals=sum(all(s is not None for s in r['signals']) for r in rr))
    core.save(run.OUT/'descriptive_closeout.json',dict(n=775,known_targets=sum(d['target_known'] for d in cases.values()),unknown_targets=sum(not d['target_known'] for d in cases.values()),minute_certified=sum(d['first1m'] is not None for d in cases.values()),methods=details))
    note='''# I09 clos : objectif futur sans gain robuste

Sur 775 séances 2021–2023, F obtient 27 doubles anticipations strictes minute (3,48 %), contre 23 (2,97 %) pour C. Écart +4/775, soit +0,52 point ; IC95 apparié [−0,65 ; +1,81]. La porte préfixée échoue. Aucun score 2026, aucun changement de quantile, de fenêtre, de perte ou de largeur après ces résultats.

| Politique | H/L complets | Joint complet | Au moins un complet | H/L futurs | Joint futur | Au moins un futur |
|---|---:|---:|---:|---:|---:|---:|
| C, récompense complète | 137/203 | 42/775 | 298/775 | 96/107 | 23/775 | 180/775 |
| F, récompense future | 163/148 | 35/775 | 276/775 | 118/112 | 27/775 | 203/775 |

1401 signaux pour chaque méthode, 149 absences de côté sur 1550 possibilités, aucun repli en validation. Les deux horloges strictes donnent ici les mêmes comptes ; cela ne change pas leur définition. Les horaires H/L ont été appris mensuellement sur des premières occurrences 5m déjà closes, identiques pour C/F. Les nouveaux horaires et la perte sont donc deux changements par rapport à I08 : seul C/F isole l'objectif. Ne pas attribuer à lui seul un écart à I08 à la nouvelle perte.

Le score F retire le profit des donneurs passés ; les donneurs à horloge non certifiée ont un payoff conservateur nul, sans affirmer que leur extrême physique était passé. Les masses restent divisées par le pool commun. Aucun accès au futur du jour courant pour émettre, aucun choix de meilleur événement de fin de journée. Deux signaux maximum, un par côté, prix figés et zones ±20.

Les sorties `clocks.json`, les métadonnées privées d'actions et `descriptive_closeout.json` gardent respectivement offsets mensuels et jours sources, tailles de pool/nombre récompensable, erreurs avec effectifs, fréquences conditionnelles et globales, distance au prix, temps restant, retard de reconnaissance et avance stricte. Les journaux individuels restent privés. L'absence L tardive ne modifie pas l'émission H antérieure : test builder et driver avec poison réel.

Audit PASS : quantile des horloges recalculé indépendamment par tri, pools et comptes des actions vérifiés, payloads/ticks/largeur et métriques rejoués. L'émission utilise le même noyau que le calcul ; l'optimum modal n'est pas résolu à nouveau indépendamment dans cet audit, et la certification minute reste celle d'I07. Pas de certification fournisseur ou de réception live. Cinq tests synthétiques PASS. Aucun processus actif à la clôture.

Les données 2021–2023 sont réutilisées : résultats exploratoires, pas confirmation indépendante. Les 50 % conjoints ne sont pas atteints. Aucun gain robuste de prévision revendiqué, ni promotion de C après lecture. La comparaison modifie l'incitation mais n'ajoute aucune information de marché ; ces résultats ne démontrent pas une impossibilité universelle. Aucun nouveau modèle lancé après ce lot. R2/alertes/caps et production inchangés ; aucun trade, achat ou push.
'''
    with (core.ROOT/'docs/NQ_I09_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    core.save(run.OUT/'resume.json',dict(status='closed_failed_pre2026_gate',n=775,strict_joint=dict(C=23,F=27),joint_full=dict(C=42,F=35),gate_passed=False,audit='PASS',active_workers=[],no2026_model_evaluation=True,report='docs/NQ_I09_CLOSEOUT.md',next='assess missing information before any further model; no new fit launched',push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I09 clos : gain non démontré\n\n[Clôture](NQ_I09_CLOSEOUT.md) : joint futur F27/C23 sur775, joint complet F35/C42. Gate échoué, audit PASS, aucun worker actif, aucun test2026. Aucun nouveau modèle lancé. R2 intact, push non retenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode();marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I09 closed failed pre2026 gate; no active worker',report='docs/NQ_I09_CLOSEOUT.md',resume='research/kestrel/nq_i09_asynchronous_pre2026/resume.json',next_family='no new fit launched; assess missing information',I09=dict(gate_passed=False,n=775,C_strict_joint=23,F_strict_joint=27,C_joint_full=42,F_joint_full=35,audit='PASS',no2026_model_evaluation=True));p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode())
    print('I09 closed; gate failed; no2026; no active worker',flush=True)


if __name__=='__main__':main()
