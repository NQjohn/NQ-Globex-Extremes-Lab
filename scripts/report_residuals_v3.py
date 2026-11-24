"""Report immutable 003/004/006 artifacts without refitting or final-test access."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]

def read(path): return json.loads((ROOT/path).read_text())
def journal(exp,r):
    return read(f'data/processed/{exp}_{r["mode"]}_{r["model"]}_{r["width_model"]}_journal.json')
def hits(rows):
    return np.asarray([r['hod'] is not None and r['lod'] is not None and r['hod_zone'] is not None
        and r['lod_zone'] is not None and r['hod_zone'][0]<=r['hod']<=r['hod_zone'][1]
        and r['lod_zone'][0]<=r['lod']<=r['lod_zone'][1] for r in rows],dtype=float)
def pct(x): return f'{100*x:.2f} %'

def main():
    exps=[f'EXP-20261124-{i:03d}' for i in [3,4,6]]
    runs={e:read(f'results/{e}.json') for e in exps}
    old=read('data/processed/EXP-20261124-005_globex_open_joint_clipped_mass_W1_journal.json')
    repeated=read('data/processed/EXP-20261124-006_globex_open_joint_clipped_mass_W1_journal.json')
    assert old==repeated,'Optimized implementation must exactly reproduce partial run'
    lines=['# Audit résiduel et recherche conjointe — 24 novembre 2026','',
        'Validation chronologique 2019–2024 : **1 551 séances, dénominateur inchangé**.',
        '**Aucun prix >=2025 décodé ou évalué. W1/W2 et contraintes de largeur inchangés.**','',
        'Les 32 variantes nouvelles terminées sont exploratoires. Aucun résultat ne valide une couverture de 80 %,',
        'aucune promotion en production. Les expériences 001/002 restent conservées.','',
        '005, interrompue pour coût de calcul après une variante, est conservée comme lot partiel.',
        '006 reprend les mêmes règles avec un calcul exact plus rapide, sans changement statistique.','',
        '## Ce que l’audit a réellement corrigé','',
        'Cinq des 18 cibles initiales sont réadmises : 2019-03-01, 2019-11-07,',
        '2020-03-30/31 et 2020-04-01. La grille est complète et inclure ou exclure',
        'les imprimés supplémentaires laisse exactement les mêmes extrema.',
        'Le sixième cas invariant, 2020-06-30, reste sous embargo fournisseur.',
        'Aucune barre fictive, interpolation, substitution de contrat ou translation de timestamp.','',
        'Les avis fournisseur ajoutent dix séances à la quarantaine : le total passe de **18 à 23**,',
        'soit **1 528 cibles utilisables**. La qualité future des cibles ne décide pas de la publication.',
        'Les dates en quarantaine restent des échecs dans les métriques globales conservatrices.','',
        '2019-02-27 : interruption Globex corroborée par les minutes TMPG de la Fed de New York',
        '(7 mars 2019, note 3), avec reprise à 22h45. Le créneau sans imprimés coïncide ;',
        'sans journal de statut NQ précis, les bornes du trou ne sont pas transformées en calendrier certifié.',
        'Les trous de mars 2020 restent ambigus. Les 30/31 décembre 2024 restent partiels',
        'à cause du groupe Parquet frontière volontairement non lu.','',
        '## Disponibilité et politique de volatilité','',
        '| Expérience | Politique | Prévisions 18h | Prévisions minuit | Cibles inconnues |',
        '|---|---|---:|---:|---:|']
    audits={}
    for e,run in runs.items():
        ledger=pd.read_csv(ROOT/run['availability_audit']/'session_audit.csv')
        val=ledger[ledger.session>='2019-01-01']
        audits[e]=val
        a=next(r for r in run['results'] if r['mode']=='globex_open')['metrics']
        b=next(r for r in run['results'] if r['mode']=='midnight')['metrics']
        label='ATR strict, reset si TR inconnu' if e.endswith('003') else 'Proxy Wilder, maintien borné à 14 TR manquants'
        lines.append(f'| {e} | {label} | {a["valid_predictions"]} | {b["valid_predictions"]} | {a["unscorable_targets"]} |')
    lines+=['','004 restaure des publications en conservant temporairement une échelle de volatilité connue.',
        '**Ce proxy n’est pas l’ATR14 quotidien exact et ne répare aucune cible.**',
        '003 est le contrôle strict ; 006 reprend les entrées de 004 avec deux modèles conjoints.',
        'Le compteur d’âge est enregistré ; les ancres et le préfixe minuit restent contrôlés.','',
        '## Tous les résultats','',
        '| Expérience | Heure NY | Modèle | Cap | HOD | LOD | Joint | IC95 joint |',
        '|---|---|---|---|---:|---:|---:|---|']
    paired=[]; strata=[]
    for e,run in runs.items():
        for r in run['results']:
            m=r['metrics']; ci=m['joint_ci95']; hour='18h' if r['mode']=='globex_open' else '00h'
            lines.append(f'| {e[-3:]} | {hour} | {r["model"]} | {r["width_model"]} | {pct(m["hod_accuracy"])} | {pct(m["lod_accuracy"])} | {pct(m["joint_accuracy"])} | [{pct(ci[0])} ; {pct(ci[1])}] |')
            rows=journal(e,r)
            for name,predicate in [('fresh_scale',lambda p:p.get('volatility_missing_age',0)==0),
                                   ('stale_scale',lambda p:p.get('volatility_missing_age',0)>0)]:
                subset=[p for p in rows if predicate(p)]
                if subset: strata.append(dict(experiment_id=e,mode=r['mode'],model=r['model'],width_model=r['width_model'],cohort=name,metrics=evaluate(subset)))
    # Same truth and same dates: isolate proxy policy, then compare new models.
    for left,right in [(exps[0],exps[1]),(exps[1],exps[2])]:
        for r in runs[right]['results']:
            baseline_model=r['model'] if left==exps[0] else 'empirical_mass'
            ref=next(v for v in runs[left]['results'] if v['mode']==r['mode'] and v['width_model']==r['width_model'] and v['model']==baseline_model)
            a=journal(left,ref); b=journal(right,r)
            assert [p['session'] for p in a]==[p['session'] for p in b]
            assert [(p['hod'],p['lod']) for p in a]==[(p['hod'],p['lod']) for p in b]
            delta=hits(b)-hits(a)
            paired.append(dict(reference=left,reference_model=baseline_model,candidate=right,model=r['model'],
                mode=r['mode'],width_model=r['width_model'],joint_delta=float(delta.mean()),ci95=block_ci(delta),sessions=len(delta)))
    lines+=['','## Comparaisons appariées','',
        '003→004 isole la politique de volatilité ; 004→006 compare les modèles sur les mêmes cibles.',
        'Bootstrap circulaire par blocs de 10 séances, 2 000 répétitions. IC non corrigés pour essais multiples.','',
        '| Référence | Candidat | Heure | Cap | Δ joint en points de % | IC95 en points de % |',
        '|---|---|---|---|---:|---|']
    for r in paired:
        lo,hi=r['ci95']
        lines.append(f'| {r["reference"][-3:]} {r["reference_model"]} | {r["candidate"][-3:]} {r["model"]} | {r["mode"]} | {r["width_model"]} | {100*r["joint_delta"]:.2f} | [{100*lo:.2f} ; {100*hi:.2f}] |')
    val=audits[exps[1]]
    lines+=['','## Incidents restant ouverts','',
        'Cibles en quarantaine : '+', '.join(val.loc[~val.target_complete,'session'])+'.','']
    for mode in ['globex_open','midnight']:
        bad=val[~val[mode+'_feature_valid']]
        lines.append(f'Prévisions absentes {mode} : '+', '.join(bad.session)+'.')
        lines.append('Motifs : '+json.dumps(bad[mode+'_reason'].value_counts().to_dict())+'.')
    lines+=['','Pour les trous restants, il manque des messages `status`/trades horodatés ou une',
        'capture indépendante avant 2025. Les autres contrats du même fournisseur ne suffisent',
        'pas à certifier l’absence de transactions du contrat choisi. Aucun téléchargement payant',
        'ni réparation arbitraire n’a été effectué.','',
        '## Traçabilité et limites','',
        'La variante partielle 005 est reproduite exactement par 006 : mêmes 1 551 lignes,',
        'mêmes zones et métadonnées après optimisation du calcul.',
        'Protocoles : docs/RESIDUAL_AUDIT_V3_PROTOCOL.md et docs/JOINT_MASS_V1_PROTOCOL.md.',
        'Les manifests portent les hashes des entrées et des journaux privés ; les prix ne sont pas redistribués.',
        'Calendrier des jours fériés encore partiellement certifié ; ces résultats restent de recherche.',
        'Les résultats de validation ont été vus : les meilleurs modèles ne constituent pas un test final indépendant.',
        'Atteindre 80 % n’est ni garanti, ni un motif de modifier les zones ou de relâcher la qualité.','',
        'Sources : [Databento OHLCV](https://databento.com/docs/schemas/ohlcv),',
        '[avis fournisseur](https://issues.databento.com/roadmap),',
        '[minutes TMPG, 7 mars 2019](https://www.newyorkfed.org/medialibrary/Microsites/tmpg/files/Mar-2019-TMPG-Meeting-Minutes.pdf).']
    (ROOT/'reports/RESIDUAL_AUDIT_AND_JOINT_MASS_V3.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (ROOT/'results/RESIDUAL_V3_PAIRED.json').write_text(json.dumps(paired,indent=2)+'\n')
    (ROOT/'results/RESIDUAL_V3_VOLATILITY_COHORTS.json').write_text(json.dumps(strata,indent=2)+'\n')
    for mode in ['globex_open','midnight']:
        candidates=[(e,r) for e,run in runs.items() for r in run['results'] if r['mode']==mode]
        e,r=max(candidates,key=lambda t:t[1]['metrics']['joint_accuracy'])
        print(mode,e,r['model'],r['width_model'],r['metrics']['joint_accuracy'],flush=True)

if __name__=='__main__': main()
