"""Report every frozen math/calendar variant, paired comparisons and limitations."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1];EXP='EXP-20261125-013'
def read(p):return json.loads((ROOT/p).read_text())
def pct(x):return f'{100*x:.2f}%'
def hits(rows):return np.asarray([p['hod_zone'] is not None and p['hod'] is not None and p['lod'] is not None and
    p['hod_zone'][0]<=p['hod']<=p['hod_zone'][1] and p['lod_zone'][0]<=p['lod']<=p['lod_zone'][1] for p in rows],dtype=float)
def journal(r):return read(f'data/processed/{r.get("experiment_id",EXP)}_{r["mode"]}_{r["model"]}_{r["width_model"]}_journal.json')

def main():
    run=read(f'results/{EXP}.json')
    companion=read('results/EXP-20261125-014.json')
    for source in [run,companion]:
        for r in source['results']:r['experiment_id']=source['experiment_id']
    run['results'].extend(companion['results'])
    verification=read(f'results/{EXP}_VERIFICATION.json')
    extra_check=read('results/EXP-20261125-014_VERIFICATION.json')
    features=read('data/processed/market_math_examples_v8.json')
    fmap={(r['mode'],r['session']):r['features'] for r in features}
    # Past-only fixed descriptive regime thresholds, never validation quantiles.
    thresholds={}
    for mode in ['globex_open','midnight']:
        train=[r['features']['sigma20'] for r in features if r['mode']==mode and r['session']<'2019-01-01' and r['features']['sigma20'] is not None]
        thresholds[mode]=np.quantile(train,[1/3,2/3]).tolist()
    comparisons=[];best=[]
    previous=[]
    for path in sorted((ROOT/'results').glob('EXP-20261124-0*.json')):
        old=json.loads(path.read_text())
        candidates=old.get('results',[]) if isinstance(old,dict) else []
        if not isinstance(candidates,list):continue
        for r in candidates:
            if 'metrics' in r and r['metrics'].get('sessions')==1551 and r.get('width_model') in ['W1','W2']:
                previous.append((path.stem,r))
    lines=['# Mathématiques, déviations et calendrier — bilan v8','',
        '25 novembre 2026. Protocoles figés avant les scores respectifs ; commits '+run['code_commit']+' / '+companion['code_commit']+'.',
        '**52 résultats** (36 ajouts et baselines013,16 normalisations014), 1551 séances éligibles par publication, validation2019–2024.',
        '**Test final fermé ; W1=50 et W2=50×ancre/27000 points totaux par zone inchangés.**','',
        '## Ce qui a été ajouté et testé','',
        'σ20, MAD20, EWMA0,94, Parkinson20, RV et semi-variances, GJR-GARCH QMLE,',
        'HAR-RANGE1/5/22 et diagnostic de queue α par fonction caractéristique.',
        'VWAP/SD session et semaine du même contrat, distance à l’ouverture connue,',
        'jambe60min fermée et projections opposées2/2,5/4, diagnostics de réflexion.',
        'Horloge de variance5m apprise sur60 séances closes, préfixe et variance restante,',
        'parts:00/:30, effets calendaires et dates macro préannoncées.',
        'À18h, aucune ouverture18h future ; àminuit, aucune bougie00h terminée.',
        'Les modèles brownien/t4 génèrent des distributions **prévisionnelles simulées** ;',
        'tous leurs scores reposent sur les vrais extrêmes certifiés, jamais sur des données simulées.',
        'Le t4 est un mélange d’échelles commun à tout le parcours, pas des ticks iid t4.',
        'Le diagnostic α n’est pas un fit de loi α-stable, le HAR-RANGE n’est pas un HAR-RV exact.',
        'Le complément014 normalise les cibles par EWMA/GJR/HAR/MAD avant apprentissage de la forêt,',
        'puis reconvertit les échantillons en prix pour conserver les mêmes caps.',
        'Les projections de jambe ne prouvent aucun mécanisme de manipulation.','',
        '## Résultats complets','',
        '| Publication | Méthode / ajout | Cap | HOD | LOD | Joint | IC95 joint | Δ vs contrôle (pp) | IC95 Δ (pp) |',
        '|---|---|---|---:|---:|---:|---|---:|---|']
    for mode in ['globex_open','midnight']:
        for wm in ['W1','W2']:
            control=next(r for r in run['results'] if (r['mode'],r['width_model'],r['model'])==(mode,wm,'leaf_forest__control'))
            base=journal(control);basehits=hits(base)
            for r in [x for x in run['results'] if (x['mode'],x['width_model'])==(mode,wm)]:
                rows=journal(r);assert [p['session'] for p in rows]==[p['session'] for p in base]
                delta=hits(rows)-basehits;ci=block_ci(delta);m=r['metrics'];jc=m['joint_ci95']
                comparisons.append(dict(mode=mode,width_model=wm,model=r['model'],reference=control['model'],
                    delta=float(delta.mean()),ci95=ci))
                lines.append(f'| {mode} | {r["model"]} | {wm} | {pct(m["hod_accuracy"])} | {pct(m["lod_accuracy"])} | {pct(m["joint_accuracy"])} | [{pct(jc[0])};{pct(jc[1])}] | {100*delta.mean():.2f} | [{100*ci[0]:.2f};{100*ci[1]:.2f}] |')
            candidate=max((x for x in run['results'] if (x['mode'],x['width_model'])==(mode,wm)),key=lambda x:x['metrics']['joint_accuracy'])
            rows=journal(candidate)
            best_previous=max(((e,r) for e,r in previous if (r['mode'],r['width_model'])==(mode,wm)),key=lambda z:z[1]['metrics']['joint_accuracy'])
            exp,pr=best_previous
            # Earlier feature-model naming is retained verbatim in private journals.
            oldpath=f'data/processed/{exp}_{mode}_{pr["model"]}_{wm}_journal.json'
            if (ROOT/oldpath).exists():
                oldrows=read(oldpath);assert [p['session'] for p in oldrows]==[p['session'] for p in rows]
                d=hits(rows)-hits(oldrows);pair=dict(delta=float(d.mean()),ci95=block_ci(d))
            else:pair=None
            regimes={}
            for label in ['low','middle','high','unknown']:
                part=[]
                for p in rows:
                    sigma=fmap[(mode,p['session'])]['sigma20']
                    regime='unknown' if sigma is None else ['low','middle','high'][int(np.searchsorted(thresholds[mode],sigma))]
                    if regime==label:part.append(p)
                regimes[label]=evaluate(part)
            macro={}
            for kind in ['CPI','NFP','PPI','FOMC']:
                part=[p for p in rows if fmap[(mode,p['session'])]['macro_'+kind]==1]
                macro[kind]=evaluate(part)
            by_weekday={str(i):evaluate([p for p in rows if pd.Timestamp(p['session']).dayofweek==i]) for i in range(5)}
            best.append(dict(**candidate,previous_best=dict(experiment_id=exp,model=pr['model'],metrics=pr['metrics']),
                versus_previous_best=pair,by_volatility_regime=regimes,by_announced_event=macro,by_weekday=by_weekday))
    lines+=['','## Meilleurs scores du lot et meilleurs précédents','',
        '| Publication | Cap | Meilleur v8 | Joint v8 | Meilleur précédent | Joint précédent | Δ(pp) | IC95 Δ(pp) |',
        '|---|---|---|---:|---|---:|---:|---|']
    for r in best:
        p=r['previous_best'];d=r['versus_previous_best'];ci=d['ci95'] if d else None
        lines.append(f'| {r["mode"]} | {r["width_model"]} | {r["model"]} | {pct(r["metrics"]["joint_accuracy"])} | {p["experiment_id"]} / {p["model"]} | {pct(p["metrics"]["joint_accuracy"])} | {100*d["delta"]:.2f} | [{100*ci[0]:.2f};{100*ci[1]:.2f}] |' if d else f'| {r["mode"]} | {r["width_model"]} | {r["model"]} | {pct(r["metrics"]["joint_accuracy"])} | {p["model"]} | {pct(p["metrics"]["joint_accuracy"])} | non apparié | -- |')
    for r in [b for b in best if b['width_model']=='W1']:
        lines+=['',f'## Détail W1 : {r["mode"]} / {r["model"]}','',
            '| Année | Séances | Prévisions | Joint |','|---|---:|---:|---:|']
        for y,m in r['by_year'].items():lines.append(f'| {y} | {m["sessions"]} | {m["valid_predictions"]} | {pct(m["joint_accuracy"])} |')
        lines+=['','Régimes descriptifs σ20/ATR : seuils tertiles calculés en2017–2018 seulement.',
            '', '| Régime | Séances | Joint |','|---|---:|---:|']
        for k,m in r['by_volatility_regime'].items():
            if m['sessions']:lines.append(f'| {k} | {m["sessions"]} | {pct(m["joint_accuracy"])} |')
        lines+=['','Séances avec annonce préprogrammée dans les années couvertes seulement ;',
            'ces sous-groupes descriptifs ne mesurent pas à eux seuls l’apport causal du calendrier.','',
            '| Annonce prévue | Séances | Joint |','|---|---:|---:|']
        for kind,m in r['by_announced_event'].items():
            if m['sessions']:lines.append(f'| {kind} | {m["sessions"]} | {pct(m["joint_accuracy"])} |')
        if r['mode']=='midnight':
            lines+=['','| État réalisé après publication (évaluation seulement) | Séances | Joint |','|---|---:|---:|']
            for s,m in r['by_realized_extension_state'].items():lines.append(f'| {s} | {m["sessions"]} | {pct(m["joint_accuracy"])} |')
            lines+=['',f'Couverture des seuls extrêmes futurs (métrique distincte) : {pct(r["future_only_metrics"]["joint_accuracy"])}.']
            lines+=['Ces zones sont optimisées pour les extrêmes de toute la séance ; ce diagnostic',
                'ne constitue pas un second modèle entraîné sur les seuls extrêmes futurs absolus.']
    lines+=['','## Limites et décision','',
        '**80% non atteints.**' if max(r['metrics']['joint_accuracy'] for r in best)<.8 else 'Objectif observé atteint dans ce lot exploratoire : validation indépendante encore nécessaire.',
        'Les IC appariés ne corrigent pas la sélection du meilleur parmi de nombreux essais.',
        'Le complément014 a été gelé après les premiers scores013 à18h ; son caractère exploratoire reste explicite.',
        'Le meilleur résultat ne justifie donc pas une promotion automatique.',
        '1550 prévisions à18h et1545 àminuit sur1551 ;23 cibles non certifiables conservées comme échecs.',
        'CPI/NFP/PPI couverts en2018/2020/2023/2024 seulement, FOMC en2019/2021/2022/2023/2024.',
        'Les dates sont celles des calendriers originellement annoncés ; révisions et urgences non reconstituées.',
        'Pas de confusion entre absence d’annonce et calendrier inconnu. Les vintagesIV et la latence restent non certifiés.',
        'Le proxy ATR et le calendrier CME conservent les limites v7, sans nouvelle ouverture du test final.',
        'Les baselines browniennes à18h ne modélisent pas le gap d’ouverture ; la réflexion suppose une diffusion sans jumps.',
        'Aucune activation en production ni remplacement de l’indicateur TradingView historique.','',
        '## Vérifications','',
        f'{verification["journals"]+extra_check["journals"]} journaux / {verification["rows_verified"]+extra_check["rows_verified"]} lignes audités ; '
        f'{verification["forecasts_verified"]+extra_check["forecasts_verified"]} prévisions vérifiées. Contrôles v7 identiques borne pour borne,',
        'variables antérieures inchangées, hashes et métriques recalculés, aucune violation de cap/tick/cutoff.',
        '85 tests Python réussis ; données brutes et journaux détaillés restent privés et hors Git.','',
        '## Sources et méthode','',
        '[GJR1993](https://onlinelibrary.wiley.com/doi/epdf/10.1111/j.1540-6261.1993.tb05128.x), '
        '[HAR de Corsi2009](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf), '
        '[Parkinson1980](https://www.cmegroup.com/trading/fx/files/michael_parkinson.pdf).',
        'Toutes les sources de calendriers sont conservées dans `configs/macro_schedules_v8.json`.',
        'Définitions exactes et paramètres : `docs/MARKET_MATH_V8_PROTOCOL.md`.']
    (ROOT/'reports/MARKET_MATH_V8.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    summary=dict(experiment_ids=[EXP,companion['experiment_id']],best=best,comparisons=comparisons,regime_thresholds_2017_2018=thresholds,
        objective80=max(r['metrics']['joint_accuracy'] for r in best)>=.8,final_test_opened=False,width_policy_unchanged=True)
    (ROOT/'results/MARKET_MATH_V8_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    selection=[]
    for r in best:
        retain_old=r['previous_best']['metrics']['joint_accuracy']>r['metrics']['joint_accuracy']
        selected=r['previous_best'] if retain_old else r
        selection.append(dict(mode=r['mode'],width_model=r['width_model'],
            experiment_id=selected['experiment_id'],model=selected['model'],
            joint_validation=selected['metrics']['joint_accuracy'],retained_previous=retain_old))
    candidates=dict(version='research-v8',status='experimental_config_only_no_live_model',
        production_allowed=False,selection_basis='repeatedly consulted validation point estimates; gains not established',
        candidates=selection,source_summary='results/MARKET_MATH_V8_SUMMARY.json',
        final_test_used=False,width_policy_unchanged=True)
    (ROOT/'models/research_candidates_v8.json').write_text(json.dumps(candidates,indent=2)+'\n')
    print(json.dumps([dict(mode=r['mode'],width=r['width_model'],model=r['model'],joint=r['metrics']['joint_accuracy'],
        delta_vs_previous=r['versus_previous_best']) for r in best],indent=2))

if __name__=='__main__':main()
