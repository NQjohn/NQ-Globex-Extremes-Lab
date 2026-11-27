"""Descriptive errors/contacts/initial cohort and bounded negative conclusion."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n15 as model
from .report_nq_n14_timing import contact

def main():
    model.verify();core=model.core;cases=model.cases();lookup={(c['day'],c['clock']):c for c in cases}
    dev=json.loads((model.PRIVATE/'development.json').read_text());rows=json.loads((model.PRIVATE/'evaluation_private.json').read_text());initial=model.summary([r for r in dev if r['cohort']=='initial'])
    ip=model.OUT/'initial_descriptive.json'
    if ip.exists():assert json.loads(ip.read_text())==initial
    else:core.save(ip,initial)
    d=pd.read_parquet(core.DATA);assert d.timestamp.max()<pd.Timestamp('2025-01-01',tz='UTC')
    a=np.column_stack([core.epoch_seconds(d.timestamp),d.high,d.low,d.instrument_id,core.epoch_seconds(d.available_at)])
    days=core.daykeys(a[:,0]);groups={day:a[days==day] for day in sorted(set(days)) if day.startswith('2024')}
    cal=pd.read_csv(core.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);bounds=cal.groupby('session').agg(s=('s','min'),e=('e','max')).to_dict('index')
    detailed=[];errors={}
    for method in model.METHODS:
        rr=[r for r in rows if r['method']==method];known=[r for r in rr if r['forecast'] and r['target_known']]
        errors[method]=dict(n=len(known),center_MAE=float(np.mean([r['geometry']['center_abs'] for r in known])),range_MAE=float(np.mean([r['geometry']['range_abs'] for r in known])),sides={s:dict(MAE=float(np.mean([r['error'][i] for r in known])),signed_mean=float(np.mean([r['levels'][i]-lookup[(r['day'],r['clock'])]['target'][i] for r in known]))) for i,s in enumerate(['H','L'])})
        for r in rr:
            pub=pd.Timestamp(r['publication_utc']).timestamp();bb=groups.get(r['day'],a[:0]);span=bounds[r['day']];bb=bb[(bb[:,3]==r['contract'])&(bb[:,0]>=span['s'])&(bb[:,0]<span['e'])]
            for i,side in enumerate(['H','L']):
                level=None if r['levels'] is None else r['levels'][i];z=dict(day=r['day'],method=method,side=side)
                for kind,eps in [('level',0),('zone',20)]:
                    pre=False if level is None else contact(bb[bb[:,4]<=pub],level,eps);post=False if level is None else contact(bb[bb[:,0]>pub],level,eps);edge=False if level is None else contact(bb[bb[:,0]==pub],level,eps)
                    assert post==r[kind+'_touch'][i]
                    z[kind]=dict(pre=pre,post=post,revisited=pre and post,pre_without_post=pre and not post,boundary=edge,certified_pre_without_later=bool(r['target_known'] and pre and not post and not edge))
                detailed.append(z)
    aggregate={m:{s:{kind:{key:sum(z[kind][key] for z in detailed if z['method']==m and z['side']==s) for key in ['pre','post','revisited','pre_without_post','boundary','certified_pre_without_later']} for kind in ['level','zone']} for s in ['H','L']} for m in model.METHODS}
    core.save(model.PRIVATE/'contact_audit.json',detailed);core.save(model.OUT/'errors_and_contacts.json',dict(errors=errors,contacts=aggregate,no2025plus_input=True))
    resume=dict(status='N15 bounded negative completed; no retuning',selection='extension_sum selected before2024 aggregation on2021–23 future-side sum',evaluation='70/259=27.03%future union vs78/259=30.12%N14; paired CI includes0',full_joint='7/259=2.70%',report='docs/NQ_N15_RESULTS.md',attempts_cumulative=41,holdout='No2025plus read inN15;2026 consumed separately by authorizedN14 test',next='Keep N14 frozen and do not promote N15. Changing payoff alone did not improve future union in reused2024. A further family needs a separate predictive-information/distribution hypothesis, not retuning this indicator or rescoring2026.',push='pending explicit human authorization after automatic approval rejection')
    core.save(model.OUT/'resume.json',resume)
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256'];assert all(core.digest(core.ROOT/p)==sha for p,sha in guard.items())
    with (core.ROOT/'docs/NQ_N15_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Décision du lot\n\n**Aucun progrès anticipatif établi.** Le choix N15 gelé sur2021–2023 est conservé comme fait historique, mais en2024réutilisé il atteint70/259=27,03 % d’unionfuture contre78/259=30,12 % pourN14 ; différence−8jours, IC[−6,23;+0,38]pp. Joint complet7/259=2,70 %. Aucun nouveau score2026, aucun ajustement de seuil ou scénario. N15 est clos négatif sans remplacer N14.\n\n')
        for m in model.METHODS:
            z=initial[m];e=errors[m]
            f.write(f"Initial2017–2020,{m},n={z['sessions']} : unionfuture{z['captures']['future_union']['count']},somme de côtés futurs{z['captures']['future_sum']['count']},joint{z['joint']['count']}. En2024,C_MAE{e['center_MAE']:.2f},R_MAE{e['range_MAE']:.2f},biaisH{e['sides']['H']['signed_mean']:+.2f},L{e['sides']['L']['signed_mean']:+.2f}pts,n={e['n']}.\n\n")
        f.write('3tests mathématiques passent,500petits cas vérifiés par grille de ticks indépendante,1914décisions auditées par comptage matriciel indépendant sur2065cas,erreur de payoff0. Replays Q01/N14exacts,poison des labels courants passé. R2/alertes/MTF intacts. Avant/après,retouches et erreurs détaillés dans errors_and_contacts.json ; prix et journaux privés exclus deGit. Un nouveau modèle choisi après ce lot ne peut pas présenter2026 comme test indépendant. Prochaine décision : ne pas retuner la préférence d’extension ; une autre piste devra apporter une hypothèse prédictive distincte et son protocole propre.\n')
    path=core.ROOT/'docs/recovery/PROJECT_STATE.json';text=path.read_text(encoding='utf-8');needle='"NQ_fixed_extremes_current_handoff": ';start=text.index(needle)+len(needle);state,end=json.JSONDecoder().raw_decode(text[start:]);state.update(status=resume['status'],report=resume['report'],protocol='docs/NQ_N15_EXTENSION_PAYOFF_PROTOCOL.md',resume='research/kestrel/nq_n15_20261126/resume.json',N15=resume,primary_comparisons=41)
    encoded=json.dumps(state,indent=2,ensure_ascii=False).replace('\n','\n  ');path.write_text(text[:start]+encoded+text[start+end:],encoding='utf-8',newline='\n')
    path=core.ROOT/'docs/REPRISE.md';old=path.read_bytes();header='## Dernier lot : N15 clos négatif, aucun retest2026\n\n[Rapport N15](NQ_N15_RESULTS.md) : préférer les extensions des scénarios donne70/259=27,03 % d’unionfuture en2024réutilisé, contre78/259pourN14 ; pas de gain établi. 41comparaisons locales cumulées. N14 reste figé. Résultat2026autorisé ci-dessous inchangé. Push en attente de réponse à la demande explicite, après refus du contrôle automatique.\n\n';path.write_bytes(header.encode('utf-8')+old)
    print('N15 negative archived; R2 unchanged; no2026 rescore')

if __name__=='__main__':main()
