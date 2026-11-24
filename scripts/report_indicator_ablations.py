"""Summarize all frozen indicator and alternative-model runs, without fitting."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def pct(x):return f'{100*x:.2f} %'
def journal(exp,r):return read(f'data/processed/{exp}_{r["mode"]}_{r["model"]}_{r["width_model"]}_journal.json')
def hit(rows):
    return np.asarray([p['hod_zone'] is not None and p['lod_zone'] is not None and p['hod'] is not None and p['lod'] is not None
        and p['hod_zone'][0]<=p['hod']<=p['hod_zone'][1] and p['lod_zone'][0]<=p['lod']<=p['lod_zone'][1] for p in rows],dtype=float)

def main():
    runs={e:read(f'results/{e}.json') for e in ['EXP-20261124-007','EXP-20261124-008']}
    previous=read('results/EXP-20261124-006.json')
    lines=['# Indicateurs et autres pistes — 24 novembre 2026','',
        '**60 variantes terminées**, protocole figé avant calcul. Validation chronologique 2019–2024,',
        '**1 551 séances identiques, 23 cibles inconnues pénalisées, W1/W2 inchangés, aucun prix final >=2025 décodé.**','',
        '## Références réellement étudiées','',
        'Inspection du modèle 🧊 dans le navigateur intégré et des trois dépôts GitHub de référence.',
        'Les blobs, réglages et limites sont enregistrés dans research/indicators/LAYOUT_AUDIT_V4.md.',
        'Quant : VWAP/SD/sweeps 1m clôturés. Kestrel : rejets C8/C9 natifs 15s/5s et facteurs',
        'GK/YZ/HAR décalés, sans VXN indisponible. Josh : port du cœur V36 confirmé 5m,',
        'EX/EQ/delayed ; aucun signal provisoire ou ancré au passé avant sa confirmation.','',
        '**Le LIT manuel n’a pas d’historique d’ancres horodatées : son apport exact n’est pas mesuré.**',
        '`lit_auto` est un challenger à ancre automatique ; ses résultats ne valident pas le LIT manuel.',
        'Le code Refiner! est accessible mais l’instance affiche une erreur runtime ; elle n’a pas été modifiée.','',
        'Les ports utilisent des contrats réels non ajustés et réinitialisent les états au roll,',
        'contrairement au continu B-ADJ du graphique. Pas de certification de parité numérique Pine.',
        'Les versions de recherche 2026 sont rétrocalculées comme hypothèses, pas présentées comme',
        'des indicateurs historiquement déployés. Les sources privées restent exclues de Git.','',
        '## Données et contrôles','',
        '28 284 993 barres natives 5s reconstruites depuis 88 883 458 lignes 1s du contrat',
        'sélectionné causalement. Aucun groupe source chevauchant 2025 n’est lu. 4 130 instantanés',
        'développement/validation ; 9 493 barres 5m réagrégées sur 35 séances concordent avec le cache précédent.',
        'Ancres, labels, qualité et séances de validation identiques à 006 ; le contrôle 007 base',
        'doit reproduire exactement les zones de 006 conditional_joint_mass.','',
        'Détections intermédiaires 2017–2024 : 59 936 Kestrel15s, 40 368 Kestrel5s,',
        '1 281 Josh confirmé. Ces comptes ne sont pas des couvertures HOD/LOD.',
        'Sur les jours de roll, la nouvelle série primaire ne contient pas son ancien historique',
        'natif : les distances sont manquantes et les comptes sont des comptes **observés** dans',
        'la série retenue, pas une preuve d’absence d’événements dans les données non conservées.',
        'Les facteurs manquants sont remplacés par la médiane du train, avec drapeaux de manque.','',
        '## Méthodes distinctes','',
        '007 : quart des voisins, minimum60, fenêtre504, distances normalisées par IQR passé,',
        'paires d’extrêmes conservées, rectangle conjoint au tick de largeur plafonnée.',
        '008 : boosting mensuel conditionnel, fit et calibration chronologiques séparés,',
        'résidus appariés hors fit ; mêmes caps. Le groupe market utilise prix, volume,',
        'volatilité et jour de semaine, pour tester une autre piste que les trois familles portées.',
        'Aucun modèle ne s’entraîne sur le label de sa séance de publication.','',
        '## Toutes les variantes','',
        '| Exp. | Heure NY | Variables | Cap | Prévisions | HOD | LOD | Joint | IC95 joint |',
        '|---|---|---|---|---:|---:|---:|---:|---|']
    summaries=[];paired=[]
    cached={}
    def fetch(exp,r):
        key=(exp,r['mode'],r['model'],r['width_model'])
        if key not in cached:cached[key]=journal(exp,r)
        return cached[key]
    for exp,run in runs.items():
        for r in run['results']:
            m=r['metrics'];ci=m['joint_ci95'];hour='18h' if r['mode']=='globex_open' else '00h'
            lines.append(f'| {exp[-3:]} | {hour} | {r["model"]} | {r["width_model"]} | {m["valid_predictions"]} | {pct(m["hod_accuracy"])} | {pct(m["lod_accuracy"])} | {pct(m["joint_accuracy"])} | [{pct(ci[0])} ; {pct(ci[1])}] |')
        for mode in ['globex_open','midnight']:
            for wm in ['W1','W2']:
                lookup={r['model']:r for r in run['results'] if r['mode']==mode and r['width_model']==wm}
                base=lookup['base'];base_rows=fetch(exp,base)
                for model,r in lookup.items():
                    if model=='base':continue
                    current=fetch(exp,r)
                    assert [p['session'] for p in current]==[p['session'] for p in base_rows]
                    assert [(p['hod'],p['lod']) for p in current]==[(p['hod'],p['lod']) for p in base_rows]
                    delta=hit(current)-hit(base_rows)
                    paired.append(dict(experiment_id=exp,mode=mode,width_model=wm,comparison='versus_base',model=model,
                        joint_delta=float(delta.mean()),ci95=block_ci(delta),sessions=len(delta)))
                if exp.endswith('007'):
                    all_rows=fetch(exp,lookup['all'])
                    for group in ['quant','kestrel','josh','lit_auto']:
                        removed=fetch(exp,lookup['minus_'+group]);delta=hit(all_rows)-hit(removed)
                        paired.append(dict(experiment_id=exp,mode=mode,width_model=wm,comparison='all_minus_ablation',model=group,
                            joint_delta=float(delta.mean()),ci95=block_ci(delta),sessions=len(delta)))
    lines+=['','## Apport individuel et retrait de groupes — W1','',
        'Δ exprimés en points de pourcentage du score conjoint global. Les IC95 par blocs de10',
        'ne corrigent pas les60 essais ; interprétation exploratoire seulement.','',
        '| Heure | Comparaison | Groupe/modèle | Δ joint (pp) | IC95 (pp) |',
        '|---|---|---|---:|---|']
    for p in paired:
        if p['width_model']!='W1':continue
        if p['comparison']=='versus_base' and (p['model'].startswith('minus_') or p['model']=='all_market'):continue
        lo,hi=p['ci95']
        lines.append(f'| {p["mode"]} | {p["experiment_id"][-3:]} {p["comparison"]} | {p["model"]} | {100*p["joint_delta"]:.2f} | [{100*lo:.2f} ; {100*hi:.2f}] |')
    lines+=['','## Meilleurs résultats observés et robustesse annuelle','']
    for mode in ['globex_open','midnight']:
        candidates=[(exp,r) for exp,run in runs.items() for r in run['results'] if r['mode']==mode and r['width_model']=='W1']
        exp,best=max(candidates,key=lambda x:x[1]['metrics']['joint_accuracy']);m=best['metrics'];ci=m['joint_ci95']
        old_best=max(r['metrics']['joint_accuracy'] for r in previous['results'] if r['mode']==mode and r['width_model']=='W1')
        lines +=[f'{mode} : {exp} / {best["model"]}, joint **{pct(m["joint_accuracy"])}**, IC95 [{pct(ci[0])} ; {pct(ci[1])}].',
            f'Meilleur résultat006 : {pct(old_best)} ; comparaison descriptive après sélection, pas preuve confirmatoire.','',
            '| Année | Séances | Prévisions | Joint |','|---|---:|---:|---:|']
        for year,a in best['by_year'].items():lines.append(f'| {year} | {a["sessions"]} | {a["valid_predictions"]} | {pct(a["joint_accuracy"])} |')
        summaries.append(dict(mode=mode,experiment_id=exp,model=best['model'],width_model='W1',metrics=m,previous_best_006=old_best))
        lines.append('')
    lines+=['## Interprétation et travail restant','',
        'Le meilleur score est sélectionné sur une validation déjà consultée : il ne remplace pas',
        'un test final indépendant. Aucun résultat de cette étape ne doit être annoncé comme une',
        'réussite80% sans que sa métrique globale et son incertitude l’établissent effectivement.',
        'Les journaux conservent les échecs, absences, labels inconnus, cutoffs des données,',
        'dernière fin de train, dates de fit et taille de calibration. Test final toujours fermé.',
        'La disponibilité reste 1550/1551 à18h et1545/1551 àminuit avec le proxy explicitement signalé.',
        'Les23 cibles en quarantaine ne sont pas réparées par le machine learning.',
        'Les60 essais et les ablations sont conservés ; les résultats moins bons ne sont pas masqués.',
        'Les contraintes de largeur ne sont pas élargies pour rapprocher le score de80%.','',
        'Protocoles : docs/INDICATOR_ABLATION_V4_PROTOCOL.md ; manifests007/008 et indicator_features_v4.',
        'Sources : [layout 🧊](https://www.tradingview.com/chart/XnoIZcf0/),',
        '[indicators_TV](https://github.com/NQjohn/indicators_TV), [Kestrel](https://github.com/NQjohn/Kestrel),',
        '[Josh](https://github.com/NQjohn/josh_hod_lod),',
        '[Pine repainting](https://www.tradingview.com/pine-script-docs/concepts/repainting/),',
        '[boosting officiel](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html).']
    (ROOT/'reports/INDICATOR_ABLATIONS_V4.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (ROOT/'results/INDICATOR_V4_PAIRED.json').write_text(json.dumps(paired,indent=2)+'\n')
    (ROOT/'results/INDICATOR_V4_SUMMARY.json').write_text(json.dumps(summaries,indent=2)+'\n')
    print(json.dumps(summaries,indent=2),flush=True)

if __name__=='__main__':main()
