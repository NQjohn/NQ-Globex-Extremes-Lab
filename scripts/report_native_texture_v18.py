"""Report all frozen027 results, native availability and explicit source limits."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read
from src.features.native_texture_v18 import COLUMNS

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-027';STEM='MIDNIGHT_NATIVE_TEXTURE_V18'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-022','smooth_half_scott__deviations')}
    base_report(EXP,STEM,'Native five-second OHLCV texture — v18',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    fm=read(run['config']['feature_manifest']);data=read(run['config']['feature_input'])
    eligible=[p for p in data if p['mode']=='midnight' and '2019-01-01'<=p['session']<='2024-12-31']
    assert len(eligible)==1551
    availability={}
    lines=['','## Disponibilité native et limites','',
        'Ces variables décrivent des bougies OHLCV5s ; ce ne sont ni delta agressif, ni CVD, ni profondeur de carnet.',
        'Les volumes concentrés sont des volumes de bougies, pas des tailles de transactions individuelles.',
        'La disponibilité utilise la clôture5s plus un délai supposé de60secondes.',
        '**Les timestamps de réception historiques ne sont pas certifiés.** Cette hypothèse interdit une affirmation de disponibilité live prouvée.',
        'Les valeurs manquantes ne retirent aucune séance du score. Les23cibles inconnues restent des échecs.','',
        'Le contexte compact retire aussi des groupes anciens : son gain ponctuel ne peut pas être attribué aux seules variables natives.',
        'Le contrôle028 sans natives est figé séparément après027 pour isoler cette contribution.','',
        '| Année | Séances | 32variables complètes | Au moins une variable manquante |',
        '|---|---:|---:|---:|']
    for year in range(2019,2025):
        rows=[p for p in eligible if p['session'].startswith(str(year))]
        complete=sum(all(p['features'][k] is not None for k in COLUMNS) for p in rows)
        availability[str(year)]=dict(sessions=len(rows),complete=complete,incomplete=len(rows)-complete)
        lines.append(f'| {year} | {len(rows)} | {complete} | {len(rows)-complete} |')
    lines+=['',f'Source locale : {fm["native_rows_streamed"]:,}barres du cache natif2017–2024, hash vérifié avant décodage.',
        'Aucun prix2025+ décodé. Toutes les4130features ont été reconstruites et les champs historiques conservés.',
        'Incidents pré-score : résolution temporelle normalisée et compteur Python explicite pour le manifeste.',
        'La reprise vérifie le cache déjà créé à l’octet près ; aucun journal de prévision n’existait alors.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(native_availability_by_year=availability,assumed_lag_seconds=60,receive_time_certified=False,
        not_aggressor_flow=True,not_order_book=True,native_feature_manifest=fm)
    summary['retained_research_references']={
        'W1':dict(experiment_id='EXP-20261125-022',model='smooth_scott__deviations',joint=291/1551),
        'W2':dict(experiment_id=EXP,model='smooth_scott__native_compact',joint=86/1551,
            selection_is_exploratory=True,receive_time_certified=False)}
    summary['native_compact_effect_isolated']=False
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
