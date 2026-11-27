"""N06 conclusion, temporal interpretation, and exact continuation state."""
import json
from . import nq_n01 as core
from .nq_n06 import OUT

def main():
    ev=json.loads((OUT/'evaluation.json').read_text())['results'];choices=json.loads((OUT/'selection.json').read_text())['choices']
    timing=json.loads((OUT/'timing_audit.json').read_text())['results'];contrasts=json.loads((OUT/'paired_contrasts.json').read_text())
    selected={clock:ev[clock+'/'+method] for clock,method in choices.items()};report=core.ROOT/'docs/NQ_N06_RESULTS.md';t=report.read_text();marker='\n## Temporalité des captures et retouches\n';t=t.split(marker)[0]+marker+'\n'
    t+='[Clarification de la cible](NQ_METRIC_CLARIFICATION_2026-11-26.md) : les prix complets sont primaires ; une première occurrence déjà passée n’est pas une anticipation. Les choix N01–N04 sur strict_joint ne sont pas réécrits.\n\n'
    t+='| Heure / règle | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans passé |\n|---|---:|---:|---:|---:|\n'
    for key,m in timing.items():t+=f"| {key} | {m['price_joint']} | {m['strict_joint']} | {m['joint_with_at_least_one_past_extreme']} | {m['joint_boundary_without_past_extreme']} |\n"
    t+='\n| Heure / règle | Niveaux déjà visités H / L | Retouchés strictement après H / L | Sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |\n|---|---:|---:|---:|\n'
    for key,m in timing.items():
        h=m['sides']['H']['level'];l=m['sides']['L']['level'];t+=f"| {key} | {h['pre_observed']} / {l['pre_observed']} | {h['pre_and_post']} / {l['pre_and_post']} | {h['pre_without_any_later_compatible_certified']} / {l['pre_without_any_later_compatible_certified']} |\n"
    t+='\n| Heure / règle | Zones déjà visitées H / L | Retouchées strictement après H / L | Sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |\n|---|---:|---:|---:|\n'
    for key,m in timing.items():
        h=m['sides']['H']['zone'];l=m['sides']['L']['zone'];t+=f"| {key} | {h['pre_observed']} / {l['pre_observed']} | {h['pre_and_post']} / {l['pre_and_post']} | {h['pre_without_any_later_compatible_certified']} / {l['pre_without_any_later_compatible_certified']} |\n"
    t+='\nContacts compatibles avec les OHLC5min seulement, pas preuve d’un trade exact. Le post strict exclut la bougie de publication ; les compatibilités frontières sont isolées dans timing_audit.json. Une absence n’est présentée comme certifiable que si le prix manque aussi dans la frontière et que la séance est connue complète. Les contacts des niveaux diagnostiques ne sont pas des taux de réussite de prévision.\n\n## Conclusion et décision suivante\n\n'
    for clock in ['18:00','00:00']:
        m=selected[clock];d=contrasts[clock+'/multiday_minus_N04']['price'];lo,hi=d['ci95']
        t+=f"- {clock} : choix gelé {choices[clock]}, {m['joint']['count']}/259captures conjointes complètes ({m['joint']['rate']:.2%}), {m['strict_joint']['count']}anticipations strictes. Nouvelle information moins N04 : {d['delta_count']:+d}cas, IC95 du delta[{lo*100:+.2f};{hi*100:+.2f}]pp.\n"
    t+='\nLes trois variables ajoutées ne démontrent aucun gain : égalité9/259 à18h,10/259 contre11 àminuit, et les deux IC appariés de prix comprennent zéro. Aucun nouveau modèle n’a été retenu en validation. Aucun repli de prévision émise n’explique ces résultats2024 ; la disponibilité des variables ajoutées égale celle du contexte de base.\n\nAucun choix n’est remplacé après lecture de2024. Un petit écart ponctuel ne démontre pas une amélioration stable sur ce développement réutilisé. Aucun taux50% fiable n’est établi, aucune probabilité de confiance ni production activée. Famille close sans grille supplémentaire de fenêtres ou variables.\n\nProchaine décision recommandée : auditer une petite information de calendrier connue à publication plutôt que multiplier encore les horizons de prix. Dédupliquer les variables déterministes et macro déjà présentes au laboratoire market_math/v8 et052 ; prouver les vintages avant toute donnée d’annonce. Ce n’est pas une nouvelle source utilisable par défaut. Les calendriers exceptionnels, la réception réelle et l’intégrité du holdout restent à résoudre sans ouvrir le test ni élargir les zones. Une prochaine hypothèse devra être gelée séparément, avec N04/N06 conservés comme contrôles selon les choix historiques.\n'
    report.write_text(t,encoding='utf-8',newline='\n')
    resume=dict(status='N06 completed; no demonstrated50pct full-price joint; no live worker',report='docs/NQ_N06_RESULTS.md',protocol='docs/NQ_N06_PROTOCOL.md',
        primary='full_Globex_price_joint_all_scheduled_sessions',choices=choices,new_distinct_level_comparisons=2,control_replays=2,local_distinct_level_comparisons_cumulative=26,
        pending_worker=False,designated_holdout_opened=False,R2_changed=False,production=False,
        next='Audit and deduplicate small calendar-information hypothesis with point-in-time availability; no N06 window/feature retuning, no automatic use of old C01 confidence',
        reproduction=['rtk proxy python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02 research.kestrel.test_nq_n03 research.kestrel.test_nq_n04 research.kestrel.test_nq_calibration_c01 research.kestrel.test_nq_n05 research.kestrel.test_nq_n06',
            'rtk proxy python -X utf8 -B -m research.kestrel.report_nq_n06','rtk proxy python -X utf8 -B -m research.kestrel.complete_nq_n06'],
        full_replay='Clean licensed checkout with original N04/C01 archives: nq_n06 prepare; select; freeze; evaluate; report_nq_n06; report_nq_n06_timing once; complete_nq_n06. Existing generated JSON refuses overwrite.',
        preserve=['All N01-N05 source modules, protocols and archives','R2 and alerts','NQ2025+ designated holdout','production caps','all negative outcomes','parallel lab files'],
        limitations=['2017-2024 repeatedly reused','70 uncertified calendar exceptions','receipt latency not measured','first_event not first-trade proof','designated holdout prior-access scope to audit'])
    p=OUT/'resume.json'
    if p.exists():assert json.loads(p.read_text())==resume
    else:core.save(p,resume)
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';t=p.read_bytes().decode('utf-8');state=json.loads(t);h=state['NQ_fixed_extremes_current_handoff']
    h.update(status=resume['status'],protocol=resume['protocol'],report=resume['report'],resume='research/kestrel/nq_n06_20261126/resume.json',registry='research/kestrel/nq_n06_20261126/experiments.json',primary_comparisons=26,next_family=resume['next'])
    h['2024_selected_N06']={c:dict(method=choices[c],price_count=m['joint']['count'],strict_count=m['strict_joint']['count'],n=m['sessions']) for c,m in selected.items()}
    key='  "NQ_fixed_extremes_current_handoff": ';start=t.index(key)+len(key);end=t.index('  "selective_extremes_current_handoff"',start)
    p.write_bytes((t[:start]+json.dumps(h,indent=2,ensure_ascii=False).replace('\n','\n  ')+',\n'+t[end:]).encode('utf-8'))
    p=core.ROOT/'docs/REPRISE.md';t=p.read_bytes().decode('utf-8');start=t.index('Lot N0');end=t.index('**Direction prioritaire',start);a=selected['18:00'];b=selected['00:00']
    new=f"Lot N06 terminé : [résultats information multi-séances](NQ_N06_RESULTS.md).\n26comparaisons locales distinctes, deux replays N04 non ajoutés au compte.\nPrimaire : prix Globex complets, anticipation stricte et retouches distinctes.\n2024 réutilisé, choix18h : {a['joint']['count']}/259captures conjointes, {a['strict_joint']['count']}anticipations ;\nminuit : {b['joint']['count']}captures, {b['strict_joint']['count']}anticipations/259.\nAucune confiance live ou production, test désigné2025+ fermé, R2/alertes intacts.\nReprise : `research/kestrel/nq_n06_20261126/resume.json`, aucun worker.\nPas de retune N06 ; prochaine information de calendrier à auditer/dédupliquer.\n\n"
    p.write_bytes((t[:start]+new+t[end:]).encode('utf-8'));print(json.dumps(resume,indent=2))

if __name__=='__main__':main()
