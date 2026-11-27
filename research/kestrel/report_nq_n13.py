import json
import numpy as np
from . import nq_n01 as core
from . import nq_n13 as model
from .nq_q01_cases import cases
from .report_nq_n05 import price_contrast
from .complete_nq_n03 import contrast

def side_rows(rows,index):
    return [{**r,'joint':bool(r['forecast'] and r['hit'][index])} for r in rows]

def main():
    model.verify();s=json.loads((model.OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(model.OUT/'manifest.json')
    allrows=[]
    for name in ['development.json','evaluation_private.json']:allrows+=json.loads((model.PRIVATE/name).read_text())
    lookup={c['day']:c for c in cases() if c['clock']=='00:00'};blocks={};side={}
    for cohort in ['initial','validation','evaluation','all']:
        rows=[r for r in allrows if cohort=='all' or r['cohort']==cohort];blocks[cohort]=model.summary(rows)
        for method in model.METHODS:
            rr=[r for r in rows if r['method']==method];v=blocks[cohort][method];one=v['H']['captures']+v['L']['captures']-v['joint']['count'];v['at_least_one']=dict(count=one,rate=one/len(rr));v['neither']=dict(count=len(rr)-one,rate=1-one/len(rr))
            details={}
            for i,label in enumerate(['H','L']):
                known=[r for r in rr if r['forecast'] and r['target_known'] and r['levels'] is not None]
                signed=np.array([r['levels'][i]-lookup[r['day']]['target'][i] for r in known]);captured=[r for r in rr if r['forecast'] and r['hit'][i]]
                details[label]=dict(error_n=len(known),error_missing=len(rr)-len(known),signed_mean=float(signed.mean()),MAE=float(abs(signed).mean()),
                    signed_quantiles_05_25_50_75_95=np.quantile(signed,[.05,.25,.5,.75,.95]).tolist(),abs_quantiles_25_50_75_90=np.quantile(abs(signed),[.25,.5,.75,.9]).tolist(),
                    first_occurrence_future=sum(lookup[r['day']]['first'][i]>lookup[r['day']]['pub'] for r in captured),
                    already_formed=sum(lookup[r['day']]['first'][i]<lookup[r['day']]['pub'] for r in captured),
                    boundary=sum(lookup[r['day']]['first'][i]==lookup[r['day']]['pub'] for r in captured))
                # numpy integers must not leak into JSON.
                for k in ['first_occurrence_future','already_formed','boundary']:details[label][k]=int(details[label][k])
            side[cohort+'/'+method]=details
    rows=[r for r in allrows if r['cohort']=='evaluation'];comp={}
    for a,b in [('coverage_modal','l2_modal'),('coverage_modal','control'),('l2_modal','control')]:
        aa=[r for r in rows if r['method']==a];bb=[r for r in rows if r['method']==b]
        comp[a+'-'+b]=dict(price=price_contrast(aa,bb),strict=contrast(aa,bb),H=price_contrast(side_rows(aa,0),side_rows(bb,0)),L=price_contrast(side_rows(aa,1),side_rows(bb,1)))
    core.save(model.OUT/'evaluation.json',dict(status='reused2024_exploratory_joint_selection_unchanged',choice=s['choice'],results=blocks,side_diagnostics=side,contrasts=comp,
        selection_sha256=core.digest(model.OUT/'selection.json'),attempts_cumulative=38,holdout_price_rows_read=0))
    lines=['# N13 — objectif direct de split, mêmes feuilles modales continues','',
        f"Choix gelé conjoint sur775 séances2021–2023 : **{s['choice']}**. Joint : contrôle={s['validation']['control']['joint']['count']}, MSE/modal={s['validation']['l2_modal']['joint']['count']}, couverture/modal={s['validation']['coverage_modal']['joint']['count']}.2024 est du développement réutilisé, aucune validation indépendante.", '',
        '| Méthode00h | Joint2024, IC95 | HOD | LOD | Au moinsun | Aucun | Strict conjoint | Prévisions |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for k,v in blocks['evaluation'].items():
        j=v['joint'];lo,hi=j['ci95']
        lines.append(f"| {k} | {j['count']}/259 ({100*j['rate']:.2f}%, {100*lo:.2f}–{100*hi:.2f}%) | {v['H']['captures']} | {v['L']['captures']} | {v['at_least_one']['count']} | {v['neither']['count']} | {v['strict_joint']['count']} | {v['forecasts']}/259 |")
    lines+=['','247 cibles connues,12inconnues en échec ; abstentions également, aucune date supprimée. Le cap50%joint n’efface pas un éventuel progrès d’un côté. Métriques H/L supplémentaires demandées après gel : purement descriptives, aucune re-sélection/assemblage des meilleurs côtés2024.', '',
        '| Méthode/côté2024 | n erreur / manquants | Erreur signée moyenne | MAE | Captures àpremière occurrence future / déjàformées / frontière |',
        '|---|---:|---:|---:|---:|']
    for method in model.METHODS:
        for label,v in side['evaluation/'+method].items():
            lines.append(f"| {method}/{label} | {v['error_n']} / {v['error_missing']} | {v['signed_mean']:.2f} | {v['MAE']:.2f} | {v['first_occurrence_future']} / {v['already_formed']} / {v['boundary']} |")
    lines+=['','Les erreurs sont en points seulement sur cibles connues avec prévision. Réduire une MAE n’est pas identique àplus de captures±20 ; contact du niveau n’est pas capture de l’extrême. Fréquences, quantiles et toutes cohortes dans evaluation.json.', '',
        'Contrastes2024 appariés, blocs4semaines/2000/seed26011 ; non corrigés pour adaptativité :']
    for key,v in comp.items():
        for label in ['price','H','L']:
            q=v[label];lo,hi=q['ci95'];lines.append(f"- {key}/{label} : {q['delta_count']:+d}/259, {100*q['delta_rate']:+.2f}pp, IC95[{100*lo:+.2f};{100*hi:+.2f}].")
    lines+=['','Deux arbres, profondeur3/minfeuille40/pool252/fit mensuel, mêmes11features Q01 et mêmes représentants modaux CONTINUS. Seule la perte de split change : SSE des extensions normalisées contre gain du meilleur recouvrement conjoint. Un seuil médian par feature, pas de recherche supplémentaire. L’antécédent043 emploie un menu64 ;038 est L1, explicitement sans cette perte directe. Aucun apport de nouvelle information de marché revendiqué.', '',
        'Chaque ligne admet sa propre tolérance20/D20_i ; pas de bande normalisée constante. Le représentant continu maximise exactement les rectangles d’apprentissage>=0, puis niveaux courants arrondis .25. Une capture continue est conservée par arrondi avec bornes sur ticks ; l’arrondi peut ajouter des captures, donc objectif continu conservateur pas argmax tick exact. Comptes de feuilles non calibrés.', '',
        'Deux nouvelles méthodes, cumul38 ; Q01 contrôle historique et deux replays de qualité séparés. Tests mathématiques avant scores ; audit chrono/optima/splits/levels ensuite. Sources primaires et liens : NQ_PRIMARY_LITERATURE_REVIEW_2026-11-26.md. Aucun paramètre modifié après scores.18h reste Q01,9/259 en2024. Pas de50% acquis, test2025+fermé, R2/caps/production inchangés.']
    (core.ROOT/'docs/NQ_N13_RESULTS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf8'))
    print(json.dumps({k:dict(joint=v['joint']['count'],H=v['H']['captures'],L=v['L']['captures'],one=v['at_least_one']['count']) for k,v in blocks['evaluation'].items()}));print(json.dumps(comp))

if __name__=='__main__':main()
