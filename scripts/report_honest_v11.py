"""Report only completed, independently verified frozen experiment 021."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-021'


def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))


def hits(rows):
    return np.asarray([int(r.get('hod') is not None and r.get('lod') is not None
        and r.get('hod_zone') is not None and r.get('lod_zone') is not None
        and r['hod_zone'][0]<=r['hod']<=r['hod_zone'][1]
        and r['lod_zone'][0]<=r['lod']<=r['lod_zone'][1]) for r in rows])


def main(exp=EXP,stem='MIDNIGHT_HONEST_V11',title='Honest density and residual transport — v11',additional_references=None,report_date='25 novembre 2026'):
    run=read(f'results/{exp}.json'); audit=read(f'results/{exp}_VERIFICATION.json')
    refs={'W1':('EXP-20261125-013','leaf_forest__deviations'),
          'W2':('EXP-20261124-009','007_base')}
    refrows={wm:read(f'data/processed/{e}_midnight_{m}_{wm}_journal.json') for wm,(e,m) in refs.items()}
    lines=['# '+title,'',
        f'{report_date}. {len(run["config"]["methods_by_mode"]["midnight"])} méthodes figées avant scores, {len(run["results"])} évaluations, gel '+run['code_commit']+'.',
        'Toutes les 1551 séances 2019–2024 ; absences et 23 cibles inconnues comptent comme échecs.',
        'W1=50 points ; W2=50×ancre/27000 ; ticks 0,25. Test final 2025+ fermé.',
        'Même validation déjà consultée : résultats exploratoires, aucune activation en production.','',
        '| Méthode | Cap | Publications | HOD % | LOD % | Joint % | IC95 joint % | Δ joint pp [IC95] |',
        '|---|---|---:|---:|---:|---:|---|---|']
    comparisons=[]
    additional=[]
    for r in run['results']:
        wm=r['width_model']; m=r['metrics']
        rows=read(f'data/processed/{exp}_midnight_{r["model"]}_{wm}_journal.json')
        assert [(x['session'],x['hod'],x['lod']) for x in rows]==[(x['session'],x['hod'],x['lod']) for x in refrows[wm]]
        delta=hits(rows)-hits(refrows[wm]); ci=block_ci(delta)
        comparisons.append(dict(model=r['model'],width_model=wm,delta=float(delta.mean()),ci95=ci))
        if additional_references:
            ae,am=additional_references[wm]
            ar=read(f'data/processed/{ae}_midnight_{am}_{wm}_journal.json')
            assert [(x['session'],x['hod'],x['lod']) for x in rows]==[(x['session'],x['hod'],x['lod']) for x in ar]
            ad=hits(rows)-hits(ar)
            additional.append(dict(model=r['model'],width_model=wm,reference_experiment=ae,
                reference_model=am,delta=float(ad.mean()),ci95=block_ci(ad)))
        lo,hi=m['joint_ci95']
        lines.append(f'| {r["model"]} | {wm} | {m["valid_predictions"]}/1551 | {100*m["hod_accuracy"]:.2f} | {100*m["lod_accuracy"]:.2f} | {100*m["joint_accuracy"]:.2f} | [{100*lo:.2f}; {100*hi:.2f}] | {100*delta.mean():+.2f} [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    if additional:
        lines+=['','## Comparaison aux références précédentes','',
            '| Méthode | Cap | Référence | Δ joint pp | IC95 pp |','|---|---|---|---:|---|']
        for a in additional:
            lines.append(f'| {a["model"]} | {a["width_model"]} | {a["reference_experiment"]}/{a["reference_model"]} | {100*a["delta"]:+.2f} | [{100*a["ci95"][0]:+.2f}; {100*a["ci95"][1]:+.2f}] |')
    best=[]
    for wm in refs:
        r=max((x for x in run['results'] if x['width_model']==wm),key=lambda x:x['metrics']['joint_accuracy']); best.append(r)
        lines+=['',f'## {wm} — {r["model"]} (choix exploratoire global)','',
            '| Année | Séances | Joint % |','|---|---:|---:|']
        for y,m in r['by_year'].items(): lines.append(f'| {y} | {m["sessions"]} | {100*m["joint_accuracy"]:.2f} |')
        lines+=['','États réalisés, diagnostic après clôture :']
        for s,m in r['by_realized_extension_state'].items(): lines.append(f'- État {s} : {m["sessions"]} séances, joint {100*m["joint_accuracy"]:.2f} %.')
        lines+=['',f'Extrêmes futurs seuls : {100*r["future_only_metrics"]["joint_accuracy"]:.2f} % (diagnostic distinct).']
    reached=any(r['metrics']['joint_accuracy']>=.3 for r in best)
    lines+=['','## Décision et limites','',f'30 % observés : {"oui" if reached else "non"}.',
        'Bootstrap circulaire blocs 10 séances, 2000 répétitions, seed 271828 ; IC sans correction de sélection.',
        'Le calendrier partiellement certifié, le proxy ATR et les vintages externes restent des limites héritées.',
        'Les distributions estimées ne sont pas de nouvelles observations de marché ni des probabilités de succès calibrées.',
        f'Audit : {audit["rows_verified"]} lignes et {audit["forecasts_verified"]} prévisions, métriques annuelles/états/futur recalculées ; caps, ticks, horodatages et hashes vérifiés.']
    (ROOT/f'reports/{stem}.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    summary=dict(experiment_id=exp,freeze=run['code_commit'],best=best,comparisons=comparisons,
        additional_reference_comparisons=additional,verification=audit,target30_observed=reached,final_test_opened=False,production_allowed=False)
    (ROOT/f'results/{stem}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps([dict(model=r['model'],width_model=r['width_model'],joint=r['metrics']['joint_accuracy']) for r in best]))


if __name__=='__main__': main()
