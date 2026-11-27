"""Close N18 after its independent audit; no new prediction or parameter search."""
import json
import numpy as np
from . import nq_n01 as core
from . import nq_n18 as run
from .nq_q01_cases import cases


def main():
    run.verify();audit=json.loads((run.OUT/'independent_audit.json').read_text())
    assert audit['all_grid_maxima_and_fallbacks_verified']
    ev=json.loads((run.OUT/'evaluation.json').read_text());selection=json.loads((run.OUT/'selection.json').read_text())
    assert ev['selection_sha256']==core.digest(run.OUT/'selection.json')
    assert selection['freeze_sha256']==core.digest(run.OUT/'freeze.json')
    cc={c['day']:c for c in cases() if c['clock']=='00:00'}
    rows=[r for name in ['development.json','evaluation_private.json'] for r in json.loads((run.PRIVATE/name).read_text())]
    errors={}
    for cohort in ['initial','validation','evaluation']:
        errors[cohort]={}
        for method in run.METHODS:
            rr=[r for r in rows if r['cohort']==cohort and r['method']==method and r['forecast'] and r['target_known']]
            e=np.array([np.array(r['levels'])-cc[r['day']]['target'] for r in rr])
            e=np.column_stack([e,e.mean(axis=1),e[:,0]-e[:,1]])
            errors[cohort][method]={s:dict(n=len(rr),signed_mean=float(e[:,j].mean()),MAE=float(abs(e[:,j]).mean())) for j,s in enumerate(['H','L','C','R'])}
    core.save(run.OUT/'signed_errors.json',errors)
    with (core.ROOT/'docs/NQ_N18_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Verdict et audit\n\nAucun gain démontré. Le contrôleN14 a été retenu en validation et reste retenu ; ne pas assembler après coup les meilleurs côtés. En2024unionfuture63/259=24,32%pour les deux nouvelles branches contre78/259=30,12%N14. L’entraînement future-label améliore le côtéHfutur par rapport àfull-label mais dégradeL ; sa somme future69contre68ne constitue pas un progrès robuste et reste sous82N14. La somme est un nombre de côtés, pas une probabilité.\n\n')
        f.write('La grille représente les deux extrêmes à±20sur247/247séances2024àcibleconnue (247/259au total), mais ce constat utilise les vérités futures et ne sélectionne pas les bons candidats. Le support ne manque donc pas les vrais prix sur ces journées ; cela ne démontre ni information suffisante ni impossibilité universelle. Pas de grille étendue ni de changement de paramètres après les scores.\n\n')
        f.write(f"Audit :96pools mensuels et poids/labels de journées vérifiés,4130décisions et replis,88mois prêts/352modèles binaires de recherche. Reproduction indépendante de{audit['independent_binary_refits']}modèles sur{len(audit['independent_refit_months'])}mois (premier mois prêt de chaque année),écart maximal des scores{audit['max_probability_difference']:.3g}. RéférenceN14exacte,contacts futurs et premières occurrences séparés. Source locale commune, pas certification fournisseur ni preuve d’indépendance confirmatoire.\n\n")
        f.write('Erreurs signées/absoluesH/L/C/R par cohorte dans signed_errors.json ; effectifs connus explicités. Contacts2024 :\n\n')
        for m,v in ev['results'].items():
            f.write(f"{m} : niveaux futurs H/L{v['H']['future_level_contacts']}/{v['L']['future_level_contacts']},zones{v['H']['future_zone_contacts']}/{v['L']['future_zone_contacts']}. Ce sont des contacts, pas des captures d’extrême.\n\n")
        f.write('Les6tests synthétiques N18 et21tests ciblés du lot passent. Les5écarts indépendants historiquesR15 restent documentés ; pas de refonteR2.47évaluations de niveaux exécutées. Aucun2025/2026relu ici,aucune activation,aucun seuil de confiance. Les sept coefficientsSTDV de John restent en attente de sa convention ;C04ne les invalide pas.\n\nProchaine décision scientifique : fermer ce contraste de label sans retuning. Le changement de cible seul n’améliore pas les prix. Une autre expérience devra isoler une information ou une représentation distincte, avec protocole préalable ; aucun nouveau fit automatique ou retest2026 n’est préparé par cette clôture.\n')
    resume=dict(status='N18 closed negative; N14 retained on validation',report='docs/NQ_N18_RESULTS.md',
                protocol='docs/NQ_N18_EXECUTION_CLARIFICATIONS.md',audit='research/kestrel/nq_n18_20261126/independent_audit.json',
                prepare_session=35868,prepare_exit=0,audit_session=29208,audit_exit=0,active_workers=[],
                scheduled_sessions=2065,cumulative_level_evaluations=47,choice=ev['choice'],
                evaluation_future_union={'N14':78,'full_label':63,'future_label':63,'n':259},
                no2025plus_read=True,R2_unchanged=True,tests='21 targeted PASS, including6N18; existing5R15 independent discrepancies unchanged',
                next='Close label contrast without retuning. Any next distinct hypothesis needs bounded protocol. User STDV convention still pending.',
                push='not retried after auto-review denial; direct user reply pending')
    core.save(run.OUT/'resume.json',resume)
    rp=core.ROOT/'docs/REPRISE.md'
    note=('## Dernier lot : N18 clos, contrôle N14 conservé\n\n'
          '[Rapport N18](NQ_N18_RESULTS.md) : full/future-label unionfuture63/259contre78N14. '
          '47évaluations locales ;96pools audités et32refits indépendants,aucun workeractif. '
          'C03associationdescriptive,C04sansgain,PDFpartiellementutiles ;STDV utilisateur toujours en attente. '
          'Pas de nouveau2025/2026,aucunR2modifié,aucunpushretenté ;autorisationdirecteencoreattendue.\n\n')
    rp.write_bytes(note.encode('utf-8')+rp.read_bytes())
    sp=core.ROOT/'docs/recovery/PROJECT_STATE.json';txt=sp.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": '
    start=txt.index(marker)+len(marker);obj,n=json.JSONDecoder().raw_decode(txt[start:])
    obj.update(status=resume['status'],report=resume['report'],protocol=resume['protocol'],resume='research/kestrel/nq_n18_20261126/resume.json',
               primary_comparisons=47,N18=resume,next_family=resume['next'],
               next_protocol_only_review={'STDV_user':'await convention; no automatic new fit'})
    replacement=json.dumps(obj,ensure_ascii=False,indent=2).replace('\n','\n  ')
    sp.write_bytes((txt[:start]+replacement+txt[start+n:]).encode('utf-8'))
    print('N18 closed47evaluations, no new fit or score')


if __name__=='__main__':main()
