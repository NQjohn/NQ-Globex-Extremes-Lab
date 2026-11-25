"""040 aligned/elastic geometry comparisons and complete-prefix diagnostics."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-040';STEM='MIDNIGHT_SEQUENCE_ANALOGUE_V32'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Ordered prefix analogues with bounded time warping — v32',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');audit=read(f'results/{EXP}_VERIFICATION.json')
    journals={(k,w):read(f'data/processed/{EXP}_midnight_sequence_{k}__deviations_{w}_journal.json')
        for k in ['baseline','aligned','warped'] for w in ['W1','W2']}
    lines=['','## Alignement strict et élastique','',
        'Les deux méthodes analogues utilisent les mêmes séquences horaires, canaux, candidats, cadence quotidienne, scaling et K.',
        'La comparaison warped/aligné isole la géométrie ; face à la forêt baseline, inputs, famille et cadence diffèrent aussi.',
        'Le baseline possède le contexte complet022 ; les distances utilisent seulement les24valeurs horaires choisies.',
        'Le DTW répète des indices de distance, jamais des observations. Les cibles restent les paires originales des dates choisies.','',
        '| Comparaison | Cap | Succès gagnés / perdus | Δ joint pp | IC95 pp |',
        '|---|---|---|---:|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        for kind,ref in [('warped','aligned'),('aligned','baseline'),('warped','baseline')]:
            a=journals[(kind,wm)];b=journals[(ref,wm)]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    lines+=['','## Complétude et voisins','',
        '| Méthode | Cap | Candidats complets min / médiane / max | Voisins min / médiane / max | Replis publiés |',
        '|---|---|---|---|---:|']
    diagnostics=[]
    for kind in ['aligned','warped']:
        for wm in ['W1','W2']:
            pub=[p for p in journals[(kind,wm)] if p['hod_zone'] is not None]
            candidates=np.quantile([p['sequence_complete_candidates'] for p in pub],[0,.5,1]).tolist()
            active=[p for p in pub if not p['sequence_fallback']]
            neighbors=np.quantile([p['sequence_selected_count'] for p in active],[0,.5,1]).tolist() if active else [0,0,0]
            fallback=sum(p['sequence_fallback'] for p in pub)
            diagnostics.append(dict(method=kind,width_model=wm,complete_candidates=dict(zip(['min','median','max'],candidates)),
                selected_neighbors=dict(zip(['min','median','max'],neighbors)),fallback_publications=fallback,
                active_analogue_publications=len(active)))
            lines.append(f'| {kind} | {wm} | '+ ' / '.join(f'{v:.0f}' for v in candidates)+' | '+ ' / '.join(f'{v:.0f}' for v in neighbors)+f' | {fallback} |')
    lines+=['',f'Audit des sélections : {audit["sequence_support_and_mass_forecasts_recomputed"]} prévisions analogues avec dates choisies,',
        'complétude, ranking, distances et scaling reconstruits depuis les entrées sources ; masses des états et CDF de zone recalculées.',
        'Le calcul de distance est partagé avec production et testé séparément sur alignement/décalage connus ; ce n’est pas une validation externe.',
        'Le baseline et chaque repli sont comparés aux prévisions022 ; source horaire reconstruite et labels/legacy inchangés.',
        'Toutes1551séances restent au dénominateur, absences et23cibles inconnues en échecs.',
        'Aucun band/K/canal sélectionné après scores. Validation répétée et IC sans correction de sélection.',
        'Disponibilité/réceptions, calendrier/ATR/vintages hérités ; volume observé, pas de flux agressif ou carnet.',
        'Final2025+ fermé, caps inchangés, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_sequence_comparisons=comparisons,sequence_diagnostics=diagnostics,
        selected_support_and_mass_forecasts_recomputed=audit['sequence_support_and_mass_forecasts_recomputed'],
        observations_created_by_time_warp=False,source_hourly_v13_unchanged=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
