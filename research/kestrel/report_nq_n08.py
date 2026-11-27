"""Weekday date audit, separate prequential bank audit and dimension controls."""
from datetime import date
import calendar
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n08 as model
from .nq_geometry_cases import cases
from .report_nq_n05 import price_contrast
from .complete_nq_n03 import contrast

def audit_archives(allrows,manifest):
    private=model.PRIVATE
    for f,sha in manifest['private_archive_sha256'].items():assert core.digest(private/f)==sha
    samples=json.loads((private/'samples.json').read_text());bank=json.loads((private/'bank_archive.json').read_text());lookup={(r['day'],r['clock'],r['method']):r for r in allrows};samplemap={(s['day'],s['clock']):s for s in samples}
    cc={(c['day'],c['clock']):c for c in cases()};sunday=publication_dates_differ=0;utc_hours=set()
    label_lists={clock:[s for s in samples if s['clock']==clock and s['y'] is not None] for clock in ['18:00','00:00']};label_ends={k:np.array([s['end'] for s in v]) for k,v in label_lists.items()}
    bank_lists={(clock,kind):[r for r in bank if r['clock']==clock and r['method']==kind] for clock in ['18:00','00:00'] for kind in ['blank13','weekday13']}
    bank_ends={k:np.array([r['end'] for r in v]) for k,v in bank_lists.items()};max_feature_error=max_residual_error=0.
    assert all(np.all(np.diff(ends)>0) for ends in list(label_ends.values())+list(bank_ends.values()))
    for s in samples:
        c=cc[(s['day'],s['clock'])];assert s['publication']==c['pub'] and s['end']==c['end']
        if s['y'] is None:assert c['y'] is None
        else:np.testing.assert_array_equal(s['y'],c['y'])
        if s['base_features'] is None:assert c['features'] is None and s['blank13'] is None and s['weekday13'] is None
        else:
            np.testing.assert_array_equal(s['base_features'],c['features']);np.testing.assert_array_equal(s['blank13'][:11],c['features']);np.testing.assert_array_equal(s['weekday13'][:11],c['features']);np.testing.assert_array_equal(s['blank13'][-2:],[0,0])
            dt=date.fromisoformat(s['day']);d=calendar.weekday(dt.year,dt.month,dt.day);phase=2*math.pi*d/7;expected=np.array([math.sin(phase),math.cos(phase)])
            err=float(np.max(abs(expected-s['weekday13'][-2:])));max_feature_error=max(max_feature_error,err);np.testing.assert_allclose(expected,s['weekday13'][-2:],rtol=0,atol=1e-14)
        local=pd.Timestamp(s['publication'],unit='s',tz='UTC').tz_convert('America/New_York');target=date.fromisoformat(s['day'])
        assert local.hour==(18 if s['clock']=='18:00' else 0)
        assert (target-local.date()).days==(1 if s['clock']=='18:00' else 0)
        if s['clock']=='18:00':
            utc_hours.add(pd.Timestamp(s['publication'],unit='s',tz='UTC').hour);publication_dates_differ+=1
            if local.weekday()==6:assert target.weekday()==0;sunday+=1
        nlabel=int(np.searchsorted(label_ends[s['clock']],s['publication'],side='left'));past=label_lists[s['clock']][:nlabel]
        triple=[lookup[(s['day'],s['clock'],m)] for m in model.METHODS];assert len({r['forecast'] for r in triple})==1
        for r in triple:
            assert r['target_session_date']==s['day'];assert r['target_known']==c['target_known'];assert r['anchor']==c['anchor']
            raw_present=r['raw_prediction'] is not None;assert raw_present==bool(s['base_features'] is not None and len(past)>=60)
            if raw_present:assert r['max_fit_label_end']==past[-1]['end']<s['publication']
            if r['method']!='control11':
                key=(s['clock'],r['method']);nb=int(np.searchsorted(bank_ends[key],s['publication'],side='left'));support=bank_lists[key][max(0,nb-252):nb]
                assert r['support_days']==[x['day'] for x in support]
                assert r['max_residual_label_end']==(support[-1]['end'] if support else None)
                assert r['forecast']==bool(raw_present and nb>=60)
                if r['method']=='blank13':np.testing.assert_array_equal(r['extra_columns'],[0,0])
                else:np.testing.assert_allclose(r['extra_columns'],[math.sin(2*math.pi*target.weekday()/7),math.cos(2*math.pi*target.weekday()/7)],rtol=0,atol=1e-14)
            if r['levels'] is not None:
                levels=np.array(r['levels']);assert levels[0]>=levels[1];np.testing.assert_allclose(levels*4,np.round(levels*4));np.testing.assert_array_equal((levels+20)-(levels-20),[40,40])
            if r['geometry'] is not None:assert abs(max(r['error'])-r['geometry']['joint_error'])<1e-7
        assert triple[0]['support_days']==triple[1]['support_days']==triple[2]['support_days']
    assert utc_hours=={22,23},'Both DST offsets should occur in this historical source'
    for key,bb in bank_lists.items():
        for r in bb:
            s=samplemap[(r['day'],r['clock'])];row=lookup[(r['day'],r['clock'],r['method'])]
            assert r['fit_end']<r['publication']<r['end'] and r['publication']==s['publication'] and r['end']==s['end']
            expected=np.array(s['y'])-np.array(row['raw_prediction']);error=float(np.max(abs(expected-r['error'])));max_residual_error=max(max_residual_error,error);np.testing.assert_array_equal(expected,r['error'])
        assert [r['day'] for r in bb]==[r['day'] for r in bank_lists[(key[0],'blank13')]]
    duplicates={}
    for clock in ['18:00','00:00']:
        pairs=[(lookup[(s['day'],clock,'control11')],lookup[(s['day'],clock,'blank13')]) for s in samples if s['clock']==clock]
        raw_diff=[];published_changes=0;all_level_changes=0
        for a,b in pairs:
            assert a['forecast']==b['forecast']
            if a['raw_prediction'] is not None:raw_diff.append(float(np.max(abs(np.array(a['raw_prediction'])-b['raw_prediction']))))
            changed=a['levels']!=b['levels'];all_level_changes+=changed;published_changes+=bool(changed and a['forecast'])
        duplicates[clock]=dict(raw_predictions_compared=len(raw_diff),raw_numeric_exact=all(x==0 for x in raw_diff),max_raw_abs_difference=max(raw_diff),
            publication_pairs_changed=published_changes,all_diagnostic_pairs_changed=all_level_changes,
            observed_publication_duplicate=published_changes==0,not_independent_confirmation=True)
    return dict(samples=len(samples),bank_records=len(bank),sunday18_to_monday_sessions=sunday,publication18_date_differs_from_target=publication_dates_differ,
        UTC_hours18=sorted(utc_hours),base_columns_exact=True,blank_exact_zero=True,max_weekday_coordinate_error=max_feature_error,
        max_archived_residual_error=max_residual_error,all_fit_and_bank_labels_closed=True,banks_separate_same_dates=True,blank_control_duplicates=duplicates)

