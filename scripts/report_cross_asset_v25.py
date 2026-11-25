"""Frozen partial cross-asset context results and availability-controlled comparisons."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-033';STEM='MIDNIGHT_CROSS_ASSET_V25'


def cohort(p):
    f=p['features']
    if any(f[f'cross_{s}_return_360_bps'] is not None for s in ['eurusd','xauusd']):return 'price_context'
    if any(f[f'cross_{s}_coverage_360'] is not None for s in ['eurusd','xauusd']):return 'prefix_stale_or_short'
    return 'no_prefix'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Partial cross-asset context and availability controls — v25',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    snapshots=read('data/processed/cross_asset_examples_v25.json')
    contexts={p['session']:cohort(p) for p in snapshots if p['mode']=='midnight' and p['session']>='2019-01-01'}
    assert len(contexts)==1551
    first_source=next(i for i,(sid,c) in enumerate(contexts.items()) if c!='no_prefix')
    lines=['','## Prix face aux contrôles appariés','',
        'Les CFD EURUSD et or sont disponibles sur une partie de2023–2024 seulement.',
        'GER40 reste dans les sources archivées mais a été exclu du modèle avant scores, faute de disponibilité.',
        'Le contrôle blank garde les14colonnes inconnues ; availability ne conserve que couverture/staleness.',
        'Un changement de colonnes non constantes peut modifier les partitions de forêt : aucun effet économique causal affirmé.','',
        '| Comparaison | Cap | Δ joint pp | IC95 pp |','|---|---|---:|---|']
    comparisons=[];journals={}
    for r in run['results']:
        journals[(r['method'].removeprefix('cross_'),r['width_model'])]=read(f'data/processed/{EXP}_midnight_{r["model"]}_{r["width_model"]}_journal.json')
    for wm in ['W1','W2']:
        for a,b in [('prices','blank'),('prices','availability'),('prices','baseline'),('blank','baseline'),('availability','blank')]:
            ar=journals[(a,wm)];br=journals[(b,wm)]
            assert [(p['session'],p['hod'],p['lod']) for p in ar]==[(p['session'],p['hod'],p['lod']) for p in br]
            delta=hits(ar)-hits(br);ci=block_ci(delta)
            comparisons.append(dict(method=a,reference=b,width_model=wm,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {a} vs {b} | {wm} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    lines+=['','## Cohortes définies sans cible','',
        'La disponibilité courante détermine les cohortes ; les échecs, absences et cibles inconnues restent dans leurs dénominateurs.',
        'Ces diagnostics ne remplacent jamais le score principal sur1551séances.','',
        '| Méthode | Cap | Cohorte | Séances | Succès conjoints | Joint % |','|---|---|---|---:|---:|---:|']
    cohorts=[]
    for (kind,wm),rows in journals.items():
        for key in ['no_prefix','prefix_stale_or_short','price_context']:
            rr=[p for p in rows if contexts[p['session']]==key];n=len(rr);success=int(hits(rr).sum())
            score=success/n if n else None
            cohorts.append(dict(method=kind,width_model=wm,cohort=key,sessions=n,joint_successes=success,joint_accuracy=score))
            value=f'{100*score:.2f}' if n else '—'
            lines.append(f'| {kind} | {wm} | {key} | {n} | {success} | {value} |')
        assert sum(c['sessions'] for c in cohorts if c['method']==kind and c['width_model']==wm)==1551
    lines+=['','Baseline reproduit022 : zones, caps, masses et probabilités. Les trois designs augmentés',
        'reproduisent la même prévision avant la première source observée ; aucune donnée imputée rétroactivement.',
        'Une source absente aujourd’hui peut laisser des observations closes dans le réservoir : no_prefix n’est pas une ère homogène.',
        'M1 durée60s et délai60s supposé, sans reçus historiques certifiés. Aucun spread,volume ou prix après minuit.',
        'Sources CFD bid, couverture partielle, calendriers/ATR/vintages historiques hérités.',
        'Validation réutilisée et IC sans correction de sélection ; aucune confirmation indépendante ou activation.',
        'Final2025+ fermé, caps inchangés, aucun choix de méthode par année.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_context_comparisons=comparisons,availability_cohorts=cohorts,
        source_availability=read('data/manifests/cross_asset_features_v25.json')['availability'],
        early_no_source_sessions=first_source,
        ger40_in_model=False,historical_receipts_certified=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
