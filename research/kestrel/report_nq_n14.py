import json
import numpy as np
from . import nq_n01 as core
from . import nq_n14 as model
from .nq_n14_verify import verify
from .nq_q01_cases import cases
from .complete_nq_n03 import contrast

def value(r,key):
    h=int(r['forecast'] and r['hit'][0]);l=int(r['forecast'] and r['hit'][1])
    return {'joint':int(r['joint']),'strict':int(r['strict_joint']),'H':h,'L':l,'union':int(h or l),'side_sum':h+l}[key]

def paired(a,b,key):
    q=contrast([{**r,'strict_joint':value(r,key)} for r in a],[{**r,'strict_joint':value(r,key)} for r in b])
    q['units']='expected captured sides per session, NOT probability' if key=='side_sum' else 'capture fraction of all sessions'
    if key=='side_sum':q.pop('candidate_only');q.pop('reference_only')
    return q

def main():
    verify();s=json.loads((model.OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(model.OUT/'manifest.json')
    allrows=[]
    for name in ['development.json','evaluation_private.json']:allrows+=json.loads((model.PRIVATE/name).read_text())
    lookup={(c['day'],c['clock']):c for c in cases()};blocks={};side={}
    for cohort in ['initial','validation','evaluation','all']:
        rr=[r for r in allrows if cohort=='all' or r['cohort']==cohort];blocks[cohort]=model.summary(rr)
        for clock in ['18:00','00:00']:
            for method in model.METHODS:
                rows=[r for r in rr if r['clock']==clock and r['method']==method];details={}
                for i,label in enumerate(['H','L']):
                    known=[r for r in rows if r['forecast'] and r['target_known'] and r['levels'] is not None]
                    signed=np.array([r['levels'][i]-lookup[(r['day'],clock)]['target'][i] for r in known]);hits=[r for r in rows if r['forecast'] and r['hit'][i]]
                    details[label]=dict(error_n=len(known),error_missing=len(rows)-len(known),signed_mean=float(signed.mean()),MAE=float(abs(signed).mean()),
                        signed_quantiles_05_25_50_75_95=np.quantile(signed,[.05,.25,.5,.75,.95]).tolist(),abs_quantiles_25_50_75_90=np.quantile(abs(signed),[.25,.5,.75,.9]).tolist(),
                        first_occurrence_future=int(sum(lookup[(r['day'],clock)]['first'][i]>lookup[(r['day'],clock)]['pub'] for r in hits)),
                        already_formed=int(sum(lookup[(r['day'],clock)]['first'][i]<lookup[(r['day'],clock)]['pub'] for r in hits)),
                        boundary=int(sum(lookup[(r['day'],clock)]['first'][i]==lookup[(r['day'],clock)]['pub'] for r in hits)))
                details['at_least_one_first_future']=sum(bool(r['forecast'] and ((r['hit'][0] and r['first_H_future']) or (r['hit'][1] and r['first_L_future']))) for r in rows)
                side[cohort+'/'+clock+'/'+method]=details
    rows=[r for r in allrows if r['cohort']=='evaluation'];comp={}
    for clock in ['18:00','00:00']:
        a=[r for r in rows if r['clock']==clock and r['method']=='marginal_sum'];b=[r for r in rows if r['clock']==clock and r['method']=='control']
        comp[clock]={key:paired(a,b,key) for key in ['joint','strict','H','L','union','side_sum']}
    core.save(model.OUT/'evaluation.json',dict(status='reused2024_exploratory_not_independent',choices=s['choices'],results=blocks,
        side_diagnostics=side,contrasts=comp,selection_sha256=core.digest(model.OUT/'selection.json'),attempts_cumulative=40,holdout_price_rows_read=0))
    lines=['# N14 — somme marginale sur scénarios Q01 inchangés','',
        f"Choix gelés sur somme H+L2021–2023 :18h={s['choices']['18:00']}, minuit={s['choices']['00:00']}. Aucun nouveau fit/source/feature : prévisions brutes, banques et paires Q01 exactement reproduites. Deux nouvelles évaluations indépendantes par horaire, cumul40 (pas40études indépendantes).", '',
        '| Heure/méthode2024 | HOD | LOD | Somme H+L | Au moinsun | Joint | Aucun | Strict conjoint | Prévisions |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for key,v in blocks['evaluation'].items():
        lines.append(f"| {key} | {v['H']['captures']}/259 | {v['L']['captures']}/259 | {v['side_capture_count']} | {v['at_least_one']}/259 | {v['joint']['count']}/259 | {v['neither']}/259 | {v['strict_joint']['count']}/259 | {v['forecasts']}/259 |")
    lines+=['','Toutes259 séances conservées,247 cibles connues et12 inconnues échouant aux captures. Somme H+L =nombre de côtés capturés (0..2par jour), pas une probabilité ; au moinsun=H+L−joint. Aucun assemblage posthoc de meilleurs côtés2024. Les masses internes ne sont pas calibrées.', '',
        '| Heure/méthode/côté | MAE / erreur signée moyenne | n erreur / manquants | Capture future / déjàformée / frontière |',
        '|---|---:|---:|---:|']
    for key,v in side.items():
        if not key.startswith('evaluation/'):continue
        for label in ['H','L']:
            z=v[label];lines.append(f"| {key[11:]}/{label} | {z['MAE']:.2f} / {z['signed_mean']:.2f} | {z['error_n']} / {z['error_missing']} | {z['first_occurrence_future']} / {z['already_formed']} / {z['boundary']} |")
    lines+=['','Erreurs en points sur cibles connues avec prévision. Contact du niveau et capture de l’extrême ne sont pas équivalents ; le gain d’un extrême déjàformé est reconnaissance, pas anticipation.', '', 'N14−Q01 apparié2024, IC blocs4semaines/2000/seed26011, sans correction adaptativité :']
    for clock,v in comp.items():
        for key,q in v.items():
            lo,hi=q['ci95'];unit='côtés/100séances' if key=='side_sum' else 'pp'
            lines.append(f"- {clock}/{key} : {q['delta_count']:+d}/259 ; {100*q['delta_rate']:+.2f} {unit}, IC95[{100*lo:+.2f};{100*hi:+.2f}].")
    lines+=['','Objectif : maximiser la SOMME des masses marginales sous H>=L et bornes connues, sans supposer indépendance. Les probabilités d’intersection/union restent différentes. Q01 clamp le préfixe APRÈS son optimiseur conjoint ; N14 impose les bornes AVANT et emploie l’union de candidats des deux axes pour son départage exact. Même support/scénarios mais différence de domaine/tie/traitement physique divulguée, pas une attribution abstraite au seulobjectif.', '',
        'Tests indépendants sur grille complète ticks et cas pondérés ; replay Q01, archives causalement clôturées et audit des nouveaux niveaux. Pas de nouveau modèle de densité, zéro fit, tolérance±20/tick.25 figées. Tous2017–2024 déjà consultés, pas de confiance live/activation/R2/caps modifiés. Test2025+ fermé. Le50%joint reste un cap ; un progrès d’un côté est nommé comme tel et doit garder son incertitude et sa temporalité.']
    (core.ROOT/'docs/NQ_N14_RESULTS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf8'))
    print(json.dumps({k:dict(H=v['H']['captures'],L=v['L']['captures'],sum=v['side_capture_count'],one=v['at_least_one'],joint=v['joint']['count']) for k,v in blocks['evaluation'].items()}));print(json.dumps(comp))

if __name__=='__main__':main()
