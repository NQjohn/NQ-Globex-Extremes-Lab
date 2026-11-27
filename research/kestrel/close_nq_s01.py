"""Close one bounded sparse experiment and record the revised mission."""
import json
import math
from . import nq_s01 as run
from . import nq_n01 as core


def wilson(k,n):
    if not n:return None
    z=1.959963984540054;p=k/n;den=1+z*z/n;middle=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [middle-half,middle+half]


def main():
    run.verify();e=json.loads((run.OUT/'evaluation.json').read_text());a=json.loads((run.OUT/'independent_audit.json').read_text());assert not e['gate_passed'] and a['status'].startswith('PASS')
    ci={m:wilson(r['counts']['point_fixed']['correct'],r['signals']) for m,r in e['results'].items()};core.save(run.OUT/'descriptive_precision_intervals.json',dict(method='Wilson95_descriptive_signals_not_independent_prospective_proof',intervals=ci))
    note='''# Reprise S01 : premier essai clos, non fiable

Nouveau mandat du 27 novembre : quelques extrêmes fiables par semaine avec abstention, maximum deux signaux par Globex, prix courant immuable. Les anciens I01–I09 ne sont pas réévalués sous les nouvelles tolérances. S01 est un premier essai sans fit, dont les définitions et données ont été gelées avant les scores.

**Résultat primaire 2026 : 2 signaux corrects sur 32 pour V (6,25 %), contre 4 sur 140 pour G (2,86 %), avec bande ponctuelle ±10 points. La règle ne fournit pas la fiabilité recherchée et est fermée sans retuning.**

| Politique | Signaux | Corrects ±10 | Faux / non vérifiés | Corrects/semaine | Jours sans signal | Semaines sans signal |
|---|---:|---:|---:|---:|---:|---:|
| G, géométrie seule | 140 | 4 (2,86 %) | 136 | 0,125 | 43/155 | 1/32 |
| V, géométrie + volume ≥3 | 32 | 2 (6,25 %) | 30 | 0,0625 | 124/155 | 11/32 |

Les 32 semaines comprennent celles partielles aux bornes du 2 janvier–6 août. Deux événements corrects en tout ne sont pas deux par semaine. IC95 descriptif Wilson de V environ [1,73 ; 20,15] %. Écart de précision V−G +3,39 points, IC95 bootstrap semaines [−1,53 ; +7,32] : aucune supériorité robuste établie. Des semaines dépendantes et du développement réutilisé ne deviennent pas un test indépendant.

Prix finaux : H0/L2 pour V et H0/L4 pour G en ±10 ; joint toutes séances 0/155 chacun, union V2/155 et G4/155. En ±20 : V3/32 et G9/140 ; joints V0/155, G2/155. Ces réussites de zones ne remplacent pas les captures ponctuelles. Les demi-largeurs proportionnelles ont été gelées à D20/Dref, Dref2020=230 points : V médiane ±19,5 pour le signal et ±38,875 pour la zone, donc nettement plus larges que les références ; V ne gagne néanmoins qu'un troisième événement. Aucun cap de production modifié.

Sur les DEUX captures ponctuelles V : une anticipation stricte minute et une détection trois minutes après la première barre finale, aucune confirmation tardive correcte. L'autre signal à temporalité inconnue reste en échec. Les 30 émissions V faites avant le futur extrême ne sont PAS 30 anticipations réussies : 29 d'entre elles manquent le prix à ±10. Il faut toujours croiser le temps et le succès de prix.

Le défaut n'est plus un niveau publié 200 points derrière le prix courant : le centre est exactement le close disponible, distance courante zéro. Pourtant l'erreur absolue médiane V atteint 141 points =564 ticks, 48,55 bps, 0,360 D20 (31 cibles connues, une erreur non mesurable). Il reste médianement 873 minutes avant clôture. Une courte stagnation avec beaucoup de volume n'établit donc pas ici la fin de l'excursion de séance. Cela ne prouve pas qu'un véritable flux d'ordres serait inutile ou utile.

## Données vérifiées et limites concrètes

155 séances conservées, cinq cibles inconnues en échec ; minute NQ outright 212 223 bougies et même calendrier/rollover que la branche auditée. Volume OHLCV réel agrégé, pas volume agresseur, carnet ou CVD. Sources de normalisation closes avant ouverture, aucun label courant dans la décision. Neuf jours de grille minute non certifiable sont traités comme tels dans les sources, pas inventés.

TradingView intégré relu le 27 novembre : MNQ1! continu B-ADJ 30 secondes, marché affiché ouvert, mode Candles et menu footprint présent. Export réel 343 lignes 01:38:30–04:29:30 NY, aucune colonne volume/delta. Ce n'est ni NQ outright, ni une séance complète, ni une preuve de flux sans délai. Méthode footprint et droits tick actuels non certifiés ; l'audit du 26 novembre reste un antécédent distinct, pas un fait actuel garanti. Aucun graphique/indicateur/plan/alerte modifié. Le CSV propriétaire et les journaux individuels restent privés.

## Audit, sauvegarde et suite

Cinq tests synthétiques PASS : symétrie, immutabilité après poison futur, trou/pause, absence de normalisateur, prix courant, tolérances et résumé sans émission. Audit PASS sur les 155 journées : 366 candidats géométriques reconstruits indépendamment depuis les minutes, premiers signaux et 172 publications G/V vérifiés, cap2, centres, hashes et captures. Le bootstrap de résumé partage le code de calcul ; les cibles/certifications restent celles d'I05 et la disponibilité est une hypothèse de fin de barre, pas received_at réel. Aucune certification indépendante fournisseur revendiquée.

Première hypothèse réfutée pour cette règle bornée ; aucune fenêtre, multiplicateur ou tolérance réoptimisée. Ne pas convertir la rareté des émissions en fiabilité. Le prochain travail de données doit établir un apport effectivement différent, notamment la source et la sémantique de flux si cette voie est retenue ; il n'est pas autorisé à transformer cet OHLCV en delta. L'absence actuelle d'un tel flux n'est pas un blocage universel de recherche.

Le contrat prospectif minimal est dans NQ_RELAUNCH_PROSPECTIVE_INPUT_CONTRACT.md : instrument/échéance, bar_end et received_at réels, normalisateurs clos, état append-only max1H/1L. Aucun collecteur courant raccordé, aucune émission prospective revendiquée. Jan–août2026 reste développement réutilisé ; novembre NQ historique complet reste à identifier. Aucun nouveau fit ou test lancé après cette clôture. R2, alertes et production préservés. Aucun push retenté.
'''
    with (core.ROOT/'docs/NQ_S01_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    core.save(run.OUT/'resume.json',dict(status='closed_negative_sparse_volume_stall',mission='relaunch_20261127_sparse_reliable_H_or_L',sessions=155,weeks=32,V_signals=32,V_correct_point=2,V_correct_zone=3,gate_passed=False,audit='PASS',active_workers=[],report='docs/NQ_S01_CLOSEOUT.md',prospective_connected=False,next='new information source gate; no automatic rule variant',push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## Reprise du 27 novembre : mission signaux rares ; S01 clos négatif\n\n[Amendement](NQ_RELAUNCH_2026-11-27.md), [clôture](NQ_S01_CLOSEOUT.md). Objectif quelques HOD/LOD fiables par semaine avec abstention ; max2 total, un par côté. Référence signal±10/zone±20 ; proportion seulement préenregistrée. S01 V2/32 corrects ponctuels sur155séances, 0joint, gateéchoué ; pas de retuning. Données NQ Jan–août réutilisées ; exportMNQnovembre343lignes sansvolume/delta, pas de feedagresseur établi. AuditPASS, aucunworkeractif. Prospective nonraccordée ; contrats documentés. I01–I09 historiques préservés, R2intact, pasdepush.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode();marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='relaunch sparse mission; S01 closed negative; no active worker',mission_amendment='docs/NQ_RELAUNCH_2026-11-27.md',report='docs/NQ_S01_CLOSEOUT.md',resume='research/kestrel/nq_s01_relaunch_20261127/resume.json',next_family='new information source gate; no automatic S01 variant',S01=dict(n=155,weeks=32,V_signals=32,V_correct_point=2,V_joint=0,gate_passed=False,audit='PASS'),current_reference_widths=dict(point_total=20,zone_total=40),prospective_connected=False);p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode())
    print('S01 closed negative; mission updated; no active worker',flush=True)


if __name__=='__main__':main()
