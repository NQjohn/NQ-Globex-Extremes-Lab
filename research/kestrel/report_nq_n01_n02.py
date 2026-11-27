"""Compact NQ fixed-clock lot report and ledger audit; no licensed prices published."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from . import nq_n01 as core

ORDER=['median','joint_global','joint_context','joint_kernel','kde_global','kde_context']

def read(path):return json.loads(path.read_text(encoding='utf-8'))

def verify(name):
    out=core.ROOT/f'research/kestrel/{name}_20261126';private=core.ROOT/f'data/databento/{name}_20261126'
    s=read(out/'selection.json');e=read(out/'evaluation.json');audit=read(out/'data_audit.json')
    assert e['selection_sha256']==core.digest(out/'selection.json')
    assert s['source_sha256']==core.digest(Path(core.__file__))
    assert s['optimizer_sha256']==core.digest(Path(core.__file__).with_name('joint_rectangle.py'))
    if name=='nq_n02':
        variant=read(out/'variant.json')
        assert variant['wrapper_sha256']==core.digest(Path(core.__file__).with_name('nq_n02.py'))
    checks={}
    for part,source in [('validation','development.json'),('evaluation','evaluation_private.json')]:
        rows=read(private/source);rows=[r for r in rows if r['cohort']==part]
        assert all(r['day']<'2025-01-01' for r in rows)
        assert len({(r['day'],r['clock'],r['method']) for r in rows})==len(rows)
        for r in rows:
            pub=pd.Timestamp(r['publication_utc']).timestamp();assert pub==core.stamp(r['day'],r['clock'])
            assert r['joint']==bool(r['forecast'] and all(r['hit']))
            assert r['strict_joint']==bool(r['joint'] and r['both_future'])
            assert not r['strict_joint'] or (r['future_joint'] and all(r['zone_touch']))
            assert all(not a or b for a,b in zip(r['level_touch'],r['zone_touch']))
            if r['levels'] is not None:
                p=np.array(r['levels']);assert np.isfinite(p).all() and p[0]>=p[1]
                np.testing.assert_allclose(p/.25,np.round(p/.25),atol=1e-8)
        expected=s['validation'] if part=='validation' else e['results']
        for key,m in expected.items():
            clock,method=key.split('/');rr=[r for r in rows if r['clock']==clock and r['method']==method]
            assert len(rr)==m['sessions']
            assert sum(r['joint'] for r in rr)==m['joint']['count']
            assert sum(r['strict_joint'] for r in rr)==m['strict_joint']['count']
            assert sum(r['forecast'] for r in rr)==m['forecasts']
            for j,side in enumerate(['H','L']):
                assert sum(r['forecast'] and r['hit'][j] for r in rr)==m[side]['captures']
                assert sum(r['level_touch'][j] for r in rr)==m[side]['future_level_contacts']
        checks[part]=dict(rows=len(rows),passed=True)
    return s,e,audit,checks

def ci(x):return f"[{100*x['ci95'][0]:.2f};{100*x['ci95'][1]:.2f}]%"

def main():
    data={};checks={}
    for family in ['nq_n01','nq_n02']:
        s,e,a,c=verify(family);data[family]=(s,e,a);checks[family]=c
    a=data['nq_n01'][2];extra=read(core.OUT/'holdout_rollover_metadata.json')
    assert data['nq_n02'][2]['known_targets']==a['known_targets']==1977
    lines=['# Lot N01/N02 — NQ fixe18h et00h, objectif50%conjoint','',
        '26 novembre2026. **Cible50%non atteinte ; recherche non terminée.** NQ uniquement, pas de Kestrel, pas de GC ni de reconnaissance tardive, pas d’activation. Deux niveaux diagnostiques immuables par horaire, tolérance absolue20points par extrême, largeur expérimentale40par zone sur tick0,25. Aucun cap de production modifié.','',
        '## Protocole et statut des données','',
        'Consigne humaine vérifiée dans le chat pilote : comparer18hNY et00hNY comme deux protocoles indépendants, sans meilleur horaire par jour. L’abstention ou prévision manquante reste un échec dans le taux global. Les niveaux/statuts sont des sorties de recherche reconstruites, pas des publications live.','',
        f"Prix réels Databento : {a['rows']}barres5m isolées2017–2024, SHA256`{a['price_sha256']}`. Période`{a['period'][0]}` à`{a['period'][1]}`. Calendrier NQ versionné : {a['eligible_sessions']}séances, {a['known_targets']}cibles connues, {a['unverified_calendar_sessions']}exceptions encore non certifiées, {a['missing_slot_sessions']}séances avec grille incomplète (dont chevauchements avec exceptions), {a['extra_slot_sessions']}séances avec imprimés additionnels conservés. Pas d’imputation ou retrait des séances difficiles. Les absences ne prouvent pas une panne fournisseur.",'',
        'Calendrier : segments prévus, DST, pause16h15–16h30avant28juin2021 puis suppression. Les exceptions non certifiées restent au dénominateur en échec et ne servent pas de labels. Le30décembre2024est partiel et le31sans données dans l’extraction protégée ; les deux dates restent éligibles. Cela explique259séances2024 plutôt qu’un dénominateur arrêté au dernier prix disponible.','',
        f"Contrats : {extra['distinct_contracts']}échéances/identités distinctes, {extra['selected_contract_changes']}changements du contrat sélectionné, {extra['backward_maturity_changes']}retour vers une échéance antérieure. Choix sur volume de la dernière fenêtre terminée ; ancre du même contrat, sans TR à travers un gap. available_at=bar_end sur toutes les barres, conversion temporelle explicite ns pour calendrier/prix/disponibilité.",'',
        'À18h, dernière clôture connue du contrat, typiquement17h ; jamais open/high/low/close achevé de18h. À00h, préfixe clôturé de18h à00h seulement. Les âges de l’ancre, y compris week-ends et données partielles, sont enregistrés. À18h trois cas de source17h55closant18h existent : données déjà disponibles selon le fichier, pas la bougie18h achevée. Leur caractère hors horaires habituels doit être résolu avant une certification live. Pas de normalisation sur tout le dataset.','',
        'Apprentissage initial2017–2020, validation walk-forward2021–2023, contrôle2024après gel des choix. Tout2017–2024est du développement déjà consulté, pas un test neuf. Les labels du jour ne sont ajoutés qu’après toutes ses prévisions. D=médiane20ranges clos, pool252labels, voisins75, sept caractéristiques connues.','',
        '## État du test final','',
        f"Aucun row group prix du brut NQ.parquet décodé dans cet audit. Métadonnées seules : {extra['raw_metadata']['groups_entirely_before2025']}groupes entièrement avant2025, {extra['raw_metadata']['boundary_groups']}groupe chevauchant la frontière et {extra['raw_metadata']['groups_starting2025plus']}groupes démarrant2025+. Le brut s’arrête à`{extra['raw_metadata']['last_timestamp']}`. Le groupe frontière n’est pas réintégré dans les prix du lot.",'',
        'Les fixtures Kestrel préexistantes ont déjà exposé du NQ en novembre2026, hors de la période de ce brut qui se termine en août2026. Cela ne démontre pas que le holdout désigné janvier2025–août2026a été consommé ; cela interdit de certifier aveuglément « tout2025+jamais vu ». Un inventaire des accès antérieurs et du périmètre exact est requis avant tout usage. Le test désigné reste fermé et aucun modèle de ce lot n’en justifie la consommation.','',
        '## Résultats2024 — toutes les259séances','',
        'Joint prix = les deux extrêmes finaux dans±20. Joint anticipé = même capture ET premières bougies des deux extrêmes strictement postpublication. Une bougie à l’heure frontière reste ambiguë, jamais ordonnée favorablement. « Segment futur » évalue les mêmes deux niveaux sur les seuls extrêmes postpublication, sans les confondre avec les HOD/LOD complets. Les contacts futurs OHLC5m ne prouvent ni l’extrême final ni un print exact au tick.','',
        '|Heure NY|Variante|Retenue en validation de sa famille|Joint prix|Joint anticipé, IC95%descriptif|H marginal|L marginal|Prévisions/séances|Joint segment futur|Contacts futurs niveau H/L|Contacts zone H/L|',
        '|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|']
    for clock in ['18:00','00:00']:
        for family in ['nq_n01','nq_n02']:
            s,e,_=data[family]
            for method in ORDER:
                key=clock+'/'+method
                if key not in e['results']:continue
                v=e['results'][key];p=v['strict_joint'];j=v['joint'];n=v['sessions'];H=v['H'];L=v['L']
                lines.append(f"|{clock}|{method}|{'oui' if s['choices'][clock]==method else 'non'}|{j['count']}/{n}={j['rate']:.2%}|{p['count']}/{n}={p['rate']:.2%}, {ci(p)}|{H['captures']}/{n}={H['price_capture_rate']:.2%}|{L['captures']}/{n}={L['price_capture_rate']:.2%}|{v['forecasts']}/{n}|{v['future_joint']['count']}/{n}|{H['future_level_contacts']}/{L['future_level_contacts']}|{H['future_zone_contacts']}/{L['future_zone_contacts']}|")
    lines.extend(['','Les contacts de zones et les captures marginales ne sont jamais additionnés pour fabriquer un taux conjoint. Àminuit une capture de prix dont l’extrême est déjà formé n’entre pas dans le joint anticipé. Les tables JSON donnent aussi fréquence de prévision, précision conditionnelle, erreurs, effectifs et toutes les métriques de validation.','',
        '## Écart à50%et sélection','',
        'La baseline18h donne9/259=3,47%conjoints anticipés. Le maximum descriptif de ce contrôle est10/259=3,86%pour kde_global18h, aussi retenu en validation N02. Le gain n’est que1séance par rapport à la baseline ; aucun avantage stable ni proximité de50%n’est établi. Il reste46,14points de pourcentage avant la cible. Les12cibles inconnues comptent en échec ; même les créditer toutes par diagnostic ne porterait ce modèle qu’à22/259=8,49%, sans modifier les critères officiels.','',
        'N01 avait choisi joint_kernel aux deux horaires sur validation ; il tombe à2/259à18h et3/259à00h dans le contrôle. N02 choisit kde_global18h et kde_context00h ; le dernier obtient4/259=1,54%strictement anticipés. Il est interdit de lui substituer kde_global00h après lecture de son6/259. Tous les choix et échecs sont conservés.','',
        'Sur2024, seules167/259séances ont les deux premières occurrences strictement après minuit (12cibles inconnues séparées). C’est un diagnostic de disponibilité temporelle, pas une prévision. Les variables actuelles ne résolvent pas non plus le placement des prix quand les extrêmes sont encore futurs. À18h220/259ont leurs deux premières bougies strictement ultérieures, avec27séances à au moins une bougie frontière ; cette règle est conservatrice pour les premières5minutes.','',
        '## Familles, négatifs et compte des tentatives','',
        'N01 : baseline marginale, maximum exact du rectangle joint, voisins uniformes et voisins pondérés. L’optimiseur exact est validé contre recherche brute ; il n’est pas limité à un couple observé. Son maximum d’entraînement ne constitue pas une probabilité hors échantillon. L’ajout de contexte/pondération ne tient pas son petit avantage de validation.','',
        'N02 : deux distributions conjointes lissées, globales et conditionnelles. Les composantes conservent les couples H/L, sans produit des marginales mélangées ; les masses ponctuelles sur les extrêmes déjà vus sont intégrées explicitement. Lissage fixé Scott2D, quatre départs maximum, pas de recherche de bandwidth après scores. Aucun gain démontré proche de la cible.','',
        'Compte : **12comparaisons primaires préannoncées**, huitN01 et quatreN02. Le premier calcul technique invalide n’est pas compté comme essai de marché : sa conversion ISOenmicrosecondes divisée comme des ns plaçait le calendrier en1970. Il est archivé avec diagnostic et test. Preuve2018-12-11/contrat16041 :273slots attendus et273observés après correction, zéro trou imputé.','',
        'Lissage N02 : masse de couples impossibles Hfutur<Lfutur médiane0,76%global et1,05%conditionnel, maxima3,04%et5,05%. Ces masses ne sont pas supprimées ou renormalisées a posteriori. Aucun forecast n’a tous ses départs d’optimisation en échec, mais24départs globaux et27conditionnels n’ont pas déclaré convergence sur13849chacun. Les initialisations admissibles restent candidates selon protocole ; optimum numérique non global garanti.','',
        '## Limites et prochaine expérience recommandée','',
        'Données5m, exceptions historiques incomplètement certifiées, événements de frontière, barres hors horaires habituels et disponibilité basée sur bar_end (pas journal de réception live) empêchent une conclusion confirmatoire. IC descriptifs par blocs4semaines,2000réplications,graine26011 ; pas de correction universelle des nombreuses variantes et périodes déjà explorées. Une prévision dite de recherche ne vaut pas statut exploitable validé en production.','',
        'Prochaine famille N03 recommandée : prédire le centre et le logarithme de l’amplitude positive du segment futur avec une régression régularisée simple sur les seules variables connues ; conserver des résidus H/L appariés évalués en leave-one-out plutôt que chercher de petits amas de voisins. Cela teste une relation contextuelle plus stable et un support physiquement cohérent. Fixer un seul niveau de régularisation et ses ablations avant les scores, sans grille exhaustive ni réutilisation du test final. Consulter aussi le registre du laboratoire parallèle avant de répéter ses familles déjà essayées.','',
        'Le travail suivant doit continuer NQ18h/00h, sans retour à GC ou reconnaissance08h. Le protocole, l’indicateur expérimental et son statut exploitable restent à construire au fil des preuves ; aucune formule garantie ni50%acquis n’est annoncé.','',
        '## Reprise reproductible','',
        'Lire NQ_N01_PROTOCOL.md et NQ_N02_PROTOCOL.md. Tests : `python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02`. Chaque module nq_n01/nq_n02 suit prepare, select, gel/commit, evaluate. Les dossiers sont distincts et les sorties refusent l’écrasement. Les workers de substitution tournent dans des processus isolés, jamais des threads partageant un module. Les journaux et niveaux restent privés sous data/databento.','',
        'Le rapport est généré par `python -X utf8 -B -m research.kestrel.report_nq_n01_n02`, qui vérifie les comptes sur les journaux, les horloges, les ticks, les SHA de gel et la distinction entre joint prix, joint anticipé et contacts. Intégrité historique Kestrel conservée ; son banc indépendant exact garde ses5écarts connus et ne mesure aucune performance NQ de ce lot.'])
    report=core.ROOT/'docs/NQ_N01_N02_RESULTS.md';content='\n'.join(lines)+'\n'
    if report.exists():assert report.read_text(encoding='utf-8')==content
    else:report.write_text(content,encoding='utf-8',newline='\n')
    protected=read(core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json')['protected_sha256']
    for p,h in protected.items():assert core.digest(core.ROOT/p)==h
    manifest=dict(status='PASS',checks=checks,R2_unchanged=True,designated_final_test_opened=False,
        signal_files_read=0,GC_price_files_read=0,primary_comparisons=12,report_sha256=core.digest(report),
        threshold_freeze_commits=dict(N01='15c2ac8',N02='f1a2d44'),source_sha256=core.digest(Path(__file__)))
    path=core.OUT/'verification.json'
    if path.exists():assert read(path)==manifest
    else:core.save(path,manifest)
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
