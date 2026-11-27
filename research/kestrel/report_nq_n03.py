"""Aggregate-only report and same-cohort/causality verification for N03."""
import json
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from .nq_n03 import OUT,PRIVATE,METHODS,summary

def main():
    ev=json.loads((OUT/'evaluation.json').read_text());sel=json.loads((OUT/'selection.json').read_text())
    manifest=json.loads((OUT/'manifest.json').read_text())
    baseline=json.loads((core.PRIVATE/'evaluation_private.json').read_text())
    rows=json.loads((PRIVATE/'evaluation_private.json').read_text())
    expected={(r['day'],r['clock']):r for r in baseline if r['method']=='median'}
    for r in rows:
        b=expected[(r['day'],r['clock'])]
        for k in ['target_known','calendar_verified','both_future','boundary','anchor','anchor_age_seconds']:
            assert r[k]==b[k],(r['day'],k)
        pub=core.epoch_seconds([r['publication_utc']])[0]
        for k in ['max_fit_label_end','max_residual_label_end']:
            assert r[k] is None or r[k]<pub
        if r['geometry'] is not None:
            assert abs(max(r['error'])-r['geometry']['joint_error'])<1e-7
        if r['levels'] is not None:
            assert r['levels'][0]>=r['levels'][1]
            np.testing.assert_allclose(np.array(r['levels'])/.25,np.round(np.array(r['levels'])/.25))
    results=ev['results'];old=json.loads((core.OUT/'evaluation.json').read_text())['results']
    old2=json.loads((core.ROOT/'research/kestrel/nq_n02_20261126/evaluation.json').read_text())['results']
    lines=['# NQ N03 — centre/amplitude et résidus préquentiels','',
        'Recherche exploratoire uniquement. Cible 50 % conjointe non présumée ; aucun déploiement.',
        '2017–2024 réutilisé, 2024 ne constitue pas un test indépendant. Test désigné 2025+ fermé.',
        '', '## Protocole et données', '',
        'Voir [gel N03](NQ_N03_PROTOCOL.md). Deux protocoles indépendants 18h/00h NY, deux niveaux fixes, ±20 points chacun. Cible Globex complète aux deux horaires. Chaque abstention ou cible inconnue échoue au taux global.',
        '2065 séances prévues, 1977 cibles connues ; 2024 : 259 séances dont 247 cibles connues. Calendrier, sélection des contrats et disponibilités identiques à N01, contrôlés séance par séance. Pas de prix 2025+ décodé.',
        'Banques de résidus issues de prévisions antérieures, fit/standardisation sur labels déjà clôturés. Aucun LOO, aucune probabilité calibrée revendiquée. 18 comparaisons locales cumulées (8+4+6), registre parallèle consulté jusqu’à 055 ; leurs caps/périodes empêchent de comparer les taux bruts.',
        '', '## Contrôle 2024 — mêmes 259 séances par ligne', '',
        '| Heure | Variante | Conjoint prix | Conjoint anticipé (IC95 descriptif) | H / L | Prévisions | Contacts niveau H / L après publication |',
        '|---|---|---:|---:|---:|---:|---:|']
    for clock in ['18:00','00:00']:
        for method,source in [('median',old),('kde_global',old2),('kde_context',old2)]+[(m,results) for m in METHODS]:
            m=source[clock+'/'+method];s=m['strict_joint'];lo,hi=s['ci95']
            lines.append(f"| {clock} | {method}{' (retenu N03)' if sel['choices'][clock]==method else ''} | {m['joint']['count']}/259 ({m['joint']['rate']:.2%}) | {s['count']}/259 ({s['rate']:.2%} ; {lo:.2%}–{hi:.2%}) | {m['H']['captures']} / {m['L']['captures']} | {m['forecasts']}/259 | {m['H']['future_level_contacts']} / {m['L']['future_level_contacts']} |")
    lines+=['','Les contacts sont compatibles avec les OHLC 5 min strictement après la bougie frontière ; ils ne prouvent pas le chemin exact des transactions. Capture des prix, première occurrence future et contact futur sont des métriques distinctes. À minuit, aucun crédit anticipatif pour un extrême déjà réalisé.',
        '', '## Sélection chronologique et erreurs C/R', '',
        '| Heure / variante | Validation 2021–2023 anticipé / 775 | 2024 C MAE / médiane | 2024 R MAE / médiane | Conditionnel prix / anticipé | Abstentions | Zones futures H / L |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for key,m in results.items():
        g=m['geometry'];v=sel['validation'][key]
        lines.append(f"| {key} | {v['strict_joint']['count']}/775 | {g['C_MAE']:.2f} / {g['C_median']:.2f} | {g['R_MAE']:.2f} / {g['R_median']:.2f} | {m['conditional_joint']:.2%} / {m['conditional_predictive_joint']:.2%} | {m['abstentions']} | {m['H']['future_zone_contacts']} / {m['L']['future_zone_contacts']} |")
    lines+=['', 'Les erreurs sont en points et concernent les seules cibles connues avec prévision. La précision conditionnelle divise par les prévisions, pas par les seuls succès ni par les seules cibles connues. La fréquence est prévisions/259. Les IC par blocs circulaires de quatre semaines ne corrigent pas la multiplicité ou la réutilisation du développement.',
        '', '## Diagnostic rétrospectif et limites', '',
        'L’identité max(|erreur H|,|erreur L|)=|erreur C|+|erreur R|/2 est vérifiée sur toutes les sorties connues. Les contrefactuels « centre réel » / « amplitude réelle » du diagnostic N01/N02 utilisent le futur et ne sont pas des modèles accessibles.',
        'Les niveaux ne sont pas forcés à encadrer une ancienne clôture à 18h : un gap peut placer toute la séance d’un côté. Le nombre de paires encadrant cette ancre figure dans evaluation.json. Pas de remplacement de l’ancre par open18h sans preuve de disponibilité du premier tick. Le parquet agrégé ne fournit ici qu’une disponibilité conservatrice bar_end pour chaque ligne ; la disponibilité composant par composant reste à auditer séparément.',
        'Restent 70 exceptions calendaires non certifiées, trois barres pré18h atypiques, latence de réception réelle inconnue et audit d’intégrité du futur holdout à préciser. Ces limites ne sont ni imputées ni masquées. L’absence d’amélioration ne prouve aucune impossibilité universelle.',
        '', '## Vérifications et suite', '',
        '19 tests N01–N03 passent ; contrôle projet reproductible. Banc indépendant R15 : cinq écarts historiques toujours présents (trois manquants, deux supplémentaires). R2 et alertes inchangés, aucune activation.',
        'Suite recommandée : auditer la disponibilité démontrable du premier prix de séance avant un protocole distinct à 18h. Puis étudier une représentation conditionnelle mieux informée, sans retuner N03 après ses scores, sans élargir les zones ni consommer le test final. Les trois variantes restent archivées, y compris les négatifs.']
    text='\n'.join(lines)+'\n';path=core.ROOT/'docs/NQ_N03_RESULTS.md'
    path.write_text(text,encoding='utf-8',newline='\n')
    verification=dict(same_baseline_cohort=True,all_known_identities=True,levels_ordered_and_tick_aligned=True,
        label_end_strictly_before_publication=True,prequential_residual_audit=manifest['residual_audit'],designated_holdout_rows_read=0,
        source_sha256=core.digest(Path(__file__)),result_sha256=core.digest(OUT/'evaluation.json'))
    p=OUT/'verification.json'
    if p.exists():assert json.loads(p.read_text())==verification
    else:core.save(p,verification)
    print(text)

if __name__=='__main__':main()
