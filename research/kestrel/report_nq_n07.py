"""Replay weights and kernel mass independently; report the N07 negative or gain."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.special import erfc
from sklearn.ensemble import ExtraTreesRegressor
from threadpoolctl import threadpool_limits
from . import nq_n01 as core
from . import nq_n07 as model
from .nq_geometry_cases import cases
from .report_nq_n05 import price_contrast
from .complete_nq_n03 import contrast

def audit_interval(starts,width,centers,band):
    a=np.asarray(starts)[:,None];y=np.asarray(centers)[None,:];root=np.sqrt(2.)
    # Survival differences, independently of model ndtr differences.
    continuous=(erfc((a-y)/(band*root))-erfc((a+width-y)/(band*root)))/erfc(-y/(band*root))
    return np.where(y==0,(a<=0)&(a+width>=0),np.clip(continuous,0,1))

def audit_density(allrows,manifest):
    private=model.PRIVATE
    for file,sha in manifest['private_archive_sha256'].items():assert core.digest(private/file)==sha
    labels=json.loads((private/'label_archive.json').read_text());queries=json.loads((private/'query_archive.json').read_text());fits=json.loads((private/'fit_archive.json').read_text())
    lookup={(r['day'],r['method']):r for r in allrows};labelmap={r['day']:r for r in labels};cc={c['day']:c for c in cases() if c['clock']=='00:00'}
    for r in labels:
        c=cc[r['day']];assert c['target_known'] and r['end']==c['end'] and r['publication']==c['pub']<r['end']
        np.testing.assert_array_equal(r['x'],c['features']);np.testing.assert_array_equal(r['past'],c['past']);np.testing.assert_array_equal(r['full_target'],c['target']);assert r['D20']==c['scale']
        e=np.array([(c['target'][0]-c['past'][0])/c['scale'],(c['past'][1]-c['target'][1])/c['scale']]);np.testing.assert_array_equal(e,r['extensions']);assert np.all(e>=0)
    assert len({f['day'][:7] for f in fits})==len(fits)
    fitmap={f['fit_publication']:f for f in fits};forest=None;current_fit=None;max_weight_error=max_mass_error=max_gap=0.;audited=0
    with threadpool_limits(limits=1):
        for q in queries:
            c=cc[q['day']];assert set(q)=={'day','publication','features','D20','past','ready'}
            assert q['publication']==c['pub']
            if q['features'] is not None:np.testing.assert_array_equal(q['features'],c['features'])
            a=lookup[(q['day'],'uniform')];b=lookup[(q['day'],'leaf_forest')]
            assert a['forecast']==b['forecast']==q['ready'];assert a['target_known']==b['target_known']==c['target_known']
            if not q['ready']:continue
            assert q['D20']==c['scale'];np.testing.assert_array_equal(q['past'],c['past']);past=np.array(q['past']);scale=q['D20']
            assert a['model_fit_publication']==b['model_fit_publication']<=q['publication']
            fp=a['model_fit_publication'];fit=fitmap[fp]
            expected=[r for r in labels if r['end']<fp][-252:];assert fit['support_days']==[r['day'] for r in expected]
            assert fit['fit_label_end']==max(r['end'] for r in expected)<fp
            if current_fit!=fp:
                x=np.array([r['x'] for r in expected]);y=np.array([r['extensions'] for r in expected]);forest=ExtraTreesRegressor(**manifest['full_forest_params']);forest.fit(x,np.log1p(y));leaves=forest.apply(x);current_fit=fp
            qleaves=forest.apply(np.array(q['features'])[None,:])[0];wforest=np.zeros(len(y))
            for tree in range(leaves.shape[1]):
                members=np.flatnonzero(leaves[:,tree]==qleaves[tree]);assert len(members)>0;wforest[members]+=1/(leaves.shape[1]*len(members))
            wforest/=wforest.sum();manual_weights=[np.full(len(y),1/len(y)),wforest]
            for r,w in zip([a,b],manual_weights):
                err=float(np.max(abs(w-r['weights'])));max_weight_error=max(max_weight_error,err);np.testing.assert_allclose(w,r['weights'],rtol=1e-12,atol=1e-14)
            # Reuse canonical archived float weights for tick-grid replay after the independent check.
            # Otherwise harmless last-bit summation differences can flip rounding at a half tick.
            weights=[np.array(a['weights']),np.array(b['weights'])]
            starts=[]
            for dim in range(2):
                parts=[np.array([0.])]
                for w in weights:
                    ids=np.argsort(y[:,dim],kind='stable');ids=ids[w[ids]>0];cdf=np.cumsum(w[ids]);cdf[-1]=1
                    qs=np.interp(np.linspace(0,.95,24),cdf,y[ids,dim]);parts.extend([np.maximum(qs-20/scale,0),np.maximum(qs-40/scale,0)])
                starts.append(np.unique(np.concatenate(parts)))
            h=np.unique(np.maximum(np.round((past[0]+starts[0]*scale)*4)/4,past[0]));l=np.unique(np.minimum(np.round((past[1]-starts[1]*scale)*4)/4,past[1]))
            for r,w in zip([a,b],weights):
                assert r['support_days']==fit['support_days'];assert r['support_sha256']==hashlib.sha256(json.dumps(fit['support_days'],separators=(',',':')).encode()).hexdigest()
                assert r['candidate_shape']==[len(h),len(l)]
                avg=np.average(y,axis=0,weights=w);sd=np.sqrt(np.average((y-avg)**2,axis=0,weights=w));neff=1/(w@w);band=np.maximum(sd/neff**(1/6),.25/scale)
                np.testing.assert_allclose(band,r['bandwidth_D20'],rtol=1e-12,atol=1e-14);assert abs(neff-r['effective_support'])<1e-9
                hm=audit_interval((h-past[0])/scale,40/scale,y[:,0],band[0]);lm=audit_interval((past[1]-l)/scale,40/scale,y[:,1],band[1])
                scores=np.einsum('ki,i,li->kl',hm,w,lm,optimize=True)
                zones=np.array(r['zones']);levels=np.array(r['levels']);np.testing.assert_array_equal(zones[:,1]-zones[:,0],[40,40]);np.testing.assert_array_equal(zones.mean(axis=1),levels)
                np.testing.assert_allclose(zones*4,np.round(zones*4));assert zones[0,0]>=past[0] and zones[1,1]<=past[1] and levels[0]>=levels[1]
                ih=np.flatnonzero(h==zones[0,0]);il=np.flatnonzero(l==zones[1,1]);assert len(ih)==len(il)==1
                selected=float(scores[ih[0],il[0]]);error=abs(selected-r['training_concentration']);gap=float(scores.max()-selected)
                max_mass_error=max(max_mass_error,error);max_gap=max(max_gap,gap);assert error<1e-10 and gap<1e-10
                state=(y[:,0]>0).astype(int)+2*(y[:,1]>0).astype(int);state_mass=np.array([w[state==k].sum() for k in range(4)]);np.testing.assert_allclose(state_mass,r['state_weights'],atol=1e-12)
                if r['geometry'] is not None:assert abs(max(r['error'])-r['geometry']['joint_error'])<1e-7
            audited+=1
    return dict(labels_reconstructed=len(labels),monthly_fits_rebuilt=len(fits),queries_audited=audited,max_leaf_weight_error=max_weight_error,
        max_kernel_mass_error=max_mass_error,max_candidate_optimum_gap=max_gap,same_support_candidates=True,all_labels_closed_before_fit=True,
        current_query_contains_no_final_label=True,implementation_disclosure='ExtraTrees fitting shared; weights manually checked; canonical archived float weights used for tick-grid replay; support chronology, survival integrals and paired mass reconstruction separate')

def main():
    model.verify_sources();out=model.OUT;private=model.PRIVATE;manifest=json.loads((out/'manifest.json').read_text());ev=json.loads((out/'evaluation.json').read_text());selection=json.loads((out/'selection.json').read_text())
    allrows=json.loads((private/'development.json').read_text())+json.loads((private/'evaluation_private.json').read_text());audit=audit_density(allrows,manifest);rows=[r for r in allrows if r['cohort']=='evaluation']
    uniform=[r for r in rows if r['method']=='uniform'];forest=[r for r in rows if r['method']=='leaf_forest'];old=[r for r in json.loads((core.ROOT/'data/databento/nq_n04_20261126/evaluation_private.json').read_text()) if r['clock']=='00:00' and r['method']=='hgb_residual']
    contrasts={'forest_minus_uniform':dict(price=price_contrast(forest,uniform),strict=contrast(forest,uniform))}
    for name,rr in [('uniform',uniform),('leaf_forest',forest)]:
        assert [r['day'] for r in rr]==[r['day'] for r in old]
        contrasts[name+'_minus_N04']=dict(price=price_contrast(rr,old),strict=contrast(rr,old))
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256'];assert all(core.digest(core.ROOT/f)==sha for f,sha in guard.items())
    registry=dict(local_distinct_level_comparisons_cumulative=28,new_methods=2,clock='00:00',no_18h_variants=True,closed_no_retuning=True,
        trials=[dict(method=m,selected=selection['choices']['00:00']==m,validation_price=selection['validation']['00:00/'+m]['joint']['count'],reused2024_price=ev['results']['00:00/'+m]['joint']['count'],reused2024_strict=ev['results']['00:00/'+m]['strict_joint']['count'],n2024=259) for m in model.METHODS])
    for name,obj in [('paired_contrasts.json',contrasts),('experiments.json',registry),('verification.json',dict(audit=audit,R2_sha256=guard,designated_holdout_rows_read=0,reporter_sha256=core.digest(Path(__file__)),result_sha256=core.digest(out/'evaluation.json')))]:
        p=out/name
        if p.exists():assert json.loads(p.read_text())==obj
        else:core.save(p,obj)
    baseline=json.loads((core.ROOT/'research/kestrel/nq_n04_20261126/evaluation.json').read_text())['results']['00:00/hgb_residual']
    text=['# NQ N07 — loi jointe directe, minuit uniquement','',
        'Recherche exploratoire sur2017–2024 déjà réutilisé ; aucun test indépendant, aucune confiance live ou production. Deux nouvelles méthodes àminuit, cumul28comparaisons locales. Le protocole18h historique demeure conservé.',
        '', '## Protocole et antécédents', '',
        '[Gel N07](NQ_N07_PROTOCOL.md) : mêmes11variables N04, contrats/ancreclose et D20 réel, médiane20des ranges, pas un ATR. Excursions historiques complètes au-delà des extrêmes connus àminuit, zéros exacts conservés comme atomes. Pool252au fit, minimum60,92supports/fits mensuels figés ; pas de voisinage sous180, de nouvelle source ou d’IV/Kestrel/Quant/Josh.',
        'Source explicitement EXP-20261125-022 (smooth_v12), gel0806399ff065a3000aca66bdce4927931abfd9c0, pas density_pool_v21(EXP030). Sources/config/protocole lus au commit et empreintes archivées. Leurs caps W1/W2 et cohortes ne sont pas les résultats de notre largeur40. Aucune nouveauté universelle revendiquée.',
        'Uniforme et forêt utilisent les mêmes paires/supports et candidats. Poids=proportions de partage de feuille ExtraTrees128 ; noyaux tronqués>=0, exact zéro atomique, Scott2D pondéré et floor0,25/D20. Masse=sum_i w_i*mH_i*mL_i, jamais produit des marginales. Les poids modifient aussi la bande ; contraste poids+Scott, pas poids seuls. Candidats=union préfixée de leurs quantiles24 ; l’uniforme bénéficie aussi de cette grille commune. Recherche approchée, pas optimum continu garanti.',
        'Une zone40par côté, bords et centres aux ticks0,25, niveaux immuables, H>=L. Choix2021–2023 sur joint DE PRIX Globex complet, gel avant agrégation2024. Les captures d’extrêmes déjà formés sont séparées des anticipations strictes et retouches.',
        '', '## Toutes les259séances2024', '',
        '| Méthode minuit | Joint prix, IC95 descriptif | Joint strict | H / L capturés | Prévisions | Contacts niveaux H / L futurs |',
        '|---|---:|---:|---:|---:|---:|']
    for method,m in [('N04 historique',baseline)]+[(m,ev['results']['00:00/'+m]) for m in model.METHODS]:
        j=m['joint'];lo,hi=j['ci95'];text.append(f"| {method}{' (retenu N07)' if method==selection['choices']['00:00'] else ''} | {j['count']}/259 ({j['rate']:.2%} ; {lo:.2%}–{hi:.2%}) | {m['strict_joint']['count']}/259 ({m['strict_joint']['rate']:.2%}) | {m['H']['captures']} / {m['L']['captures']} | {m['forecasts']}/259 | {m['H']['future_level_contacts']} / {m['L']['future_level_contacts']} |")
    text+=['', '247cibles connues,12inconnues2024 ; une abstention de contexte manquant. Toutes les dates sont conservées. Reconnaître un prix complet déjà formé n’est pas anticiper son prix ou garantir un retour au centre du niveau.',
        '', '## Validation, erreurs et paramètres de distribution', '',
        '| Méthode | Validation prix /775 | Conditionnel prix / strict | Fréquence | C MAE / médiane | R MAE / médiane | neff médian | Bande D20 médiane H / L |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for method in model.METHODS:
        m=ev['results']['00:00/'+method];g=m['geometry'];d=m['density'];v=selection['validation']['00:00/'+method]
        text.append(f"| {method} | {v['joint']['count']}/775 | {m['conditional_joint']:.2%} / {m['conditional_predictive_joint']:.2%} | {m['forecast_frequency']:.2%} | {g['C_MAE']:.2f} / {g['C_median']:.2f} | {g['R_MAE']:.2f} / {g['R_median']:.2f} | {d['neff_quantiles'][1]:.2f} | {d['bandwidth_D20_quantiles'][1][0]:.5f} / {d['bandwidth_D20_quantiles'][1][1]:.5f} |")
    text+=['', 'C/R en points sur cibles connues avec prévision, effectifs geometry.n. Les masses de noyaux ne sont pas des probabilités calibrées. Supports et bandes détaillés dans les agrégats ; échauffement commun, aucune date retirée. C01 ciblait strict_joint d’autres modèles et ne valide rien ici.',
        '', '## Contrastes appariés2024', '']
    for key,v in contrasts.items():
        for metric,d in v.items():
            lo,hi=d['ci95'];text.append(f"- {key}, {metric} : {d['delta_count']:+d}cas/259, {d['delta_rate']*100:+.2f}pp, IC95[{lo*100:+.2f};{hi*100:+.2f}].")
    text+=['', 'IC descriptifs4semaines/2000réplicats/seed26011, sans correction de sélection, multiplicité ou développement réutilisé. Forêt−uniforme est le contraste interne ; N04 est un repère changeant aussi la représentation et le lissage.',
        '', '## Audit et limites', '',
        f"Audit de{audit['labels_reconstructed']}labels et{audit['queries_audited']}requêtes :92fits reconstruits sur le seul passé clôturé ; accumulation manuelle des poids de feuilles, intégrales par différences de survie erfc, et somme des produits appariés. Erreur maximale poids{audit['max_leaf_weight_error']:.3g}, masse{audit['max_kernel_mass_error']:.3g}, gap d’optimum sur grille commune{audit['max_candidate_optimum_gap']:.3g}. L’estimateur ExtraTrees lui-même est partagé, pas réimplémenté indépendamment. Supports/chronologie/calcul des poids et intégrales sont contrôlés séparément.",
        '38tests N01–N07/C01 passent, dont poison des labels finaux courants, zéro/quad, dépendance appariée, support/ticks/immutabilité. Contrôle projet reproductible ; cinq écarts R15 historiques persistent. R2/alertes identiques par empreintes, aucun cap modifié ni source du laboratoire écrasée.',
        '1977cibles connues/2065séances prévues, calendrier partiellement certifié (70exceptions),19séances à slots manquants, trois barres pré18h atypiques et réception réelle non mesurée. Le périmètre d’intégrité du holdout reste à auditer avant tout futur usage ; aucun prix2025+ décodé ici. Atomes et forêt n’ajoutent aucune information nouvelle, la forme de lissage et la grille restent des approximations ; pas d’impossibilité universelle déduite d’un échec de ce lot.']
    (core.ROOT/'docs/NQ_N07_RESULTS.md').write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(contrasts,indent=2));print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
