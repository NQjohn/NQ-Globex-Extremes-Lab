"""Close failed pre2026 gate; preserve every policy without promoting a control."""
import json
from . import nq_i07 as run
from . import nq_n01 as core


def main():
    run.verify();e=json.loads((run.OUT/'evaluation_pre2026.json').read_text());a=json.loads((run.OUT/'independent_audit.json').read_text());assert not e['gate_passed'] and a['status'].startswith('PASS')
    note='''# I07 clos avant2026 : contexte sans gain au contrôle

Sur les775séances2021–2023, la projection conditionnelleP capture au moins un extrême encore futur sur196dates, contre200pour le contrôleU sans contexte et113pour les recordsR. **Gate P−U échoué :−4/775=−0,52point, IC95apparié[−3,48;+2,32]. Aucun test2026 de cette famille, aucun réglage d'heure/modèle/offset et aucune promotion rétroactive deU.**

| Politique09:25NY | H/L complets | Joint complet | Union complète | Joint strict1m | Union stricte1m |
|---|---|---:|---:|---:|---:|
|R records connus|296/318|47/775 (6,06 %)|567/775|7/775|113/775|
|U déplacement sans contexte|119/101|20/775 (2,58 %)|200/775|20/775|200/775 (25,81 %)|
|P déplacement conditionnel|166/139|42/775 (5,42 %)|263/775|17/775|196/775 (25,29 %)|

Chaque H/L est un nombre de séances sur775, pas un taux conditionnel. 697dates publiées,1394signaux par politique, zérorepliU/P envalidation ;78absences conservées.749cibles connues,26inconnues enéchec.682horloges minute certifiables ; autres enéchec pour le strict1m. Strict5m : unionR110,U200,P196 ; jointR7,U20,P17. **25 %union ne signifie pas25 %joint**, encore moins50 %joint.

## Ce que le diagnostic montre

Sur682dates connues/publiables : extensions restantesH médiane33,625points, quartile25=0,quartile75=105,0625 ;L médiane26,875,quartile25=0,quartile75=99,25.232zérosH et262zérosL. La distribution mêle une masse au record déjà final et des extensions positives largement dispersées.

P gagne58capturesH/34capturesL sur extensionexactement0, contre0/0pourU. En anticipation stricte, H119→108 etL101→105. Le gain de prix complets vient surtout de reconnaissance passée, pas d'information d'anticipation. Erreur absolue médianeU H48,75/L48,25points ;P H42,25/L48,125. Réduire cette erreur ne suffit pas à augmenter les captures futures±20. Surprojection>20 U330H/369L contreP296H/343L ; sousprojection>20 U233H/212L contreP220H/200L. Aucune correction d'offset après résultats.

À09:25, premières occurrences minute encore futuresH450/L420, lesdeux205 et aumoinsun665 sur775dates. Le plafond ORACLE temporel strictjoint certifié de CE protocole est donc205/775=26,45 %, même avec prix connus. Ce n'est ni une performance réalisable ni un plafond du joint COMPLET ou d'une politique à horaires distincts.09:25, buffer30 et proximité libre sont des choix de recherche, pas des lois utilisateur.

## Exécution et audit

2020warmup,48refits mensuels, pool252/min120 et hyperparamètres HGB préfixés ; mêmes données et dates U/P, seule information du contexte change. Le contrôleU prédit la moyenne en logextensions, P la conditionne à cinqfeatures. La perte log-MSE n'optimise pas directement une fenêtre40points : limite de cette baseline, pas réfutation de toutes les lois d'excursion.

Audit PASS :1034cases source reconstruites (2020–23),48pools,3102prévisions rejouées, features écart0, contrôleU constant vérifié contre moyenne d'apprentissage, payloads figés et zones40, deux horloges reconstruites. Implémentation de prédiction P partagée avec sklearn ; pas certification fournisseur/réceptionlive. Six testsPASS :poison réel après09:25 ycompris bougie ouverte09:25, pools end==cutoff exclus, pauses/RV, absences et immutabilité. Sourcebuilder42155 etprepare12454 terminés exit0, audit34867 exit0. Aucunworkeractif.

R0proposition antérieure à la formuleRV clarifiée conservée par un fichier reconstruit **après coup**, dont le hash correspond au manifeste initial ; aucune prétention d'ancien fichier ou antidatage. L'amendement daté avant fit explique cette reconstruction. Le gel réellement exécuté lie la version clarifiée avant build/score. Ce brouillon n'est pas présenté comme un protocole d'exécution antérieur.

Tout2021–23 est développement réutilisé, pas preuve confirmatoire. Le gate3points était une porte intermédiaire de valeur ajoutée, jamais un remplacement de50 %joint. I07 fermé, aucune nouvelle évaluation2026. Le contrôleU reste un contrôle, pas un nouveau candidat choisi après coup.

Suite proposée seulement : diagnostic mean/mode et contraste borné d'objectif conjoint40points sur les mêmes cibles/support, avec témoins identiques et premier test pré2026. Pas de liste supplémentaire d'indicateurs ni d'heure gagnante rétrospective. R2/alertes/largeurproduction inchangés ; aucuntrade,achat,activation ou pushKestrel. Refus automatique de publication de résultats privés toujours distinct, autorisationdirecte attendue.
'''
    with (core.ROOT/'docs/NQ_I07_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    core.save(run.OUT/'resume.json',dict(status='closed_failed_pre2026_gate_no2026_test',n=775,known_targets=749,published_days=697,minute_certified=682,strict_union1m=dict(R=113,U=200,P=196),joint_full=dict(R=47,U=20,P=42),gate_passed=False,report='docs/NQ_I07_CLOSEOUT.md',audit='PASS',active_workers=[],source_session=42155,prepare_session=12454,audit_session=34867,no2026_model_evaluation=True,next='one joint40point objective comparison proposal, no new fit yet',R2_changed=False,push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I07 clos avant2026 : gate échoué\n\n[Clôture](NQ_I07_CLOSEOUT.md) :P196/775unionfuture1m contreU200 etR113 ;jointcompletP42,U20,R47. Pas de test2026 ni promotionU. AuditPASS1034cases/48pools/3102prévisions, six testsPASS, aucunworkeractif. Diagnosticzéros/dispersion et plafondtemporelstrictjoint205/775 à09:25 ; pas impossibilitéuniverselle. Suitepropositionunique deperteconjointe40points ; R2intact,pushnonretenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I07 closed failed pre2026 gate; no2026 test; no active worker',report='docs/NQ_I07_CLOSEOUT.md',resume='research/kestrel/nq_i07_remaining_pre2026/resume.json',next_family='one bounded mean versus joint40point modal action proposal; no additional fit yet',I07=dict(gate_passed=False,n=775,P_future_union=196,U_future_union=200,R_future_union=113,temporal_oracle_strict_joint=205,audit='PASS',no2026_model_evaluation=True))
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode('utf-8'));print('I07 closed failed gate; no 2026 test, no active worker',flush=True)


if __name__=='__main__':main()
