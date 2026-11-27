"""Close the bounded C04 experiment; summarize support without a new model."""
from collections import Counter
import json
from . import nq_n01 as core
from . import nq_c04 as run


def main():
    run.verify()
    audit=json.loads((run.OUT/'independent_audit.json').read_text())
    assert audit['all_pivots_and_selected_levels_reconstructed']
    archives=json.loads((run.PRIVATE/'archive.json').read_text());support={}
    for cohort in ['initial','validation','evaluation']:
        rr=[r for r in archives if core.cohort(r['day'])==cohort]
        support[cohort]=dict(sessions=len(rr),leg_counts=dict(Counter(len(r['legs']) for r in rr)),
            methods={m:dict(cluster_counts=dict(Counter(len(r['decisions'][m]['clusters']) for r in rr)),
                           selected_side_counts=dict(Counter(sum(s is not None for s in r['decisions'][m]['selected']) for r in rr)),
                           reasons=dict(Counter(r['decisions'][m]['reason'] for r in rr))) for m in ['projection','placebo']})
    core.save(run.OUT/'support_summary.json',support)
    resume=dict(status='C04 closed; no improvement over N14 in reused2024',report='docs/NQ_C04_RESULTS.md',
                audit='research/kestrel/nq_c04_20261126/independent_audit.json',sessions=2065,
                cumulative_level_evaluations=45,new_models_fit=0,active_workers=[],prepare_session=56695,prepare_exit=0,audit_session=38006,audit_exit=0,
                selected_on_validation='projection,270future sides vs269baseline and252placebo; very small advantage',
                evaluation_future_union={'projection':76,'N14':78,'placebo':64,'n':259},
                paired_N14_future_union_delta_pp=-0.7722007722007722,
                next='No coefficient grid or2026retest. Await user STDV convention; any distinct next experiment requires a new bounded protocol.',
                N18='paused, no real fit or score',R2_unchanged=True,no2025plus_read=True,
                tests='21 targeted tests PASS; five historical independent R15 discrepancies persist',
                push='pending direct user authorization after auto-review denial; no retry')
    core.save(run.OUT/'resume.json',resume)
    path=core.ROOT/'docs/NQ_C04_RESULTS.md'
    with path.open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Clôture et portée\n\nAucun gain contreN14 :76/259=29,34%unionfuture contre78/259=30,12%; joint8/259=3,09%contre9/259=3,47%. Les IC des contrastes contreN14 incluent zéro. Le choix projection était gelé sur270contre269côtés futurs en validation ; cette avance infime ne devient pas une preuve. Ne pas promouvoir la règle ni optimiser un coefficient après ces résultats.\n\n')
        f.write('Audit indépendant en mode batch :2065préfixes/pivots,4130décisions et6195lignes de niveaux, contrôleN14 exact, flags de captures et de temporalité reconstruits depuis les cibles communes. Ce n’est pas une certification indépendante du fournisseur. Empreintes du gel vérifiées inchangées. Support détaillé par cohorte dans support_summary.json ;2024projection147jours avec un côté sélectionné,112sans, jamais deux ; placebo171/88. Les jours de repli restent dans tous les taux.\n\n')
        f.write('21tests ciblés PASS ; contrôle projet reproductible, banc exactR15 toujours5écarts historiques. Aucun2025/2026relu, aucune activationR2, aucune modification des zones±20points.45évaluations locales de niveaux exécutées ;N18ne compte pas car sans fit/score. Aucun workeractif. GitHub non retenté après refus automatique.\n')
    rp=core.ROOT/'docs/REPRISE.md'
    note=('## Dernier lot : C04 clos sans amélioration contre N14\n\n'
          '[Rapport C04](NQ_C04_RESULTS.md) : projection−3,5causale fixe00,unionfuture76/259contre78N14 ;aucun gain robuste. '
          '45évaluations locales,21tests PASS,audit terminé,aucun workeractif. Pas de grille ni de retest2026. '
          'C03reste descriptif ;PDFpartiellementutiles ;STDV utilisateur nonconfirmée ;N18sansfit. '
          'Push en attente de réponse directe après refus automatique,aucun nouvel essai.\n\n')
    rp.write_bytes(note.encode('utf-8')+rp.read_bytes())
    sp=core.ROOT/'docs/recovery/PROJECT_STATE.json';txt=sp.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": '
    start=txt.index(marker)+len(marker);obj,n=json.JSONDecoder().raw_decode(txt[start:])
    obj.update(status=resume['status'],report=resume['report'],protocol=str(run.PROTOCOL.relative_to(core.ROOT)).replace('\\','/'),resume='research/kestrel/nq_c04_20261126/resume.json',
               primary_comparisons=45,next_family=resume['next'],C04=resume,
               next_protocol_only_review={'N18':'paused without fit','STDV_user':'convention still pending; own C04 rule closed'})
    replacement=json.dumps(obj,ensure_ascii=False,indent=2).replace('\n','\n  ')
    sp.write_bytes((txt[:start]+replacement+txt[start+n:]).encode('utf-8'))
    print('C04 closed, frozen fingerprints verified;45evaluations; no next fit')


if __name__=='__main__':main()
