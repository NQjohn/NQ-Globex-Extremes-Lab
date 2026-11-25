"""After-close signed error diagnosis; never a new forecast or widened score."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.evaluation.metrics import evaluate,distance

ROOT=Path(__file__).resolve().parents[1]
REFS={'W1':('EXP-20261125-022','smooth_scott__deviations'),
      'W2':('EXP-20261125-027','smooth_scott__native_compact')}


def read(p):return json.loads((ROOT/p).read_text())


def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def describe(rows):
    categories=dict(success=0,high_only_miss=0,low_only_miss=0,both_miss=0,
        missing_prediction=0,uncertifiable_with_prediction=0)
    h=[];l=[];gap=[];tails=dict(high_below=0,high_above=0,low_below=0,low_above=0)
    for p in rows:
        if p.get('hod_zone') is None or p.get('lod_zone') is None:
            categories['missing_prediction']+=1;continue
        if p.get('hod') is None or p.get('lod') is None:
            categories['uncertifiable_with_prediction']+=1;continue
        hz,lz=p['hod_zone'],p['lod_zone'];hd=distance(p['hod'],hz);ld=distance(p['lod'],lz)
        key='both_miss' if hd and ld else ('high_only_miss' if hd else ('low_only_miss' if ld else 'success'))
        categories[key]+=1
        h.append((p['hod']-np.mean(hz))/p['atr']);l.append((p['lod']-np.mean(lz))/p['atr'])
        if hd or ld:gap.append(max(hd,ld))
        tails['high_below']+=int(p['hod']<hz[0]);tails['high_above']+=int(p['hod']>hz[1])
        tails['low_below']+=int(p['lod']<lz[0]);tails['low_above']+=int(p['lod']>lz[1])
    assert sum(categories.values())==len(rows)
    return dict(sessions=len(rows),categories=categories,miss_direction_counts=tails,
        uncertifiable_targets_total=sum(p.get('hod') is None or p.get('lod') is None for p in rows),
        missing_with_uncertifiable_target=sum((p.get('hod_zone') is None or p.get('lod_zone') is None)
            and (p.get('hod') is None or p.get('lod') is None) for p in rows),
        scored_predictions=len(h),median_high_residual_atr=float(np.median(h)) if h else None,
        median_low_residual_atr=float(np.median(l)) if l else None,
        high_residual_atr_quantiles=np.quantile(h,[.1,.5,.9]).tolist() if h else None,
        low_residual_atr_quantiles=np.quantile(l,[.1,.5,.9]).tolist() if l else None,
        maximum_side_miss_points_quantiles=np.quantile(gap,[.25,.5,.75,.9]).tolist() if gap else None)


def main():
    features='data/processed/market_math_examples_v8.json';cache=read(features)
    assert all(p['session']<'2025-01-01' for p in cache)
    snapshots={p['session']:p for p in cache if p['mode']=='midnight'}
    cutoff=pd.Timestamp('2019-01-01T00:00:00-05:00')
    training=[p for p in snapshots.values() if pd.Timestamp(p['end'])<=cutoff
        and p['features'].get('log_atr_price') is not None]
    edges=np.quantile([p['features']['log_atr_price'] for p in training],[.25,.5,.75])
    output=dict(diagnostic_only=True,forecast_zones_modified=False,new_forecasts=False,
        final_test_opened=False,feature_sha256=sha(features),training_regime_rows=len(training),
        regime_threshold_training_latest_end=max(p['end'] for p in training),
        regime_edges=edges.tolist(),regime_feature='log_atr_price',references={})
    lines=['# Signed forecast-error diagnosis — v22','',
        'Diagnostic après clôture sur toutes les1551séances2019–2024. Aucune nouvelle prévision, zone déplacée ou largeur modifiée.',
        'Seuils de régime : quartiles du seul log(ATR/prix) connu sur les séances closes avant2019.',
        'Résidu signé = extrême réalisé moins centre publié, divisé par ATR disponible à publication.',
        'Positif H signifie HOD au-dessus du centre ; négatif L signifie LOD en-dessous.',
        'Les cohortes ne remplacent pas le taux global sur1551séances ; la classe0 ne contient que3séances.']
    for wm,(exp,model) in REFS.items():
        path=f'data/processed/{exp}_midnight_{model}_{wm}_journal.json';rows=read(path)
        assert len(rows)==1551 and all('2019-01-01'<=p['session']<'2025-01-01' for p in rows)
        cohorts={str(i):[] for i in range(4)};cohorts['unknown']=[]
        for p in rows:
            source=snapshots[p['session']]
            for key in ['hod','lod','anchor','atr','contract','observed']:assert p[key]==source[key]
            v=source['features'].get('log_atr_price')
            name='unknown' if v is None else str(int(np.searchsorted(edges,v,side='right')))
            cohorts[name].append(p)
        overall=describe(rows);by_regime={k:describe(v) for k,v in cohorts.items()}
        metrics=evaluate(rows)
        assert overall['categories']['success']==metrics['fully_successful']
        assert overall['uncertifiable_targets_total']==metrics['unscorable_targets']==23
        assert overall['categories']['missing_prediction']==metrics['missing_predictions']==6
        assert sum(v['sessions'] for v in by_regime.values())==1551
        output['references'][wm]=dict(experiment=exp,model=model,journal_sha256=sha(path),
            metrics=metrics,overall=overall,by_known_regime=by_regime)
        lines+=['',f'## {wm} — régimes observables à publication','',
            '| Cap | Régime connu | Séances | Joint % | Médiane résidu H/ATR | Médiane résidu L/ATR |',
            '|---|---|---:|---:|---:|---:|']
        for k,v in cohorts.items():
            if not v:continue
            d=by_regime[k];m=evaluate(v)
            hs=f'{d["median_high_residual_atr"]:+.3f}' if d['median_high_residual_atr'] is not None else 'n/a'
            ls=f'{d["median_low_residual_atr"]:+.3f}' if d['median_low_residual_atr'] is not None else 'n/a'
            lines.append(f'| {wm} | {k} | {len(v)} | {100*m["joint_accuracy"]:.2f} | {hs} | {ls} |')
        lines+=['',f'## {wm} — catégories exhaustives','',str(overall['categories']),
            '',f'Directions des extrêmes manqués : {overall["miss_direction_counts"]}.',
            'Quantiles25/50/75/90 de la plus grande distance hors zone parmi les échecs mesurables, points : '
            +', '.join(f'{v:.2f}' for v in overall['maximum_side_miss_points_quantiles'])+'.','']
    lines+=['Les directions et distances utilisent les résultats réalisés : elles ne sont pas disponibles pour choisir la prévision courante.',
        'Les catégories sont disjointes : une cible non certifiable sans prévision est comptée dans missing_prediction.',
        'Les23cibles inconnues et toutes absences restent pénalisées dans les métriques globales.',
        'Aucune performance de correction rétrospective ni oracle n’est calculée. Validation déjà consultée ; aucun résultat indépendant.',
        'La référence W2 conserve son hypothèse de délai natif60s sans réception historique certifiée.']
    (ROOT/'reports/MIDNIGHT_RESIDUAL_DIAGNOSIS_V22.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (ROOT/'results/MIDNIGHT_RESIDUAL_DIAGNOSIS_V22.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v['overall'] for k,v in output['references'].items()},indent=2))


if __name__=='__main__':main()
