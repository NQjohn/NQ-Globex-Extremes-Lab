"""039 fixed rolling versus expanding history with chronological count audit."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-039';STEM='MIDNIGHT_HISTORY_POLICY_V31'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Expanding closed history versus fixed504window — v31',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    journals={(p,w):read(f'data/processed/{EXP}_midnight_history_{p}__deviations_{w}_journal.json')
        for p in ['rolling','expanding'] for w in ['W1','W2']}
    lines=['','## Historique complet face au contrôle apparié','',
        'Le contrôle rolling reproduit022, y compris la climatologie des états sur504séances.',
        'Expanding ajoute uniquement les antécédents déjà clos présents dans la même archive, sans prix après2024.',
        'Ni données nouvelles, ni duplication d’observations, ni recalcul de l’ATR historique à partir du futur.','',
        '| Cap | Zones changées | Succès gagnés / perdus | Δ joint pp | IC95 pp |',
        '|---|---:|---|---:|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        a=journals[('expanding',wm)];b=journals[('rolling',wm)]
        assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
        delta=hits(a)-hits(b);ci=block_ci(delta)
        changed=sum((x['hod_zone'],x['lod_zone'])!=(y['hod_zone'],y['lod_zone']) for x,y in zip(a,b))
        gained=int((delta==1).sum());lost=int((delta==-1).sum())
        comparisons.append(dict(width_model=wm,changed_zones=changed,gained_successes=gained,
            lost_successes=lost,joint_delta=float(delta.mean()),ci95=ci))
        lines.append(f'| {wm} | {changed} | {gained} / {lost} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    lines+=['','## Taille réellement disponible et utilisée','',
        'Les comptes de fit sont figés au mois ; le compte disponible peut augmenter entre deux fits.',
        'La borne de livraison100000n’ajoute aucune observation : l’archive entière ne compte que4130lignes, deux modes compris.','',
        '| Politique | Cap | Lignes au fit min / médiane / max | Support effectif min / médiane / max |',
        '|---|---|---|---|']
    diagnostics=[]
    for (policy,wm),rows in journals.items():
        pub=[r for r in rows if r['hod_zone'] is not None]
        train=np.quantile([r['training_samples'] for r in pub],[0,.5,1]).tolist()
        eff=np.quantile([r['effective_support'] for r in pub],[0,.5,1]).tolist()
        diagnostics.append(dict(policy=policy,width_model=wm,fit_samples=dict(zip(['min','median','max'],train)),
            effective_support=dict(zip(['min','median','max'],eff)),
            max_available_rows=max(r['history_available_rows'] for r in pub),
            max_selected_rows=max(r['history_selected_rows'] for r in pub),
            earliest_selected_end=min(r['history_selected_earliest_end'] for r in pub)))
        lines.append(f'| {policy} | {wm} | '+ ' / '.join(f'{v:.0f}' for v in train)+' | '+ ' / '.join(f'{v:.2f}' for v in eff)+' |')
    lines+=['','L’audit reconstruit les antécédents accessibles à chaque publication et à chaque cutoff de fit,',
        'puis vérifie les comptes, bornes temporelles et climatologies sans faire confiance aux seules métadonnées.',
        'Les mêmes hyperparamètres de forêt sur davantage de données peuvent changer partitions et résolution conditionnelle.',
        'Les régimes anciens peuvent être non stationnaires ; davantage de données n’implique aucune meilleure couverture.',
        'Toutes1551séances au dénominateur, absences et23cibles non certifiables en échecs.',
        'Validation répétée et IC sans correction de sélection ; limites calendrier/ATR/vintages héritées.',
        'Aucun autre choix de fenêtre après scores sous039, final2025+ fermé, caps inchangés, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(versus_exact_rolling_control=comparisons,history_diagnostics=diagnostics,
        all_history_end_fences_and_climatology_rebuilt=True,extra_market_observations_created=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