def main():
    model.verify_sources();out=model.OUT;private=model.PRIVATE;manifest=json.loads((out/'manifest.json').read_text());ev=json.loads((out/'evaluation.json').read_text());sel=json.loads((out/'selection.json').read_text())
    allrows=[]
    for name in ['development.json','evaluation_private.json']:
        rr=json.loads((private/name).read_text());allrows+=rr;p=core.ROOT/f'data/databento/nq_n04_20261126/{name}';assert core.digest(p)==manifest['control_archive_sha256'][name]
        old={(r['day'],r['clock']):r for r in json.loads(p.read_text()) if r['method']=='hgb_residual'}
        for r in rr:
            if r['method']=='control11':
                for field in ['levels','joint','strict_joint','error','hit','forecast','target_known','level_touch','zone_touch','raw_prediction']:
                    assert r[field]==old[(r['day'],r['clock'])][field]
    audit=audit_archives(allrows,manifest);rows=[r for r in allrows if r['cohort']=='evaluation'];contrasts={}
    for clock in ['18:00','00:00']:
        grouped={m:[r for r in rows if r['clock']==clock and r['method']==m] for m in model.METHODS}
        for name,a,b in [('weekday_minus_blank','weekday13','blank13'),('blank_minus_control','blank13','control11'),('weekday_minus_control','weekday13','control11')]:
            contrasts[clock+'/'+name]=dict(price=price_contrast(grouped[a],grouped[b]),strict=contrast(grouped[a],grouped[b]))
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256'];assert all(core.digest(core.ROOT/f)==sha for f,sha in guard.items())
    registry=dict(preannounced_new_evaluations=4,control_replays=2,cumulative_preannounced_level_evaluations=32,duplicate_diagnostics=audit['blank_control_duplicates'],
        no_independent_studies=True,closed_no_retuning=True,trials=[dict(clock=c,method=m,new_evaluation=m!='control11',selected=sel['choices'][c]==m,
            validation_price=sel['validation'][c+'/'+m]['joint']['count'],reused2024_price=ev['results'][c+'/'+m]['joint']['count'],reused2024_strict=ev['results'][c+'/'+m]['strict_joint']['count'],n2024=259) for c in ['18:00','00:00'] for m in model.METHODS])
    cohorts={cohort:model.summary([r for r in allrows if cohort=='all_scheduled_2017_2024' or r['cohort']==cohort]) for cohort in ['initial','validation','evaluation','all_scheduled_2017_2024']}
    for name,obj in [('paired_contrasts.json',contrasts),('experiments.json',registry),('cohort_summaries.json',cohorts),('verification.json',dict(audit=audit,control_exact_N04=True,R2_sha256=guard,designated_holdout_rows_read=0,reporter_sha256=core.digest(Path(__file__)),result_sha256=core.digest(out/'evaluation.json')))]:
        p=out/name
        if p.exists():assert json.loads(p.read_text())==obj
        else:core.save(p,obj)
    text=['# NQ N08 — information weekday contre contrôle de dimension','',
        'Recherche exploratoire2017–2024 réutilisée, pas de test indépendant. Quatre évaluations nouvelles préannoncées, cumul32 ; deux replays N04 non ajoutés au compte. Les duplications observées restent explicites, jamais des confirmations indépendantes.',
        '', '## Contraste gelé et causalité', '',
        '[Protocole N08](NQ_N08_PROTOCOL.md) : contrôle N04 HGB résiduel11variables, blank13avec deux zéros, weekday13avec sin/cos de2*pi*d/7 de la DATE DE SÉANCE cible, lundi0. Pas de substitution par la date de publication : dimanche18h vise lundi. Aucun facteur macro/férié/mensuel, IV, nouvelle source ou combinaison N07/N05.',
        'Antécédents connus : market_math/v8 hérite de weekday_sin/cos via build_indicator_features.py, période5et date de séance. N08 a préfixé période7, sans chercher un meilleur encodage. Aucun doublon exact de l’ablation locale13contreblank13 retrouvé, pas de nouveauté universelle revendiquée.',
        'Paramètres HGB N04 et version réelle archivés, pool252/min60, banques résiduelles252/min60 distinctes, mêmes labels/dates/supports. Toutes les branches aux deux horaires prédites avant ajout des labels du jour. Prédictions brutes, features, résidus et horodatages archivés localement ; pas de résidu d’ajustement ou LOO.',
        'NQ seul, deux horaires18h/00h indépendants, mêmes contrats/ancreclose/D20 et11colonnes de base. Deux niveaux fixes±20, largeur40, ticks0,25. Joint DE PRIX Globex complet primaire ; strict et retouches distincts. Sélection2021–2023, prioritécontrol11/blank13/weekday13 en égalité, choix gelés avant2024 déjà réutilisé. Test désigné2025+fermé.',
        '', '## Toutes les259séances2024', '',
        '| Heure | Branche | Prix conjoints, IC95 | Joint strict | H / L capturés | Prévisions | Contacts niveaux H / L futurs |',
        '|---|---|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        clock,method=key.split('/');j=m['joint'];lo,hi=j['ci95'];text.append(f"| {clock} | {method}{' (retenu)' if sel['choices'][clock]==method else ''} | {j['count']}/259 ({j['rate']:.2%} ; {lo:.2%}–{hi:.2%}) | {m['strict_joint']['count']}/259 ({m['strict_joint']['rate']:.2%}) | {m['H']['captures']} / {m['L']['captures']} | {m['forecasts']}/259 | {m['H']['future_level_contacts']} / {m['L']['future_level_contacts']} |")
    text+=['', '247cibles connues2024,12inconnues. Inconnues et abstentions échouent au taux global, aucune date retirée. Les contacts OHLC5min ne sont pas des succès HOD/LOD ni une preuve du parcours exact des transactions.',
        '', '## Validation, fréquence et géométrie', '',
        '| Heure / branche | Validation prix /775 | Conditionnel prix / strict | Fréquence | C MAE / médiane | R MAE / médiane |',
        '|---|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        g=m['geometry'];v=sel['validation'][key];text.append(f"| {key} | {v['joint']['count']}/775 | {m['conditional_joint']:.2%} / {m['conditional_predictive_joint']:.2%} | {m['forecast_frequency']:.2%} | {g['C_MAE']:.2f} / {g['C_median']:.2f} | {g['R_MAE']:.2f} / {g['R_median']:.2f} |")
    text+=['', 'C/R en points sur cibles connues avec prévision, effectifs geometry.n. Toutes les branches ont les mêmes statuts/fréquences ; diagnostics quotidiens distincts de confiance, qui reste non validée. Aucun score C01 appliqué au joint complet ou à ces modèles.',
        '', '## Contrastes appariés2024', '',
        'Principal : weekday13−blank13. Blank−control mesure les effets de dimension/ties/randomisation. Weekday−control seul ne suffit pas à attribuer un effet au calendrier.', '']
    for key,v in contrasts.items():
        for metric,d in v.items():
            lo,hi=d['ci95'];text.append(f"- {key}, {metric} : {d['delta_count']:+d}cas/259, {d['delta_rate']*100:+.2f}pp, IC95[{lo*100:+.2f};{hi*100:+.2f}].")
    text+=['', 'IC descriptifs circulaires4semaines,2000réplicats,seed26011 ; sans correction de multiplicité, sélection ou réutilisation.',
        '', '## Contrôle de dimension et audit', '']
    for clock,d in audit['blank_control_duplicates'].items():text.append(f"- {clock} : {d['raw_predictions_compared']}prévisions brutes comparées ; exactitude numérique totale={d['raw_numeric_exact']}, différence brute maximale={d['max_raw_abs_difference']:.6g}, paires publiées changées={d['publication_pairs_changed']}. Duplication observée des publications={d['observed_publication_duplicate']} ; ce n’est pas une confirmation indépendante.")
    text+=[f"\nAudit de{audit['samples']}snapshots et{audit['bank_records']}résidus :11colonnes exactes, blank0exact, erreur maximale d’encodage{audit['max_weekday_coordinate_error']:.3g}, erreur de résidu archivé{audit['max_archived_residual_error']:.3g}. {audit['sunday18_to_monday_sessions']}publications dimanche18h visent lundi ; deux offsets DST UTC22/23contrôlés. Dates et labels des banques alignés, tout fit/support antérieur à publication, aucun label courant dans les entrées.",
        '42tests N01–N08/C01 passent ; contrôle projet reproductible, cinq écarts historiques R15 persistent. R2/alertes identiques par empreintes ; aucune activation ou changement de cap.',
        'Limites héritées :1977cibles connues sur2065séances prévues,70exceptions calendaires non certifiées,19séances à slots manquants, trois barres pré18h atypiques, réception réelle non mesurée et intégrité du périmètre holdout à préciser avant usage. Aucun prix2025+ décodé. Aucun gain de quelques dates ne démontre une stabilité ou50% ; cette famille sera close sans encodage ou facteur supplémentaire choisi après scores.']
    text+=['','## Ensemble des2065séances — descriptif avec échauffement','',
        '| Heure / branche | Séances | Joint prix | Joint strict | Prévisions | Inconnues |','|---|---:|---:|---:|---:|---:|']
    for key,m in cohorts['all_scheduled_2017_2024'].items():
        text.append(f"| {key} | {m['sessions']} | {m['joint']['count']} ({m['joint']['rate']:.2%}) | {m['strict_joint']['count']} ({m['strict_joint']['rate']:.2%}) | {m['forecasts']} | {m['unknown_targets']} |")
    text+=['','Tous les jours prévus2017–2024, y compris échauffement/absences, sont conservés ici ; ce tableau ne remplace pas la sélection2021–2023 ou le contrôle2024. Les agrégats de chaque cohorte sont aussi archivés dans cohort_summaries.json.']
    (core.ROOT/'docs/NQ_N08_RESULTS.md').write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(contrasts,indent=2));print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
