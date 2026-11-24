"""Summarize completed experiment without refitting or releasing final test."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.data.cme_calendar import build_calendar,expected_grid
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261124-002'


def hit(row):
    return bool(row['hod_zone'] is not None and row['lod_zone'] is not None and row['hod'] is not None and row['lod'] is not None
        and row['hod_zone'][0]<=row['hod']<=row['hod_zone'][1] and row['lod_zone'][0]<=row['lod']<=row['lod_zone'][1])


def main():
    run=json.loads((ROOT/f'results/{EXP}.json').read_text())
    old=json.loads((ROOT/'results/EXP-20261124-001.json').read_text())
    audit=json.loads((ROOT/'results/audit_calendar_rollovers_v2/summary.json').read_text())
    scores=pd.read_csv(ROOT/f'results/{EXP}_LEADERBOARD.csv')
    paired=[]
    for model in run['config']['models']:
        for wm in run['config']['width_models']:
            a=json.loads((ROOT/f'data/processed/{EXP}_globex_open_{model}_{wm}_journal.json').read_text())
            b=json.loads((ROOT/f'data/processed/{EXP}_midnight_{model}_{wm}_journal.json').read_text())
            assert [r['session'] for r in a]==[r['session'] for r in b]
            differences=[int(hit(y))-int(hit(x)) for x,y in zip(a,b)]
            paired.append(dict(model=model,width_model=wm,sessions=len(a),joint_18=sum(map(hit,a))/len(a),joint_midnight=sum(map(hit,b))/len(b),
                               midnight_minus_18=sum(differences)/len(a),ci95_difference=block_ci(differences),
                               note='paired circular blocks10; no multiple-comparison adjustment'))
    (ROOT/f'results/{EXP}_PAIRED.json').write_text(json.dumps(paired,indent=2)+'\n',encoding='utf-8')

    ledger=pd.read_csv(ROOT/'results/audit_calendar_rollovers_v2/session_audit.csv')
    val=ledger[ledger.session>='2019-01-01']
    yearly=val.groupby(val.session.str[:4]).agg(sessions=('session','size'),targets_complete=('target_complete','sum'),
        forecasts_18_features=('globex_open_feature_valid','sum'),forecasts_midnight_features=('midnight_feature_valid','sum'))
    yearly.to_csv(ROOT/f'results/{EXP}_AVAILABILITY_BY_YEAR.csv')
    residual=[]
    calendar=build_calendar().set_index('session')
    data=pd.read_parquet(ROOT/run['config']['input'])
    wall=data.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    data['session']=(wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    incomplete=val[~val.target_complete]
    for r in incomplete.itertuples():
        grid=expected_grid(calendar.loc[r.session])
        selected=data[(data.session==r.session)&(data.contract==r.contract)]
        missing=grid.difference(pd.DatetimeIndex(selected.timestamp))
        outside=selected[~selected.timestamp.isin(grid)]
        if r.session>='2024-12-30':
            cause='preholdout_boundary_group_deliberately_unread'
        elif r.outside_calendar_bars:
            cause='timestamp_boundary_records_require_market_status_audit'
        elif r.session.startswith('2020-03'):
            cause='limit_state_or_MWCB_period_not_proven_vendor_loss'
        else:
            cause='unexplained_gap_requires_independent_feed_or_archive_metadata'
        residual.append(dict(session=r.session,contract=r.contract,missing_slots=r.missing_slots,
            outside_calendar_bars=r.outside_calendar_bars,classification=cause,
            missing_slot_times_ny=[t.tz_convert('America/New_York').isoformat() for t in missing],
            outside_record_first_event=[str(t) for t in outside.first_event],outside_record_last_event=[str(t) for t in outside.last_event],
            admitted_as_complete_target=False,omitted_from_global_denominator=False))
    (ROOT/f'results/{EXP}_RESIDUAL_CASES.json').write_text(json.dumps(residual,indent=2)+'\n',encoding='utf-8')
    lines=['# Audit CME/rollovers et backtests relancés — 24 novembre 2026','',
        'Développement2017–2018 ; validation2019–2024. **Aucun prix2025+ décodé ou évalué.**',
        f"Expérience `{EXP}`, code `{run['code_commit']}`. Aucun paramètre de modèle ou cap optimisé.",
        '', '## Disponibilité réellement restaurée','',
        '| Mesure | Étude initiale | Après audit |', '|---|---:|---:|',
        '| Journées au dénominateur | 1566 dates de semaine nominales | 1551 séances ouvertes |',
        '| Prévisions18h | 319 | 1474 |','| Prévisionsminuit | 323 | 1473 |',
        '| Prévisions18h manquantes | 1247 | 77 |','| Prévisionsminuit manquantes | 1243 | 78 |',
        '| Cibles non certifiables | Confondues avec absences | 18, séparées et pénalisées |','',
        '15dates de fermeture complète ont été retirées avant scoring. Sur les1551séances',
        'communes au calendrier corrigé, les absences passent de1232à77à18h et de1228à78àminuit.',
        'Disponibilité :95,04%à18h et94,97%àminuit. Cela mesure la restauration des entrées,',
        'pas une multiplication comparable de la qualité prédictive du modèle.',
        '', '## Douze résultats, toutes les séances incluses','',
        '| Heure | Modèle | Cap | Prévisions | HOD | LOD | Joint | IC95joint |',
        '|---|---|---|---:|---:|---:|---:|---|']
    for r in run['results']:
        m=r['metrics']; ci=m['joint_ci95']
        lines.append(f"| {r['mode']} | {r['model']} | {r['width_model']} | {m['valid_predictions']}/{m['sessions']} | {m['hod_accuracy']:.2%} | {m['lod_accuracy']:.2%} | {m['joint_accuracy']:.2%} | [{ci[0]:.2%}, {ci[1]:.2%}] |")
    lines+=['','Les journées sans prévision et les cibles inconnues restent des échecs dans ce',
        'score conservateur global ; aucune séance défavorable n’est retirée. Les probabilités',
        'ne sont pas calibrées. W1reste50points ; W2reste50×prix/27000, arrondi sans dépassement.',
        'Le classement est celui de la validation, **pas celui du test final**.',
        '', '## Comparaison appariée minuit moins18h','',
        '| Modèle | Cap | Différence joint | IC95différence |','|---|---|---:|---|']
    for p in paired:
        ci=p['ci95_difference']
        lines.append(f"| {p['model']} | {p['width_model']} | {p['midnight_minus_18']:+.2%} | [{ci[0]:+.2%}, {ci[1]:+.2%}] |")
    lines+=['','Bootstrap circulaire, blocs10séances,2000tirages, graine271828. Intervalles',
        'conditionnels au protocole et sans correction des comparaisons multiples.',
        'Ne pas confondre le meilleur de douze essais avec une supériorité robuste prouvée.',
        '', '## Corrections et données utilisées','',
        '- Reconstruction indépendante de94680203imprimés1s NQ outrights ;873000barres5m, tous contrats.',
        '- Calendrier : pause16h15–16h30NY avant28juin2021, supprimée après ; DST et horaires courts.',
        '- TR calculé avec clôture précédente du même contrat ; état Wilder conservé lors du roll.',
        '- Sélection du contrat au volume de la séance terminée précédente, gelée pour la journée.',
        '-32rollovers audités2017–2024, dont24en validation ;30/32sans remise à zéro ATR.',
        '- Aucun remplissage synthétique, aucun déplacement rétroactif des zones.',
        '- Disponibilité des features indépendante de la complétude future de la cible.',
        '', '## Absences résiduelles, sans masquage','',
        'Les18dates ci-dessous ont des cibles insuffisamment certifiées. Elles restent au',
        'dénominateur. Le JSON RESIDUAL_CASES contient tous les horodatages des trous, sans prix bruts.',
        '', '| Date | Slots absents | Imprimés hors segments | Classification |',
        '|---|---:|---:|---|']
    for r in residual:
        lines.append(f"| {r['session']} | {r['missing_slots']} | {r['outside_calendar_bars']} | {r['classification']} |")
    lines+=['','Plusieurs absences de mars2020 correspondent à des états limite/circuit breakers connus ;',
        'les seuls OHLCV ne distinguent pas une période sans transaction d’une perte fournisseur.',
        'Les imprimés hors segments sont proches des bornes de pause/clôture. Ils ne sont ni',
        'déplacés ni effacés de la source. Les TR incomplets réinitialisent encore l’échauffement',
        'de14séances, ce qui explique l’essentiel des77/78absences de features restantes.',
        '', 'Le groupe Parquet1317chevauche2025 : il est laissé entièrement non lu. Les deux dernières',
        'séances2024sont donc conservatrices et partielles. Ce choix garantit zéro décodage du test final.',
        '', '## Limites et suites','',
        'Les règles régulières sont corroborées par CME ; les exceptions de fêtes n’ont pas toutes',
        'leur archive annuelle officielle. Elles sont marquées non certifiées et font l’objet d’un',
        'cohort reporting séparé dans le JSON. Pas de calendrier déclaré prêt pour la production.',
        'Le volume passé et la clôture passée sont des baselines documentées ; le tick d’ouverture',
        'n’est pas reconstruit à partir d’une bougie future. La période de développement est désormais',
        '2017–2018 ; les historiques initiaux2010–2016ne sont pas exploités par ce nouveau cache.',
        '', '**80%joint non atteint.** Aucun modèle activé. Prochaine étape : états de marché historiques',
        'et métadonnées d’intégrité pour les cas résiduels ; toute admission moins conservatrice',
        'sera une expérience séparée, préenregistrée. Aucun réglage ne sera choisi sur le test final.',
        '', '## Tests et sauvegarde','',
        '32tests passent : ATR/rollover, sélection causale, DST, changement2021, fêtes, séparation',
        'features/cibles et quarantaine du groupe Parquet chevauchant le holdout. Les journaux',
        'de chaque prévision sont locaux, avec SHA256 versionnés. Les résultats001et ses incidents',
        'restent inchangés. Les nouveaux résultats sont sauvegardés dans un commit distinct.',
        '', 'Méthode et sources : [auditv2](../docs/CALENDAR_ROLLOVER_AUDIT_V2.md).',
        'Registre : `results/EXPERIMENT_REGISTRY.csv`.']
    (ROOT/'reports/CALENDAR_ROLLOVERS_BACKTEST_V2.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(scores[['mode','model','width_model','valid_predictions','joint_accuracy']].to_string(index=False))
    print('paired',json.dumps(paired,indent=2))


if __name__=='__main__':
    main()
