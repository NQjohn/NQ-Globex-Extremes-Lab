"""N08 final interpretation, duplication disclosure and precise continuation."""
import json
from . import nq_n01 as core
from .nq_n08 import OUT

def main():
    ev=json.loads((OUT/'evaluation.json').read_text())['results'];sel=json.loads((OUT/'selection.json').read_text())['choices'];timing=json.loads((OUT/'timing_audit.json').read_text())['results'];contrasts=json.loads((OUT/'paired_contrasts.json').read_text());audit=json.loads((OUT/'verification.json').read_text())['audit']
    report=core.ROOT/'docs/NQ_N08_RESULTS.md';t=report.read_text();marker='\n## Temporalité et retouches\n';t=t.split(marker)[0]+marker+'\n'
    t+='| Heure / branche | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans passé |\n|---|---:|---:|---:|---:|\n'
    for key,m in timing.items():t+=f"| {key} | {m['price_joint']} | {m['strict_joint']} | {m['joint_with_at_least_one_past_extreme']} | {m['joint_boundary_without_past_extreme']} |\n"
    t+='\n| Heure / branche | Centres déjà visités H / L | Centres contactés après H / L | Zones déjà visitées H / L | Zones avant ET après H / L | Zones sans compatibilité ultérieure, frontière incluse, séance certifiable H / L |\n|---|---:|---:|---:|---:|---:|\n'
    for key,m in timing.items():
        h=m['sides']['H'];l=m['sides']['L'];t+=f"| {key} | {h['level']['pre_observed']} / {l['level']['pre_observed']} | {h['level']['post_observed']} / {l['level']['post_observed']} | {h['zone']['pre_observed']} / {l['zone']['pre_observed']} | {h['zone']['pre_and_post']} / {l['zone']['pre_and_post']} | {h['zone']['pre_without_any_later_compatible_certified']} / {l['zone']['pre_without_any_later_compatible_certified']} |\n"
    t+='\nContacts compatibles avec les OHLC5min, pas preuve de trade au centre exact. Le post strict exclut la bougie de publication ; les cas frontières restent isolés. Une capture de prix déjà formé n’est pas une anticipation ; une absence sur des données incomplètes n’est pas une preuve de non-retour. Ces métriques ne sélectionnent aucun sous-groupe après coup.\n\n## Décision du lot\n\n'
    for clock in ['18:00','00:00']:
        d=contrasts[clock+'/weekday_minus_blank']['price'];lo,hi=d['ci95'];m=ev[clock+'/'+sel[clock]]
        t+=f"- {clock} : contraste principal weekday−blank = {d['delta_count']:+d}cas/259 ({d['delta_rate']*100:+.2f}pp), IC95[{lo*100:+.2f};{hi*100:+.2f}]. Choix gelé{sel[clock]} : {m['joint']['count']}captures complètes et{m['strict_joint']['count']}anticipations strictes/259.\n"
    for clock,d in audit['blank_control_duplicates'].items():
        t+=f"- Contrôle de dimension {clock} : raw_exact={d['raw_numeric_exact']}, paires publiées changées={d['publication_pairs_changed']}."
        t+=' Duplication observée, pas de confirmation indépendante.\n' if d['observed_publication_duplicate'] else ' Des différences de dimension/ties existent ; seul weekday−blank isole l’information ajoutée.\n'
    t+='\nLes32évaluations préannoncées sont conservées dans le registre, y compris d’éventuelles duplications. Aucun choix n’est remplacé après lecture2024. Ni une petite hausse ni un intervalle descriptif favorable sur du développement réutilisé ne démontrent une stabilité ou une probabilité live de50%. Aucun autre encodage, facteur calendaire, filtre de confiance ou nouvel horaire n’est testé sous N08.\n\n'
    t+='## Prochaine hypothèse distincte à auditer\n\n'
    for clock in ['18:00','00:00']:
        g=ev[clock+'/weekday13']['geometry'];t+=f"- Erreurs de weekday13 à{clock}, médianes : C={g['C_median']:.2f}points, R={g['R_median']:.2f}points (n={g['n']}).\n"
    t+='\nL’identité de succès exige |erreurC|+|erreurR|/2<=20. Avant tout score N09, départager deux informations candidates par un diagnostic borné sur erreurs préquentielles N04 initiales/validation : semivariances des variations de clôtures connues et âges des high/low OBSERVÉS du préfixe00h. Les secondes doivent être recalculées depuis available_at de la dernière barre clôturée atteignant le préfixe ; jamais depuis c[first], qui concerne les extrêmes finaux. Les path_up/down_rv et path_age_high/low du laboratoire v8 sont des antécédents, pas une nouveauté universelle. Ne retenir qu’une famille après ce diagnostic, sans consulter2024 pour la départager ni la combiner rétrospectivement avec weekday. Aucun gain n’est présumé. Aucun réglage supplémentaire N08, aucune confiance C01 transplantée, test final fermé et aucune production.\n'
    report.write_text(t,encoding='utf-8',newline='\n')
    selected={c:ev[c+'/'+sel[c]] for c in sel}
    resume=dict(status='N08 completed;32preannounced level evaluations;50pct not demonstrated',report='docs/NQ_N08_RESULTS.md',protocol='docs/NQ_N08_PROTOCOL.md',primary='full_Globex_price_joint_all_scheduled_sessions',
        choices=sel,cumulative_preannounced_level_evaluations=32,new_evaluations=4,control_replays=2,duplicate_diagnostics=audit['blank_control_duplicates'],
        pending_worker=False,designated_holdout_opened=False,R2_changed=False,production=False,
        next='Bounded prequential-error diagnostic initial/validation only: semivariances versus observed-prefix extreme ages; reconstruct from available bars, poison future labels/bars, choose one before N09 fit; reuse frozen blank13 if identical',
        reproduction=['rtk proxy python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02 research.kestrel.test_nq_n03 research.kestrel.test_nq_n04 research.kestrel.test_nq_calibration_c01 research.kestrel.test_nq_n05 research.kestrel.test_nq_n06 research.kestrel.test_nq_n07 research.kestrel.test_nq_n08',
            'rtk proxy python -X utf8 -B -m research.kestrel.report_nq_n08','rtk proxy python -X utf8 -B -m research.kestrel.complete_nq_n08'],
        full_replay='Clean licensed checkout with original N04/C01 archives: nq_n08 prepare; select; freeze choice; evaluate; report_nq_n08; report_nq_n08_timing once; complete_nq_n08. Existing JSON refuses overwrite.',
        preserve=['R2 and alerts','N01-N07 source modules and archives','NQ2025+ designated holdout','production caps','parallel lab files','all negative/duplicate attempts'],
        limitations=['2017-2024 repeatedly reused development','70 uncertified calendar exceptions','receipt latency not measured','first_event not first-trade proof','designated holdout prior-access scope to audit'])
    p=OUT/'resume.json'
    if p.exists():assert json.loads(p.read_text())==resume
    else:core.save(p,resume)
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';t=p.read_bytes().decode('utf-8');h=json.loads(t)['NQ_fixed_extremes_current_handoff']
    h.update(status=resume['status'],protocol=resume['protocol'],report=resume['report'],resume='research/kestrel/nq_n08_20261126/resume.json',registry='research/kestrel/nq_n08_20261126/experiments.json',primary_comparisons=32,
        comparison_count_rule='Preannounced evaluations, duplicates disclosed, not independent confirmations',next_family=resume['next'])
    h['2024_selected_N08']={c:dict(method=sel[c],price_count=m['joint']['count'],strict_count=m['strict_joint']['count'],n=m['sessions']) for c,m in selected.items()}
    key='  "NQ_fixed_extremes_current_handoff": ';start=t.index(key)+len(key);end=t.index('  "selective_extremes_current_handoff"',start)
    p.write_bytes((t[:start]+json.dumps(h,indent=2,ensure_ascii=False).replace('\n','\n  ')+',\n'+t[end:]).encode('utf-8'))
    p=core.ROOT/'docs/REPRISE.md';t=p.read_bytes().decode('utf-8');start=t.index('Lot N0');end=t.index('**Direction prioritaire',start);a=selected['18:00'];b=selected['00:00']
    new=f"Lot N08 terminé : [weekday et contrôle blank13](NQ_N08_RESULTS.md).\n32évaluations préannoncées, duplications signalées, pas d’études indépendantes.\nPrix Globex complets primaires, strict/retouches distincts ;2024réutilisé.\nChoix18h : {sel['18:00']}, {a['joint']['count']}/259captures, {a['strict_joint']['count']}strictes ;\nminuit : {sel['00:00']}, {b['joint']['count']}captures, {b['strict_joint']['count']}strictes/259.\n42tests passent ; aucune confiance live/production, R2/alertes intacts, test désigné2025+fermé.\nReprise : `research/kestrel/nq_n08_20261126/resume.json`, aucun worker.\nAvant N09 : départager semivariances et âges du préfixe par diagnostic causal borné.\n\n"
    p.write_bytes((t[:start]+new+t[end:]).encode('utf-8'));print(json.dumps(resume,indent=2))

if __name__=='__main__':main()
