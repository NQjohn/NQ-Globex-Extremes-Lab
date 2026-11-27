"""Archive completed I06 without a third policy improvement or retuning."""
import json
from . import nq_i06 as run
from . import nq_n01 as core


def main():
    run.verify();audit=json.loads((run.OUT/'independent_audit.json').read_text());e=json.loads((run.OUT/'evaluation.json').read_text());assert audit['status'].startswith('PASS')
    assert e['emissions_by_mode']=={'comparison2':297};a=e['results']['continuation2'];b=e['results']['first_candidate'];assert a['captures']==b['captures']
    rows=json.loads((run.PRIVATE/'signals2026.json').read_text());one={r['day']:r for r in rows if r['method']=='continuation2'};zero={r['day']:r for r in rows if r['method']=='first_candidate'}
    assert all({s:(v['emitted_at'],v['center']) for s,v in one[d]['signals'].items()}=={s:(v['emitted_at'],v['center']) for s,v in zero[d]['signals'].items()} for d in one)
    note='''# I06 clos : politique apprise identique au premier candidat

**Aucun gain prédictif démontré.** Sur les155séances du2janvier au6août2026 (cinq inconnues en échec), les297émissions de π2 ont exactement les mêmes côtés, horaires et centres que le témoin premier candidat proche.2026 est réutilisé, pas un test indépendant.

| Politique | Signaux | HOD | LOD | Joint complet | Union complète | Union strictement future5m | Union stricte1m certifiable |
|---|---:|---:|---:|---:|---:|---:|---:|
|I06 π2|297|12/155|12/155|0/155|24/155 (15,48 %)|10/155 (6,45 %)|14/155 (9,03 %)|
|Premier candidat|297|12/155|12/155|0/155|24/155|10/155|14/155|
|Midi proche|23|4/155|0/155|0/155|4/155|3/155|3/155|
|I05 seuilfigé|0|0/155|0/155|0/155|0/155|0/155|0/155|

Joint strict nul pour les quatre politiques. Les deux horloges ne sont pas interchangeables : la cibleminute est certifiable sur146dates ; les neuf autres restent en échec de ce diagnostic. Le passage10→14vient de la précision temporelle, pas d'un gain entre méthodes.

H154jours émis, L143, deux142 et au moinsun155. Précision conditionnelle H12/154=7,79 %, L12/143=8,39 %, joint0/142. Distance médiane cours-centre11points ; temps restant médian1379minutes : la plupart des annonces sont donc faites dès18:01. Erreur absolue médiane H et L202points, MAE H256,73 (n149 connus/5inconnus émis), L287,93 (n139 connus/4inconnus émis). Sur24captures complètes,14captures de côté déjà passées selon l'horloge5m ; retard médian borné0–1minute. Les dix anticipations5m ont une avance médiane90,5minutes, pas deux extrêmes anticipés par jour.

## Ce que les deux améliorations ont fait

Les297requêtes avant émission et297émissions utilisent comparison2 ; repli1=0, repli0=0, terminal=0. Ce n'est donc pas un repli caché : les valeurs apprises conduisent elles-mêmes à publier dès la première occasion, comme π0. Aucun avantage ne peut être revendiqué contre ce témoin : écarts joint/union/strict exactement0, IC bootstrap appariés[0;0] car les sorties sont identiques. Cela ne démontre aucune impossibilité universelle.

Le gain contre midi (+7/155unionfuture5m, IC descriptif[+1,29;+7,74]points) ou I05vide ne constitue pas un apport de l'apprentissage : le premier candidat simple obtenait déjà exactement ces résultats. Ne pas promouvoir π2 à partir de ces comparateurs secondaires.

Avant2026, politique fixée sur775dates2021–23 : H91,L99,joint1,union189,strictjoint1,strictunion125. Ces chiffres sont descriptifs, sans choix de stage ni seuil ; π1 n'a pas été sélectionnée comme variante après résultats. Modèles finaux des deux étages prêts H/L,72mois chacun, état avant1janvier202600NY, aucun label supervisé2026. Deux améliorations seulement, aucune troisième ou seuil ajouté.

## Audit et limites

Audit PASS : deux fois1 034 074labels de retour reconstruits en flux ; futur strictj>i et premier arrêtπ1 sans maxoracle ;144pools mensuels plus deux finaux ; standardisations et gradients finaux contrôlés ;617émissions des quatre politiques, toutes prévisions2026, premiers déclenchements, modes, empreintes et horloges5m/1m vérifiés. Gradients bases maximaux<4e−14 et calibration projetée≤2,80e−5. Les mathématiques de prédiction et la certification minute I05 sont partagées : pas une nouvelle certification fournisseur/réceptionlive ni144refits numériques indépendants. Six tests synthétiques PASS, dont lecteur d'archives en flux ; aucun gros audit parallèle aux fits.

Le record courant rend le label de capturefinale monotone ; attendre améliore son rapprochement au final mais peut perdre toute occasion encore proche. Les mêmes neuf variables n'ont pas permis ici une meilleure décision. Le faible/instable classementLOD mesuré avant2026 n'est pas réparé par une comparaison de valeurs. Proximité≤20 et cutoffend−60 sont les choix de cet essai, pas des lois générales demandées par John : une projection future plus éloignée reste possible sous un autre protocole gelé.

R2/alertes et largeur de production inchangés ; pas de trade ou activation. Données, labels individuels et modèles privés conservés. Aucun worker actif à clôture, résultat négatif archivé sans retuning. La demande suivante de John impose une comparaison ouverte de trois mécanismes, puis une seule hypothèse avant fit ; H1/H4/volume sont des exemples, pas des ingrédients obligatoires.

Push Kestrel non retenté après refus automatique sur export de résultats dérivés privés ; autorisation directe encore attendue. L'incident GitHub requests est distinct et déjà corrigé.
'''
    with (core.ROOT/'docs/NQ_I06_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    core.save(run.OUT/'resume.json',dict(status='closed_negative_identical_first_candidate',sessions=155,unknowns=5,signals=297,joint=0,union=24,strict_union5m=10,strict_union1m=14,minute_certified_days=146,actual_fallbacks=0,report='docs/NQ_I06_CLOSEOUT.md',audit='PASS',active_workers=[],stage1_session=38468,stage2_session=94404,evaluation_session=33123,audit_session=7091,next='open comparison of3mechanisms then one pre2026 hypothesis only',R2_changed=False,production=False,push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I06 clos négatif : aucune différence au premier candidat\n\n[Clôture](NQ_I06_CLOSEOUT.md) :297signaux,24/155unioncomplète,10/155unionfuture5m,14/155minute certifiable ;0joint. Horaires/centres identiques au témoin,297comparison2sansrepli. AuditPASS, six testsPASS, aucunworkeractif. Pas de troisième étape ni seuil nouveau. Nouvelle instruction : comparer3mécanismes ouverts puis choisirUNEhypothèse avantfit ; H1/H4/volume nonobligatoires. R2intact, aucunpushretenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I06 closed negative; same emissions as first candidate; audit PASS; no active worker',report='docs/NQ_I06_CLOSEOUT.md',resume='research/kestrel/nq_i06_2026/resume.json',next_family='compare3different mechanisms and selectone using pre2026 evidence/feasibility; no new fit yet',I06=dict(signals=297,union=24,joint=0,strict_union5m=10,strict_union1m=14,comparison2=297,fallbacks=0,audit='PASS'))
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode('utf-8'));print('I06 closed negative, no active worker or push',flush=True)


if __name__=='__main__':main()
