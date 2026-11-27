"""Independent scale-fit reconstruction and complete N05 aggregate report."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_n05 as model
from .complete_nq_n03 import contrast

def price_contrast(a,b):
    return contrast([{**r,'strict_joint':r['joint']} for r in a],[{**r,'strict_joint':r['joint']} for r in b])

def energy_contrast(a,b):
    a=sorted(a,key=lambda r:r['day']);b=sorted(b,key=lambda r:r['day']);assert [r['day'] for r in a]==[r['day'] for r in b]
    weeks={};ids=[];valid=[];delta=[]
    for x,y in zip(a,b):
        iso=pd.Timestamp(x['day']).isocalendar();key=(iso.year,iso.week)
        if key not in weeks:weeks[key]=len(weeks)
        ids.append(weeks[key]);ok=x['energy_score'] is not None and y['energy_score'] is not None;valid.append(ok)
        delta.append(x['energy_score']-y['energy_score'] if ok else 0.)
    nw=len(weeks);rng=np.random.default_rng(26011);boot=((rng.integers(nw,size=(2000,(nw+3)//4))[:,:,None]+np.arange(4))%nw).reshape(2000,-1)[:,:nw]
    num=np.bincount(ids,weights=delta,minlength=nw)[boot].sum(axis=1);den=np.bincount(ids,weights=valid,minlength=nw)[boot].sum(axis=1)
    return dict(n=int(sum(valid)),mean_delta=float(sum(delta)/sum(valid)),ci95=np.quantile(num[den>0]/den[den>0],[.025,.975]).tolist(),lower_is_better=True)

def independent_scales(archive):
    counts={};maximum=0.
    for clock in ['18:00','00:00']:
        h=[];nf=0
        for r in [r for r in archive if r['clock']==clock]:
            assert r['stage1_fit_end']<r['publication']<r['end'];past=h[-252:]
            assert all(p['end']<r['publication'] for p in past)
            if len(past)<60:assert r['scale_at_publication'] is None
            else:
                # Audit uses augmented least squares, not the model's centred normal equations.
                xx=np.array([p['x'] for p in past]);mu=np.mean(xx,axis=0);sd=np.std(xx,axis=0);sd[sd<1e-9]=1
                design=np.column_stack([np.ones(len(xx)),(xx-mu)/sd]);penalty=np.diag(np.r_[0.,np.repeat(np.sqrt(10.),11)])
                target=np.log(np.maximum(np.abs([p['error'] for p in past]),.01));coef=np.linalg.lstsq(np.vstack([design,penalty]),np.vstack([target,np.zeros((12,2))]),rcond=None)[0]
                raw=np.r_[1.,(np.array(r['x'])-mu)/sd]@coef;scale=np.exp(np.clip(raw,np.log(.05),np.log(2.)))
                err=float(np.max(abs(scale-r['scale_at_publication'])));maximum=max(maximum,err)
                np.testing.assert_allclose(scale,r['scale_at_publication'],atol=1e-10,rtol=1e-10)
                assert r['scale_fit_end']==past[-1]['end']<r['publication']
                np.testing.assert_array_equal(np.array(r['error'])/r['scale_at_publication'],r['standardized_error']);nf+=1
            h.append(r)
        counts[clock]=dict(errors=len(h),scales_reconstructed=nf)
    return dict(counts=counts,max_scale_reconstruction_error=maximum,method='independent_augmented_least_squares_same_closed_inputs_no_future_scaler')

def main():
    model.verify_sources();out=model.OUT;private=model.PRIVATE;ev=json.loads((out/'evaluation.json').read_text());sel=json.loads((out/'selection.json').read_text())
    manifest=json.loads((out/'manifest.json').read_text());archive=json.loads((private/'scale_archive.json').read_text());assert core.digest(private/'scale_archive.json')==manifest['scale_archive_sha256']
    reconstructed=independent_scales(archive)
    diagnostic=json.loads((private/'prequential_stage1_errors.json').read_text());diag={(r['day'],r['clock']):r for r in diagnostic}
    for r in archive:
        d=diag[(r['day'],r['clock'])];np.testing.assert_array_equal(r['error'],d['error']);np.testing.assert_array_equal(r['x'],d['features'])
        assert r['stage1_fit_end']==d['stage1_fit_end'] and r['end']==d['label_end']
    allrows=[];original={}
    for name in ['development.json','evaluation_private.json']:
        r=json.loads((private/name).read_text());allrows+=r
        p=core.ROOT/f'data/databento/nq_n04_20261126/{name}';assert core.digest(p)==manifest['stage1_archive_sha256'][name]
        old={(x['day'],x['clock']):x for x in json.loads(p.read_text()) if x['method']=='hgb_residual'}
        for i in range(0,len(r),2):
            a,b=r[i:i+2];base=old[(a['day'],a['clock'])]
            assert a['raw_prediction']==b['raw_prediction']==base['raw_prediction']
            assert a['support_days']==b['support_days'];assert a['forecast']==b['forecast']==base['forecast']
            for key in ['levels','joint','strict_joint','forecast','target_known','hit','error','level_touch','zone_touch','both_future','first_H_future','first_L_future','boundary']:
                assert a[key]==base[key],(a['day'],key)
            if b['dispersion_mode']=='identity_warmup_control':assert a['levels']==b['levels']
            for x in [a,b]:
                pub=core.epoch_seconds([x['publication_utc']])[0]
                for key in ['max_fit_label_end','max_residual_label_end','scale_fit_end']:
                    assert x[key] is None or x[key]<pub
                if x['levels'] is not None:
                    levels=np.array(x['levels']);assert levels[0]>=levels[1];np.testing.assert_allclose(levels/.25,np.round(levels/.25))
                if x['geometry'] is not None:assert abs(max(x['error'])-x['geometry']['joint_error'])<1e-7
        original.update(old)
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256'];assert all(core.digest(core.ROOT/f)==sha for f,sha in guard.items())
    rows=[r for r in allrows if r['cohort']=='evaluation'];n03=json.loads((core.ROOT/'data/databento/nq_n03_20261126/evaluation_private.json').read_text());contrasts={}
    for clock in ['18:00','00:00']:
        aa=[r for r in rows if r['clock']==clock and r['method']=='conditional_scale'];bb=[r for r in rows if r['clock']==clock and r['method']=='hgb_residual_control']
        contrasts[clock+'/conditional_minus_N04']=dict(price=price_contrast(aa,bb),strict=contrast(aa,bb),energy=energy_contrast(aa,bb))
        cc=[r for r in n03 if r['clock']==clock and r['method']=='ridge_path_residual']
        contrasts[clock+'/conditional_minus_N03path']=dict(price=price_contrast(aa,cc),strict=contrast(aa,cc))
    registry=dict(closed_no_retuning=True,new_distinct_level_comparisons=2,control_replays=2,identity_plumbing_tests_not_attempts=True,local_distinct_level_comparisons_cumulative=24,parallel_registry_reviewed_through=56,
        trials=[dict(clock=c,method=m,is_new_rule=m=='conditional_scale',selected=sel['choices'][c]==m,validation_price=sel['validation'][c+'/'+m]['joint']['count'],
            reused2024_price=ev['results'][c+'/'+m]['joint']['count'],reused2024_strict=ev['results'][c+'/'+m]['strict_joint']['count'],n2024=259) for c in ['18:00','00:00'] for m in model.METHODS])
    verification=dict(all_ledger_rows=len(allrows),same_first_stage_raw_predictions=True,control_exact_N04_all_dates=True,support_dates_equal=True,
        all_labels_closed_for_both_stages=True,historical_standardized_residuals_unchanged=True,independent_scale_reconstruction=reconstructed,
        R2_sha256=guard,ordered_tick_aligned=True,CR_identity=True,designated_holdout_rows_read=0,reporter_sha256=core.digest(Path(__file__)),result_sha256=core.digest(out/'evaluation.json'))
    for name,obj in [('paired_contrasts.json',contrasts),('experiments.json',registry),('verification.json',verification)]:
        p=out/name
        if p.exists():assert json.loads(p.read_text())==obj
        else:core.save(p,obj)
    text=['# NQ N05 — dispersion conditionnelle doublement préquentielle','',
        'Recherche exploratoire2017–2024 réutilisée ; aucun test indépendant, aucune production. Deux nouvelles variantes distinctes, deux replays de contrôle non comptés comme essais nouveaux ; cumul24comparaisons de niveaux.',
        '', '## Hypothèse et protocole', '',
        '[Gel N05](NQ_N05_PROTOCOL.md). Centres bruts C/logR N04 conservés exactement. Une ridge régularisée de log-erreur absolue préquentielle prédit deux échelles positives ; chaque résidu historique reste divisé par l’échelle connue à SA publication, puis multiplié par l’échelle courante. Les252dates/poids du contrôle restent identiques. Aucun normalisateur réajusté rétrospectivement.',
        'Même11variables, mêmes contrats/ancres/disponibilités, mêmes séances, cible HOD/LOD Globex complète aux deux horaires indépendants18h/00h NY. Deux zones fixes±20, tick0,25, R>0 et H>=L. Aucun GC/Kestrel, aucune activation. Test désigné2025+ fermé.',
        'La sélection2021–2023 porte explicitement sur le conjoint DE PRIX complet, pas sur le strict anticipé ; égalité contrôle prioritaire, gel avant agrégation2024 déjà consulté. Les anticipations strictes et contacts futurs restent séparés, sans crédit prédictif pour un extrême déjà réalisé.',
        '', '## Diagnostic préalable — aucune sélection de séances', '',
        'Sur749cibles connues prévues2021–2023 à18h, C/D MAE passe de0,247 à0,407 entre quartiles extrêmes de RV connue (187/188séances, ratio1,65). LogR ratio0,90 ; àminuit C/D ratio1,10. Les relations sont modestes et hétérogènes. Tous les variables/cohortes/effectifs figurent dans diagnostic.json ; bins rétrospectifs, adaptatifs sur le développement réutilisé, jamais des sous-groupes de succès sélectionnés.',
        'Déduplication : EXP023hourly/v13 et034rectangle/v26, residual/v23(EXP031), future_transport/v34(EXP042),047biais conditionnel et051transport local LOO ont été consultés, registre jusqu’à056. N05 ajoute une échelle préquentielle historiquement archivée aux mêmes centres et résidus N04 ; il ne revendique pas d’inventer le transport. Caps/cohortes du laboratoire différents, pas de comparaison brute.',
        '', '## Résultats2024 — toutes les259séances', '',
        '| Heure | Variante | Joint prix, IC95 | Joint anticipé | H / L capturés | Prévisions | Contacts niveau H / L futurs |',
        '|---|---|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        clock,method=key.split('/');j=m['joint'];lo,hi=j['ci95']
        text.append(f"| {clock} | {method}{' (retenu)' if sel['choices'][clock]==method else ''} | {j['count']}/259 ({j['rate']:.2%} ; {lo:.2%}–{hi:.2%}) | {m['strict_joint']['count']}/259 ({m['strict_joint']['rate']:.2%}) | {m['H']['captures']} / {m['L']['captures']} | {m['forecasts']}/259 | {m['H']['future_level_contacts']} / {m['L']['future_level_contacts']} |")
    text+=['', '2024 contient247cibles connues et12inconnues ; inconnues et abstentions échouent au taux global. Les contacts sont compatibles avec les OHLC5min strictement après la bougie frontière, pas un chemin exact de transactions.',
        '', '## Géométrie, fréquence et distribution', '',
        '| Heure / variante | Validation prix /775 | Conditionnel prix / strict | Fréquence | Repli identité / activation | C MAE / médiane | R MAE / médiane | Energy score |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for key,m in ev['results'].items():
        g=m['geometry'];v=sel['validation'][key]
        text.append(f"| {key} | {v['joint']['count']}/775 | {m['conditional_joint']:.2%} / {m['conditional_predictive_joint']:.2%} | {m['forecast_frequency']:.2%} | {m['identity_warmup']} / {m['active_scale']} | {g['C_MAE']:.2f} / {g['C_median']:.2f} | {g['R_MAE']:.2f} / {g['R_median']:.2f} | {m['energy']['mean']:.6f} (n={m['energy']['n']}) |")
    text+=['', 'C/R en points sur les cibles connues avec prévision ; energy score sans dimension sur (C/D,logR) après projection physique, plus bas préférable. Un meilleur score de distribution ne remplace pas une meilleure couverture des zones fixes. Aucune concentration interne n’est présentée comme une probabilité calibrée.',
        '', '## Contrastes appariés2024', '']
    for key,v in contrasts.items():
        for metric in ['price','strict']:
            d=v[metric];lo,hi=d['ci95'];text.append(f"- {key}, {metric} : {d['delta_count']:+d}cas/259, {d['delta_rate']*100:+.2f}pp, IC95[{lo*100:+.2f};{hi*100:+.2f}].")
        if 'energy' in v:
            d=v['energy'];lo,hi=d['ci95'];text.append(f"- {key}, energy : delta{d['mean_delta']:+.6f}, IC95[{lo:+.6f};{hi:+.6f}], n={d['n']}cibles connues communes.")
    text+=['', 'IC descriptifs circulaires4semaines,2000réplicats,seed26011, sans correction de multiplicité ou réutilisation. Aucun retrait des séances difficiles.',
        '', '## Audit indépendant et limites', '',
        f"Toutes les lignes du contrôle reproduisent N04, prévisions brutes et supports appariés identiques. Reconstruction indépendante des échelles par moindres carrés augmentés (et non les équations normales du modèle) : erreur maximale{reconstructed['max_scale_reconstruction_error']:.3g}. Les erreurs standardisées archivées sont exactement erreur/échelle historique. Les horodatages des deux étages précèdent leur publication ; labels des supports clôturés avant utilisation.",
        'Le repli copie N04 tant qu’une échelle historique manque dans le support252courant. Il conserve fréquence et dénominateur ; il n’est pas un gain nouveau. Les effectifs par cohorte, activations des gardes fixes0,05/2, et repli figurent dans les agrégats et journaux privés.',
        '1977cibles connues sur2065séances prévues.70exceptions calendaires non certifiées,19séances à slots manquants, trois barres pré18h atypiques, réception réelle non mesurée, périmètre d’intégrité du holdout à préciser. Aucun prix2025+ décodé. La dispersion n’ajoute aucune information nouvelle et suppose une forme standardisée relativement stable ; dépendance/asymétrie conditionnelle complète non modélisée. Les résidus signés ne sont pas recentrés : leurs échelles peuvent donc aussi modifier la moyenne des scénarios si leur biais est non nul. Le centre brut N04 reste fixe ; ce contraste n’isole pas uniquement une variance à moyenne de distribution imposée constante.',
        '28tests N01–N05/C01 passent ; contrôle projet reproductible. Les cinq écarts R15 historiques persistent. Empreintes R2/alertes identiques, aucune production. C01 reste un diagnostic non exploitable ; aucun nouveau seuil de confiance.',
        '', '## Prochaine hypothèse à auditer', '',
        'Si aucun gain robuste n’apparaît, dédupliquer puis geler une petite famille d’information sur plusieurs séances clôturées : D5/D20, amplitude précédente/D20, sommes des close-open de5 et20séances normalisées parD20. Chaque close-open doit appartenir à son propre contrat ; aucun prix soustrait à travers un rollover brut. Cette piste est distincte de la dispersion N05 et ne sera pas combinée rétrospectivement pour choisir le meilleur score. Aucun réglage supplémentaire de N05.']
    (core.ROOT/'docs/NQ_N05_RESULTS.md').write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(contrasts,indent=2));print(json.dumps(reconstructed,indent=2))

if __name__=='__main__':main()
