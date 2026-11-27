"""Close fixed negative I05, preserve failures and causal provenance."""
import json
from pathlib import Path
from . import nq_i05 as run
from . import nq_n01 as core


def main():
    run.verify();source=json.loads((run.OUT/'independent_source_audit.json').read_text());audit=json.loads((run.OUT/'independent_model_audit.json').read_text());evaluation=json.loads((run.OUT/'evaluation.json').read_text());assert source['status'].startswith('PASS') and audit['status'].startswith('PASS')
    assert evaluation['results']['temporal']['signals']==0
    text='''# I05 clos : aucun signal du modèle en 2026

Sur les **155 séances du 2 janvier au 6 août 2026**, le modèle figé I05 émet **zéro signal** : capture globale HOD, LOD, joint et union **0/155**. Sa précision conditionnelle est indéfinie, pas 100 %. Aucune amélioration prédictive démontrée. Cinq cibles inconnues et toutes les abstentions restent en échec. 2026 est du développement autorisé réutilisé, pas un test indépendant.

| Politique | Signaux | HOD | LOD | Joint complet | Union complète | Union strictement future, horloge5m | Union stricte minute, certifiable seulement |
|---|---:|---:|---:|---:|---:|---:|---:|
| I05 seuil figé0,50 | 0 | 0/155 | 0/155 | 0/155 | 0/155 | 0/155 | 0/155 |
| Premier candidat proche | 297 | 12/155 | 12/155 | 0/155 | 24/155 (15,48 %) | 10/155 (6,45 %) | 14/155 (9,03 %) |
| Midi exactement, si proche | 23 | 4/155 | 0/155 | 0/155 | 4/155 (2,58 %) | 3/155 (1,94 %) | 3/155 (1,94 %) |

Tous respectent un HOD/un LOD maximum et deux signaux TOTAL irrévocables, centres à moins de20points du cours à émission, ticks0,25, tolérance±20 et cutoff fin−60minutes. Proximité explicite de ce nouvel essai seulement. 146 premières occurrences minute certifiables ; les neuf autres restent en échec pour cette métrique supplémentaire. La métrique5m primaire conserve les mêmes labels que les précédents lots.

Premier candidat : jours émis H154/L143/deux142 ; précision conditionnelle H12/154=7,79 %, L12/143=8,39 %. Distance médiane à émission11points ; temps restant médian1379minutes. Il dépense donc presque toujours le budget dès la première minute. Midi : H19/L4/deux0, précision H4/19=21,05 %, L0/4, distance médiane11,25points et300minutes restantes. Aucun double succès pour les témoins.

I05 moins premier candidat : union−24/155=−15,48points de pourcentage, IC descriptif apparié95 % [−20,51 ; −10,83] ; union stricte5m−10/155=−6,45points, IC [−9,38 ; −3,87]. Les IC bootstrap dégénérés [0;0] du joint reflètent l'absence de succès dans cet échantillon et ne prouvent aucune borne universelle.

## Ce qui a été testé, sans retuning

Sur775séances2021–2023, joints des seuils0,50/0,65/0,80 tous nuls. La règle d'égalité préannoncée choisit0,50. À ce seuil :49signaux,32captures HOD, aucune LOD, unionfuture16 ; les seuils supérieurs n'émettent rien. Aucun seuil supplémentaire ou changement d'objectif après scores. Le0,50 était une règle de confiance choisie pour cet essai ; la cible de recherche50 %joint ne l'impose pas mathématiquement.

Deux logits et calibrateurs I02 inchangés, neuf colonnes minute déclarées, historique252/min120, poids un par journée/côté, calibration sur véritables raws préquentiels.72fits mensuels2020–2025, calibrateurs disponibles à partir de février2021. État final figé au1janvier202600NY ; aucun label2026 supervisé. Probabilités2026 maximales H0,406584/L0,306267 : aucune n'atteint0,50. Ces maxima expliquent l'abstention ; ils ne justifient pas un seuil réoptimisé sur2026 ni une confiance live.

## Source et audit

1 552séances historiques,2 118 194minutes,751/1541rowgroups du brut lus,1 034 074candidats historiques ;51777candidats2026. Volumes minute réellement agrégés depuisOHLCV1s, pas5m/5 ni deltaagresseur. ParitéOHLCV exacte sur423463barres5m comparables.425barres de fin2024 sans référence et une dernière barre5m ancienne tronquée sont explicites : séances30/31décembre déjà inconnues, labels inchangés et exclus des fits/normalisateurs. Aucun cache ancien corrigé ou trou rempli.

Audit vectorisé source :1707séances,1 085 851lignes de features et témoins reconstruits, écart0 ; D20 et volumes issus de séances closes. Audit modèle :72pools+étatfinal, six bundles rejoués, écart0, toutes prévisions2026 et320émissions des témoins contrôlées, cap/proximité/horodatage/empreinte immuable vérifiés. Le fitter est partagé lors des replays, les pools/poids et la source sont reconstruits séparément : pas certification indépendante du fournisseur ni réceptionlive. Dix tests ciblés PASS (cache/agrégation/features/driver/résumés). R2 et ses alertes inchangés par empreinte ; les cinq écarts historiques R15 restent connus, aucun banc ancien reréglé ou gain annoncé à partir des tests techniques.

## Reprise bornée

Aucun worker actif à clôture, aucun trade ou activation, sources et sorties privées conservées. Modèle I05 clos, aucun abaissement de seuil. Étape suivante autorisée : diagnostic préquentiel avant2026 de discrimination/compression raw-calibré, Brier/logloss contre fréquence passée, puis proposition unique d'arrêt séquentiel valeur d'émettre versus attendre. Aucun nouveau fit avant définition/revue ; pas de nouvel oracle journalier ni de grille de seuils2026.

Publication Kestrel non retentée : refus automatique précédent sur export de résultats dérivés privés, autorisation directe toujours attendue. Le dépannage distinct GitHub requests est terminé et son passageCI vert ne représente aucun gain de prévision.
'''
    with (core.ROOT/'docs/NQ_I05_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    core.save(run.OUT/'resume.json',dict(status='closed_negative_zero_model_emissions',period=['2026-01-02','2026-08-06'],sessions=155,unknowns=5,report='docs/NQ_I05_CLOSEOUT.md',protocol='docs/NQ_I05_MINUTE_SELECTION_PROPOSAL.md',threshold=.5,model_emissions=0,active_workers=[],source_build_session=72304,prepare_session=22062,select_session=61298,evaluate_session=3752,source_audit_session=41721,model_audit_session=71743,source_audit='PASS',model_audit='PASS',R2_changed=False,production=False,push_not_attempted=True,next='pre2026 score discrimination and calibration diagnostic; stopping-value proposal only'))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I05 clos : zéro signal modèle en2026\n\n[Clôture](NQ_I05_CLOSEOUT.md) : seuil0,50 gelé,0/155global ; témoins premierproche24union/10unionfuture5m, midi4/3 ; zérojoint tous. Source et modèle audités, dix tests ciblésPASS, aucunworkeractif. Prochaine étape : diagnosticraw/calibré pré2026 puis proposition arrêt valeurémettre/attendre, sans nouveaufit ni seuil2026. R2intact, aucunpushKestrelretenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I05 closed: zero model emissions on2026 at frozen threshold; no predictive gain',report='docs/NQ_I05_CLOSEOUT.md',resume='research/kestrel/nq_i05_2026/resume.json',protocol='docs/NQ_I05_MINUTE_SELECTION_PROPOSAL.md',next_family='pre2026 discrimination/calibration diagnostic then one stopping-value proposal; no new fit',I05=dict(threshold=.5,model_signals=0,n2026=155,first_control_union=24,first_control_strict_union5m=10,noon_union=4,noon_strict_union5m=3,model_audit='PASS',source_audit='PASS'))
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode('utf-8'))
    print('I05 closed locally, no new fit/threshold/push',flush=True)


if __name__=='__main__':main()
