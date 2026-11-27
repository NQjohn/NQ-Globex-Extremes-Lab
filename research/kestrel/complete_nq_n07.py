"""Save temporal interpretation and precise N07 continuation state."""
import json
from . import nq_n01 as core
from .nq_n07 import OUT

def main():
    ev=json.loads((OUT/'evaluation.json').read_text())['results'];selection=json.loads((OUT/'selection.json').read_text());choice=selection['choices']['00:00'];selected=ev['00:00/'+choice]
    timing=json.loads((OUT/'timing_audit.json').read_text())['results'];contrasts=json.loads((OUT/'paired_contrasts.json').read_text())
    report=core.ROOT/'docs/NQ_N07_RESULTS.md';text=report.read_text();marker='\n## Captures déjà formées et retouches\n';text=text.split(marker)[0]+marker+'\n'
    text+='| Règle minuit | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans passé |\n|---|---:|---:|---:|---:|\n'
    for key,t in timing.items():text+=f"| {key} | {t['price_joint']} | {t['strict_joint']} | {t['joint_with_at_least_one_past_extreme']} | {t['joint_boundary_without_past_extreme']} |\n"
    text+='\n| Règle | Centres des niveaux déjà visités H / L | Centres contactés après publication H / L | Zones déjà visitées H / L | Zones avant ET retouchées après H / L | Zones sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |\n|---|---:|---:|---:|---:|---:|\n'
    for key,t in timing.items():
        h=t['sides']['H'];l=t['sides']['L'];text+=f"| {key} | {h['level']['pre_observed']} / {l['level']['pre_observed']} | {h['level']['post_observed']} / {l['level']['post_observed']} | {h['zone']['pre_observed']} / {l['zone']['pre_observed']} | {h['zone']['pre_and_post']} / {l['zone']['pre_and_post']} | {h['zone']['pre_without_any_later_compatible_certified']} / {l['zone']['pre_without_any_later_compatible_certified']} |\n"
    text+='\nContacts compatibles avec les OHLC5min, pas preuve d’un trade au prix exact. Le post strict exclut la bougie de publication. Une zone peut toucher un extrême déjà connu sur son bord alors que son centre20points plus loin n’est jamais atteint. Les atomes ne transforment donc pas une reconnaissance en anticipation ou probabilité de retour. Absences certifiables seulement sur séances connues, sans contact compatible dans la frontière.\n\n## Conclusion et prochaine décision\n\n'
    text+='La forêt a été retenue sur2021–2023 avant lecture2024. Les deux méthodes obtiennent5/259captures conjointes de prix (1,93%) ; la forêt1/259anticipation stricte, l’uniforme2/259. Le contraste interne de prix est nul, IC95environ[-1,92;+1,95]pp. Le repère N04àminuit reste11/259captures complètes. Aucun gain démontré de cette représentation ; aucun50%ou filtre exploitable obtenu.\n\n'
    text+='L’audit reconstruit92fits et1978requêtes, avec poids identiques, erreur maximale de masse6,7e-16 et gap d’optimum sur la grille commune nul. Ce négatif ne provient pas d’un produit des marginales, de zéro lissé à tort ou d’un label courant dans les poids. Il reste limité à cette forêt, ces11variables, ce lissage et ces candidats : pas de rejet universel des lois jointes. Aucun nouveau réglage de bande, feuille, cadence ou candidat sous N07.\n\n'
    text+='Prochaine hypothèse à auditer : information de calendrier connue à publication, plutôt qu’un nouveau rendu des mêmes prix. Les variables déterministes et macro ont des antécédents au laboratoire market_math/v8 et052 ; dédupliquer précisément et prouver les vintages avant tout nouveau fit. Ne pas introduire silencieusement une annonce connue seulement après coup. Les limites de calendrier produit, réception réelle et périmètre d’intégrité du test final restent ouvertes. Les niveaux nouveaux et le joint complet n’héritent d’aucune confiance C01.\n'
    report.write_text(text,encoding='utf-8',newline='\n')
    resume=dict(status='N07 complete; selected midnight forest5/259 full-price captures;50pct not demonstrated',report='docs/NQ_N07_RESULTS.md',protocol='docs/NQ_N07_PROTOCOL.md',
        primary='full_Globex_price_joint_all_scheduled_sessions',choices={'00:00':choice},clock18_preserved_no_new18_variant=True,
        local_distinct_level_comparisons_cumulative=28,new_methods=2,pending_worker=False,designated_holdout_opened=False,R2_changed=False,production=False,
        next='Audit calendar-information hypothesis and lab antecedents with point-in-time availability; no N07 hyperparameter or candidate grid, no old C01 confidence reuse',
        reproduction=['rtk proxy python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02 research.kestrel.test_nq_n03 research.kestrel.test_nq_n04 research.kestrel.test_nq_calibration_c01 research.kestrel.test_nq_n05 research.kestrel.test_nq_n06 research.kestrel.test_nq_n07',
            'rtk proxy python -X utf8 -B -m research.kestrel.report_nq_n07','rtk proxy python -X utf8 -B -m research.kestrel.complete_nq_n07'],
        full_replay='Clean licensed checkout: nq_n07 prepare; select; freeze choice; evaluate; report_nq_n07; report_nq_n07_timing once; complete_nq_n07. Existing JSON outputs refuse overwrite.',
        preserve=['R2 and alerts','N01-N06 sources and negative archives','18h historical protocols','NQ2025+ designated holdout','production caps','parallel lab files'],
        limitations=['2017-2024 repeatedly reused development','70 uncertified calendar exceptions','actual receipt latency not measured','designated holdout access scope to audit','candidate optimization approximate and kernel masses uncalibrated'])
    p=OUT/'resume.json'
    if p.exists():assert json.loads(p.read_text())==resume
    else:core.save(p,resume)
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';t=p.read_bytes().decode('utf-8');h=json.loads(t)['NQ_fixed_extremes_current_handoff']
    h.update(status=resume['status'],protocol=resume['protocol'],report=resume['report'],resume='research/kestrel/nq_n07_20261126/resume.json',registry='research/kestrel/nq_n07_20261126/experiments.json',primary_comparisons=28,next_family=resume['next'])
    h['2024_selected_N07_midnight']=dict(method=choice,price_count=selected['joint']['count'],strict_count=selected['strict_joint']['count'],n=selected['sessions'])
    key='  "NQ_fixed_extremes_current_handoff": ';start=t.index(key)+len(key);end=t.index('  "selective_extremes_current_handoff"',start)
    p.write_bytes((t[:start]+json.dumps(h,indent=2,ensure_ascii=False).replace('\n','\n  ')+',\n'+t[end:]).encode('utf-8'))
    p=core.ROOT/'docs/REPRISE.md';t=p.read_bytes().decode('utf-8');start=t.index('Lot N0');end=t.index('**Direction prioritaire',start)
    new='Lot N07 terminé : [loi jointe àminuit](NQ_N07_RESULTS.md).\n28comparaisons locales, deux nouvelles méthodes00h ;18h historique conservé.\n2024réutilisé : uniforme5/259captures complètes (2strictes), forêt retenue\n5/259 (1stricte,4avec au moins un extrême déjà formé). Aucun gain ni50%établi.\nMasses non calibrées ; C01ne valide pas ces sorties ou le joint complet.\n38tests passent, R2/alertes intacts, test désigné2025+fermé, aucune production.\nReprise : `research/kestrel/nq_n07_20261126/resume.json`, aucun worker.\nPas de nouvelle grille N07 ; contexte de calendrier à auditer/dédupliquer.\n\n'
    p.write_bytes((t[:start]+new+t[end:]).encode('utf-8'));print(json.dumps(resume,indent=2))

if __name__=='__main__':main()
