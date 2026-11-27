"""Archive completed I02; no fit, prediction or modification of frozen producers."""
import json
from pathlib import Path
from . import nq_i02 as run
from . import nq_n01 as core


def main():
    run.verify()
    audit=json.loads((run.OUT/'independent_audit.json').read_text())
    assert audit['status'].startswith('PASS')
    feasibility=json.loads((run.OUT/'rejection_feasibility.json').read_text())
    expected=dict(H=60,L=26,joint=12,union=74,strict_H=21,strict_L=8,strict_joint=2,strict_union=27)
    for name in ['I02_deduplicated/wick','I01_all_horizons/wick']:
        actual=feasibility['results'][name]['with_current_distance20']['counts']
        assert all(actual[k]==v for k,v in expected.items())
    resume=dict(status='closed_negative_no_retuning',period=['2026-01-02','2026-08-06'],sessions=155,unknown_days=5,
        report='docs/NQ_I02_2026_RESULTS.md',closeout='docs/NQ_I02_CLOSEOUT.md',
        feasibility_report='docs/NQ_I02_REJECTION_FEASIBILITY_RESULTS.md',
        active_workers=[],source_build_session=29355,prepare_session=21473,audit_session=99334,feasibility_session=13938,
        max_signals_total=2,max_each_side=1,epsilon_points=20,cutoff_minutes_before_close=60,
        selected_threshold=.5,all_fits_before2026=True,year2026_status='authorized_reused_development',
        temporal=dict(joint=43,union=130,strict_joint=0,strict_union=10,signals=251),
        clock12=dict(joint=62,union=147,strict_joint=0,strict_union=13,signals=308),
        oracle_wick_near20=expected,oracle_is_not_a_prediction=True,
        fixed_variants_completed=49,I01_policies=3,I02_development_thresholds=3,I02_evaluated2026_policies=2,
        next_step='Diagnostic support of prefix record bars versus every closed 5m bar, before any new fit; no optimized delay.',
        proximity20_is_only_a_diagnostic_not_a_general_prediction_constraint=True,
        live_feed_certified=False,production=False,R2_changed=False,push='not_attempted_pending_direct_authorization')
    core.save(run.OUT/'resume.json',resume)
    core.save(run.OUT/'closeout.json',dict(resume_sha256=core.digest(run.OUT/'resume.json'),audit_sha256=core.digest(run.OUT/'independent_audit.json'),
        feasibility_sha256=core.digest(run.OUT/'rejection_feasibility.json'),close_script_sha256=core.digest(Path(__file__))))
    note='''# I02 clos : aucun progrès prédictif démontré

Sur les 155 séances du 2 janvier au 6 août 2026 (5 cibles inconnues comptées en échec), le modèle temporel émet 251 signaux immuables, contre 308 pour le témoin autonome de midi. Maximum : un HOD et un LOD par séance, ±20 points chacun.

| Politique | HOD | LOD | Deux extrêmes | Au moins un | Au moins un strictement futur |
|---|---:|---:|---:|---:|---:|
| I02 temporel | 85/155 | 88/155 | 43/155 (27,74 %) | 130/155 | 10/155 (6,45 %) |
| Témoin midi | 98/155 | 111/155 | 62/155 (40,00 %) | 147/155 | 13/155 (8,39 %) |

Le contraste apparié des doubles captures est −12,26 points de pourcentage, IC descriptif 95 % [−19,35 ; −5,66]. Pour l'union strictement future : −1,94 point, IC [−6,25 ; +2,67]. Zéro double anticipation stricte pour les deux politiques. Les captures complètes sont surtout des reconnaissances du passé : distance médiane entre cours à l'émission et niveau de 200,25 points pour I02, 189,125 pour midi. Pour les captures déjà passées, le retard médian est de 370–375 minutes contre 460–465 minutes. Aucun indicateur anticipatif utile n'est démontré par ces taux complets.

Le seuil 0,50 a été sélectionné parmi trois seuils sur 2021–2023 avant le calcul 2026. Tous les coefficients et calibrateurs sont figés avant 2026 ; aucune modification après scores. 2026 reste du développement autorisé réutilisé, pas un test indépendant. De meilleurs scores de calibration de persistance que la fréquence passée ne compensent pas l'échec de la politique de publication.

## Diagnostic de catalogue, utilisant le futur

Avec centre sur la mèche initiale, capture finale ±20 ET cours à confirmation à moins de 20 points du centre : existence oracle H=60, L=26, joint=12, union=74 sur 155. Anticipation stricte oracle : H=21, L=8, joint=2, union=27. Les résultats sont identiques pour le catalogue I02 dédoublonné (3 830 candidats proches) et tous les horizons I01 (4 182). H4 masqué par priorité H1 n'explique donc pas le plafond dans cette fenêtre.

Ce sont des plafonds rétrospectifs du catalogue, jamais des taux réalisables. La proximité ≤20 est un filtre diagnostique de reconnaissance accessible, pas une nouvelle contrainte générale : une projection encore devant le prix peut légitimement être plus distante. L'échec de ce catalogue ne prouve aucune impossibilité générale.

## Vérifications et reprise

Audit local PASS : 2 479 journées sources, 91 512 lignes de features reconstruites, 108 pools mensuels, 11 refits sélectionnés, écart des scores rejoués nul ; 559 émissions vérifiées avec empreintes et cap de deux. L'algorithme de fit est partagé avec les replays : ce n'est ni une implémentation mathématique entièrement indépendante ni une certification du fournisseur ou d'une réception live.

Prochaine étape : comparer, par un diagnostic de support déclaré avant calcul, les nouvelles barres de records du préfixe et l'extrême courant à chaque clôture 5 minutes. Aucun nouveau fit, aucune recherche du meilleur délai de confirmation sur 2026. Séparer reconnaissance rapide d'un record et anticipation d'un futur nouveau record. Les métriques historiques et le cap restent inchangés.

Les résultats, audits et protocoles sont archivés localement ; données, poids de modèles et journaux de prix restent privés. Aucun worker actif, aucune activation, R2 inchangé. Le push n'a pas été retenté après le refus automatique ; l'autorisation directe reste en attente.
'''
    with (core.ROOT/'docs/NQ_I02_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    p=core.ROOT/'docs/REPRISE.md'
    p.write_bytes(('## I02 clos : modèle inférieur au témoin midi\n\n[Clôture I02](NQ_I02_CLOSEOUT.md) : joint 43/155 contre 62 ; union strictement future 10/155 contre 13. Audit PASS, aucun worker actif. [Diagnostic oracle](NQ_I02_REJECTION_FEASIBILITY_RESULTS.md) : rejets proches, joint 12/155, pas une prévision. Pas de nouveau fit ni de retuning ; prochain diagnostic : records observables et toutes clôtures 5m. R2 intact, aucun push retenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';raw=p.read_bytes();s=raw.decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": '
    start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:])
    state.update(status='I02 closed negative versus noon; rejection oracle diagnostic completed; no new fit',report=resume['closeout'],resume='research/kestrel/nq_i02_2026/resume.json',protocol='docs/NQ_I02_EXECUTION_CLARIFICATIONS.md',next_family=resume['next_step'],I02=resume)
    replacement=json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')
    p.write_bytes((s[:start]+replacement+s[start+end:]).encode('utf-8'))
    print('I02 closed locally; no fit or push',flush=True)


if __name__=='__main__':main()
