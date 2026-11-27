"""N05 conclusion, temporal utility tables and precise handoff."""
import json
from . import nq_n01 as core
from .nq_n05 import OUT

def main():
    ev=json.loads((OUT/'evaluation.json').read_text())['results'];s=json.loads((OUT/'selection.json').read_text())['choices']
    timing=json.loads((OUT/'timing_audit.json').read_text())['results'];contrasts=json.loads((OUT/'paired_contrasts.json').read_text())
    values={c:ev[c+'/'+s[c]] for c in s}
    report=core.ROOT/'docs/NQ_N05_RESULTS.md';text=report.read_text();marker='\n## Utilité temporelle et fidélité à la cible\n';text=text.split(marker)[0]+marker+'\n'
    text+='[Clarification des métriques](NQ_METRIC_CLARIFICATION_2026-11-26.md) : N01–N04 ont sélectionné sur strict_joint, contrainte temporelle supplémentaire au cahier des charges. Leurs choix restent figés. N05 a gelé le prix complet comme primaire avant ses scores ; aucune re-sélection des lots antérieurs.\n\n'
    text+='| Heure / règle | Prix conjoints | Deux premières occurrences futures | Au moins un extrême déjà formé | Frontière sans extrême passé |\n|---|---:|---:|---:|---:|\n'
    for key,t in timing.items():text+=f"| {key} | {t['price_joint']} | {t['strict_joint']} | {t['joint_with_at_least_one_past_extreme']} | {t['joint_boundary_without_past_extreme']} |\n"
    text+='\nCes trois catégories temporelles décomposent exactement les succès de prix. Un extrême déjà formé n’est pas une anticipation de son prix. Les contacts ci-dessous concernent les niveaux diagnostiques disponibles, même si la prévision est en abstention.\n\n'
    text+='| Heure / règle / côté | Niveau compatible avant publication | Avant ET retouche stricte après | Avant, sans retouche stricte observée | Dont aucune compatibilité ultérieure, frontière comprise, séance certifiable | Zone avant ET après |\n|---|---:|---:|---:|---:|---:|\n'
    for key,t in timing.items():
        for side,m in t['sides'].items():
            a=m['level'];z=m['zone'];text+=f"| {key}/{side} | {a['pre_observed']} | {a['pre_and_post']} | {a['pre_without_post']} | {a['pre_without_any_later_compatible_certified']} | {z['pre_and_post']} |\n"
    text+='\n| Heure / règle | Zones déjà visitées H / L | Dont retouchées strictement après H / L | Sans compatibilité ultérieure, frontière comprise, séance certifiable H / L |\n|---|---:|---:|---:|\n'
    for key,t in timing.items():
        h=t['sides']['H']['zone'];l=t['sides']['L']['zone'];text+=f"| {key} | {h['pre_observed']} / {l['pre_observed']} | {h['pre_and_post']} / {l['pre_and_post']} | {h['pre_without_any_later_compatible_certified']} / {l['pre_without_any_later_compatible_certified']} |\n"
    text+='\nOHLC5min compatibles seulement, pas de preuve de transaction au prix exact. La retouche stricte exclut la bougie de publication ; les cas dont seule cette bougie est compatible restent ambigus, détaillés dans timing_audit.json. Une absence de retouche n’est certifiée ici que sur une séance à cible connue et sans compatibilité dans la frontière. Les absences de contact sur données incomplètes ne deviennent pas des preuves de non-retour.\n\n'
    text+='## Conclusion du contraste gelé\n\n'
    for clock in ['18:00','00:00']:
        d=contrasts[clock+'/conditional_minus_N04'];p=d['price'];e=d['energy'];lo,hi=p['ci95']
        text+=f"- {clock} : nouvelle dispersion moins N04 = {p['delta_count']:+d}capture(s) de prix/259, {p['delta_rate']*100:+.2f}pp, IC95[{lo*100:+.2f};{hi*100:+.2f}] ; delta energy{e['mean_delta']:+.6f}. Choix pré2024 : {s[clock]}.\n"
    text+='\nLe résultat favorable de18/259 àminuit est celui d’une variante NON retenue sur2021–2023 ; il ne remplace pas après coup le contrôle choisi. Son IC apparié de prix face à N04 touche zéro. À18h, la règle retenue perd6cas (IC descriptif entièrement négatif). Les energy scores moyens sont légèrement moins bons aux deux horaires, avec incertitude comprenant zéro. Aucune garde d’échelle0,05/2 n’est activée en2024 ; la dispersion est active pour toutes les prévisions émises (259à18h,258àminuit). Le seul mode identité2024 àminuit correspond à l’abstention héritée de N04, pas à une séance exclue. Le diagnostic d’hétéroscédasticité ne démontre donc pas une amélioration exploitable de cette transformation.\n\nLa cible50% conjointe complète n’est pas démontrée. Aucune masse de scénarios ou score C01 n’est promu en confiance live ; la calibration ancienne ne valide pas de nouveaux niveaux N05. Famille close sans retune, aucun indicateur activé.\n'
    report.write_text(text,encoding='utf-8',newline='\n')
    resume=dict(status='N05 completed; full-price joint50pct not demonstrated; no live worker',report='docs/NQ_N05_RESULTS.md',
        protocol='docs/NQ_N05_PROTOCOL.md',metric_clarification='docs/NQ_METRIC_CLARIFICATION_2026-11-26.md',primary='full_Globex_price_joint_all_scheduled_sessions',
        choices=s,new_distinct_level_comparisons=2,control_replays=2,local_distinct_level_comparisons_cumulative=24,
        pending_worker=False,designated_holdout_opened=False,R2_changed=False,production=False,
        next='Audit duplication of multi-closed-session information (D5/D20, prior range/D20, sums of within-contract close-open5/20 overD20), then preregister a small separate N06 family; no N05 retuning',
        reproduction=['rtk proxy python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02 research.kestrel.test_nq_n03 research.kestrel.test_nq_n04 research.kestrel.test_nq_calibration_c01 research.kestrel.test_nq_n05',
            'rtk proxy python -X utf8 -B -m research.kestrel.report_nq_n05',
            'rtk proxy python -X utf8 -B -m research.kestrel.complete_nq_n05'],
        full_replay='Clean licensed checkout: N04/C01 archives unchanged; nq_n05_diagnostic; nq_n05 prepare; select; freeze; evaluate; report_nq_n05; report_nq_n05_timing once; complete_nq_n05. Existing generated JSON files refuse overwrite.',
        limitations=['2017-2024 repeatedly reused development','partially certified calendar','actual receipt latency unknown','first_event not first-trade timestamp','designated holdout prior-access scope remains to audit'],
        preserve=['N01-N04 historical strict selections','R2 and alerts','NQ2025+ designated holdout','production caps','all negative results','parallel lab files'])
    p=OUT/'resume.json'
    if p.exists():assert json.loads(p.read_text())==resume
    else:core.save(p,resume)
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';t=p.read_bytes().decode('utf-8');state=json.loads(t);h=state['NQ_fixed_extremes_current_handoff']
    h.update(status=resume['status'],protocol=resume['protocol'],report=resume['report'],resume='research/kestrel/nq_n05_20261126/resume.json',registry='research/kestrel/nq_n05_20261126/experiments.json',
        primary_comparisons=24,primary_metric=resume['primary'],metric_clarification=resume['metric_clarification'],next_family=resume['next'])
    h['2024_selected_N05']={c:dict(method=s[c],price_count=m['joint']['count'],strict_count=m['strict_joint']['count'],n=m['sessions']) for c,m in values.items()}
    key='  "NQ_fixed_extremes_current_handoff": ';start=t.index(key)+len(key);end=t.index('  "selective_extremes_current_handoff"',start)
    p.write_bytes((t[:start]+json.dumps(h,indent=2,ensure_ascii=False).replace('\n','\n  ')+',\n'+t[end:]).encode('utf-8'))
    p=core.ROOT/'docs/REPRISE.md';t=p.read_bytes().decode('utf-8');start=t.index('Lot N0');end=t.index('**Direction prioritaire',start)
    a=values['18:00'];b=values['00:00'];new=f"Lot N05 terminé : [résultats dispersion et retouches](NQ_N05_RESULTS.md).\nPrimaire corrigé : [prix Globex complets](NQ_METRIC_CLARIFICATION_2026-11-26.md),\nanticipation stricte distincte. N01–N04 restent figés sur leur ancien critère.\n24comparaisons locales distinctes ; deux replays N04 non ajoutés au compte.\n2024 réutilisé, choix18h : {a['joint']['count']}/259captures conjointes de prix,\n{a['strict_joint']['count']}anticipations ; minuit : {b['joint']['count']}captures, {b['strict_joint']['count']}anticipations/259.\nAucune confiance live démontrée ni production ; test désigné2025+ fermé, R2 intact.\nReprise : `research/kestrel/nq_n05_20261126/resume.json`, aucun worker.\nSuite : information sur plusieurs séances clôturées à auditer avant N06.\n\n"
    p.write_bytes((t[:start]+new+t[end:]).encode('utf-8'));print(json.dumps(resume,indent=2))

if __name__=='__main__':main()
