"""Archive I04 and the independently scoped GitHub dependency incident."""
import json
from . import nq_n01 as core
from . import nq_i04_build as build


def main():
    r=json.loads((build.OUT/'results.json').read_text());a=json.loads((build.OUT/'independent_count_audit.json').read_text());assert a['status'].startswith('PASS')
    note='''# I04 clos : support minute plus couvrant, pas de modèle

155 mêmes séances 2026, cinq cibles inconnues en échec. L'oracle choisit les bons événements grâce au futur ; les nombres ci-dessous ne sont jamais des performances réalisables à deux signaux.

| Support, proximité ≤20 | Joint complet | Union complète | Joint futur, horloge cible 5m commune | Union future, même horloge 5m |
|---|---:|---:|---:|---:|
| Records à 5m (I03) | 58/155 | 133/155 | 18/155 | 84/155 |
| Records à 1m | 94/155 | 139/155 | 34/155 | 115/155 |
| Tous closes à 5m (I03) | 67/155 | 138/155 | 24/155 | 89/155 |
| Tous closes à 1m | 102/155 | 140/155 | 45/155 | 118/155 |

Sans proximité, records et tous closes minute donnent joint 123/155, union 146/155, joint futur 48/155, union future 119/155 avec l'horloge commune 5m. Le recul du joint complet par rapport à 127/155 à 5m provient notamment de l'observabilité plus exigeante : neuf préfixes minute rompus contre cinq à 5m. Une minute sans imprimé n'est pas automatiquement une perte fournisseur ; elle n'a pas été inventée ou interpolée.

146 séances disposent d'une grille minute entière complète, d'extrema identiques aux cibles 5m et de premières occurrences compatibles après floor5min. Sur ces seules journées certifiables, en gardant le dénominateur 155 et les autres en échec : records proches joint strict minute 46/155, union stricte 123/155 ; tous closes proches joint strict 59/155, union stricte 124/155. Ces scores utilisent une précision temporelle différente : ils ne constituent pas le contraste principal à I03.

Source : 102 rowgroups sur 1 541, 8 652 792 lignes lues, 8 108 278 secondes sélectionnées, 212 223 minutes privées. Contrat et blocs actifs existants inchangés. Parité OHLC et volume exacte sur 42 447 barres 5m. Ordre global vérifié ; quatre frontières de rowgroups partagent un timestamp mais zéro clé seconde/contrat/symbole dupliquée. Disponibilité supposée à fin de minute, pas réception certifiée.

Deux tests synthétiques PASS. Audit vectorisé séparé du générateur/compteur : toutes les captures des deux horloges, 11 240 candidats de record et 396 368 candidats tous closes reproduits ; proximité : 10 528 et 51 777. Source et labels 5m restent communs, pas certification indépendante du fournisseur. Aucun fit, aucune politique nouvelle, aucun réglage d'heure ou timeframe.

L'étape suivante proposée est I05 : un véritable premier franchissement séquentiel sur ces candidats encore proches, entraîné/calibré avant 2026, témoins premier admissible et midi. Le catalogue plus couvrant justifie cet essai borné, sans garantir qu'un modèle saura sélectionner les bons moments. I02 reste négatif et ses seuils inchangés. Aucun worker actif à la clôture, aucune production, R2 inchangé, aucun push des résultats Kestrel.
'''
    with (core.ROOT/'docs/NQ_I04_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    core.save(build.OUT/'resume.json',dict(status='closed_diagnostic_no_model',sessions=155,active_workers=[],report='docs/NQ_I04_CLOSEOUT.md',next_proposal='docs/NQ_I05_MINUTE_SELECTION_PROPOSAL.md',new_fits=0,new_policies=0,source_audit='PASS',count_audit='PASS',R2_changed=False,push_not_attempted=True))
    p=core.ROOT/'docs/GITHUB_CI_REQUESTS_FIX_2026-11-26.md'
    with p.open('a',encoding='utf-8',newline='\n') as f:f.write('\nRésultat définitif : exécution GitHub 45895550236 SUCCESS sur commit 9c0f4ded825e155263ead2944fbec854f1f01b5a. Copie locale LF du code exact : 1 926 tests PASS en 167,88 secondes. Cause de la série de mails corrigée, aucune notification désactivée.\n')
    core.save(build.OUT/'github_incident_resolution.json',dict(repo='NQjohn/NQ-Globex-Extremes-Lab',cause='requests missing from research dependency declaration',previous_failed_run=45894766558,fix_commit='9c0f4ded825e155263ead2944fbec854f1f01b5a',run=45895550236,conclusion='success',local_lf_tests_passed=1926,notifications_or_workflows_disabled=False,local_rootlab_worktree_modified=False,private_data_or_model_uploaded=False))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I04 clos ; incident GitHub corrigé\n\n[Clôture I04](NQ_I04_CLOSEOUT.md) : support oracle minute proche joint records 94/155, tous closes 102/155 ; pas des prévisions. Deux horloges séparées, 146 premières occurrences minute certifiables, audit PASS. [I05 proposition](NQ_I05_MINUTE_SELECTION_PROPOSAL.md), aucun fit. [Incident GitHub](GITHUB_CI_REQUESTS_FIX_2026-11-26.md) : requests ajouté sur rootlab distant 9c0f4ded, Actions SUCCESS, 1926 tests locaux LF PASS. Rootlab local non modifié et doit intégrer ce commit distant avant prochain push. Kestrel résultats toujours sans push, R2 intact.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I04 minute support diagnostic closed; no learned minute policy yet; GitHub dependency incident fixed remotely',report='docs/NQ_I04_CLOSEOUT.md',resume='research/kestrel/nq_i04_support_2026/resume.json',next_family='I05 bounded sequential minute selection proposal, historical extraction before fit; not executed')
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode('utf-8'))
    print('I04 and GitHub incident archived locally; no predictive fit or Kestrel push')


if __name__=='__main__':main()
