"""All029 forecasts and matched incremental comparisons, never oracle selection."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-029';STEM='MIDNIGHT_POWELL_GEOMETRY_V20'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-027','smooth_scott__native_compact')}
    matched={'powell_deviations':('EXP-20261125-022','smooth_scott__deviations'),
             'powell_compact':('EXP-20261125-028','smooth_scott__compact_control')}
    base_report(EXP,STEM,'Learned Powell-port geometry — v20',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    fm=read(run['config']['feature_manifest']);features=read(run['config']['feature_input'])
    lines=['','## Apport incrémental face au même contexte sans Powell','',
        '| Contexte | Cap | Contrôle | Δ joint pp | IC95 Δ pp |','|---|---|---|---:|---|']
    comparisons=[]
    for r in run['results']:
        wm=r['width_model'];context=r['features'];ce,cm=matched[context]
        rows=read(f'data/processed/{EXP}_midnight_{r["model"]}_{wm}_journal.json')
        control=read(f'data/processed/{ce}_midnight_{cm}_{wm}_journal.json')
        fields=['session','hod','lod','anchor','atr','observed','contract']
        assert [[p[k] for k in fields] for p in rows]==[[p[k] for k in fields] for p in control]
        delta=hits(rows)-hits(control);ci=block_ci(delta)
        comparisons.append(dict(model=r['model'],width_model=wm,control_experiment=ce,control_model=cm,
            joint_delta=float(delta.mean()),ci95=ci))
        lines.append(f'| {context} | {wm} | {ce}/{cm} | {100*delta.mean():+.2f} | [{100*ci[0]:+.2f}; {100*ci[1]:+.2f}] |')
    availability={}
    lines+=['','## Source et disponibilité','',
        'Port de la reconstruction personnelle PowellV11, pas certification de l’original historique.',
        f'Blob Pine de référence : `{fm["personal_pine_blob"]}` ; SHA du port : `{fm["source_port_sha256"]}`.',
        'Géométrie OB définie ici par le range de la bougie précédente ; signaux FVG connus à clôture de la troisième.',
        'Le statut actif signifie absence de franchissement de la borne éloignée dans les seules barres déjà closes.',
        'Il ne décrit ni des ordres réels ni une profondeur de carnet ; ATP courant reste exclu à minuit.',
        'Une distance manquante peut simplement signifier absence de candidat actif, pas absence de barres.','',
        '| Année | Séances | Comptages observables | Comptages indisponibles |','|---|---:|---:|---:|']
    for year in range(2019,2025):
        rows=[p for p in features if p['mode']=='midnight' and p['session'].startswith(str(year))]
        known=sum(p['features']['powell_log_bars80'] is not None for p in rows)
        availability[str(year)]=dict(sessions=len(rows),observed_counts=known,unavailable_counts=len(rows)-known)
        lines.append(f'| {year} | {len(rows)} | {known} | {len(rows)-known} |')
    assert sum(v['sessions'] for v in availability.values())==1551
    lines+=['','Les séances sans comptages et les23cibles inconnues restent au dénominateur principal.',
        'Toutes les4130features sont recalculées depuis le cache fermé2017–2024 ; champs historiques conservés.',
        'Continuité2/3barres et barrières de disponibilité vérifiées ; filtrage selon le calendrier v2 partiellement certifié.',
        'La réception fournisseur réelle reste une limite héritée.',
        'Le choix du meilleur sur cette validation réutilisée reste exploratoire. Aucun modèle en production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_context_comparisons=comparisons,powell_availability=availability,
        reference_port_sha256=fm['source_port_sha256'],original_fidelity_certified=False,no_order_book_claim=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
