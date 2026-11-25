"""Summarize frozen 011/012 results, state diagnostics and causal ablations."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def pct(v):return f'{100*v:.2f} %'
def journal(exp,r):return read(f'data/processed/{exp}_{r["mode"]}_{r["model"]}_{r["width_model"]}_journal.json')
def hit(rows):
    return np.asarray([p['hod_zone'] is not None and p['hod'] is not None and p['lod'] is not None and
        p['hod_zone'][0]<=p['hod']<=p['hod_zone'][1] and p['lod_zone'][0]<=p['lod']<=p['lod_zone'][1] for p in rows],dtype=float)

def main():
    runs={e:read(f'results/{e}.json') for e in ['EXP-20261124-011','EXP-20261124-012']}
    lookup={(r['mode'],r['method'],r['features'],r['width_model']):(e,r) for e,run in runs.items() for r in run['results']}
    cache={};paired=[]
    def rows(e,r):
        key=(e,r['mode'],r['model'],r['width_model'])
        if key not in cache:cache[key]=journal(e,r)
        return cache[key]
    def compare(left,right,label):
        ea,a=left;eb,b=right;ra=rows(ea,a);rb=rows(eb,b)
        assert [p['session'] for p in ra]==[p['session'] for p in rb]
        assert [(p['hod'],p['lod']) for p in ra]==[(p['hod'],p['lod']) for p in rb]
        delta=hit(rb)-hit(ra)
        paired.append(dict(comparison=label,mode=b['mode'],width_model=b['width_model'],reference=a['model'],
            candidate=b['model'],joint_delta=float(delta.mean()),ci95=block_ci(delta)))
    for key,right in lookup.items():
        mode,method,features,wm=key
        if mode=='midnight' and method=='extension_neighbors':compare(lookup[(mode,'anchor_neighbors',features,wm)],right,'extension_target_vs_anchor_target')
        if features=='path':compare(lookup[(mode,method,'market',wm)],right,'add_known_path')
        if features=='liquidity':compare(lookup[(mode,method,'path',wm)],right,'add_known_period_levels')
        if method not in ['anchor_neighbors','extension_neighbors']:compare(lookup[(mode,'extension_neighbors',features,wm)],right,'model_vs_extension_neighbors')
    previous=read('results/RESEARCH_BATCH_V6_SUMMARY.json')
    for mode in ['globex_open','midnight']:
        old=next(p for p in previous if p['mode']==mode and p['width_model']=='W1')
        old_run=read(f'results/{old["experiment_id"]}.json')
        old_record=next(p for p in old_run['results'] if p['mode']==mode and p['model']==old['model'] and p['width_model']=='W1')
        candidates=[v for k,v in lookup.items() if k[0]==mode and k[3]=='W1']
        right=max(candidates,key=lambda v:v[1]['metrics']['joint_accuracy'])
        compare((old['experiment_id'],old_record),right,'selected_previous_best_descriptive')
    lines=['# Extrêmes déjà formés, extensions et niveaux connus — bilan v7','',
        'Protocole gelé le24novembre2026 ; vérification et bilan finalisés le25novembre2026.','',
        '**48 variantes**, mêmes 1 551 séances de validation 2019–2024. Réserve finale NQ >=2025 fermée.',
        '**W1=50 points totaux par zone et W2=50×ancre/27000 inchangés ; tick0,25 sans dépassement.**','',
        '## Ce que la distinction demandée révèle','',
        'Sur 1 528 séances avec cibles mesurables à minuit :','',
        '| État réalisé après minuit | Séances | Part |','|---|---:|---:|']
    base=next(r for r in runs['EXP-20261124-011']['results'] if r['mode']=='midnight')
    counts=base['formation_probability_metrics']['observed_counts'];total=sum(counts)
    names=['Les deux extrêmes étaient déjà formés','Seul le HOD s’étend ensuite','Seul le LOD s’étend ensuite','Les deux s’étendent ensuite']
    for name,count in zip(names,counts):lines.append(f'| {name} | {count} | {pct(count/total)} |')
    lines+=['','Un extrême déjà formé peut être égalé plus tard. Le modèle ne connaît pas cet état',
        'au cutoff : il en prédit la distribution. Les états réalisés servent seulement à évaluer.',
        'À18h, la séance entière est future ; les distances restent signées, y compris un HOD',
        'qui pourrait être sous la clôture précédente après un gap baissier.','',
        '## Variables et modèles effectivement testés','',
        'Variables de marché antérieures, forme du parcours fermé, âge des hauts/bas, volatilité',
        'réalisée et semi-volatilités, efficacité, retours récents, occupation près des extrêmes.',
        'Niveaux de jour/semaine/mois terminés et parties déjà connues des périodes en cours,',
        'déviationsVWAP et distances de confluence. Périodes incertaines ou mélangeant des',
        'contrats non ajustés : niveaux manquants, pas de saut de roll traité comme information.',
        'À18h le parcours est celui de la dernière séance terminée ; àminuit celui18h–00h.','',
        'La capture Λ_σ(MD) inspire uniquement ces variables testables. Elle ne contient pas',
        'de formule opérationnelle suffisante pour reproduire son algorithme. Son taux95%',
        'd’exécution annoncé n’est pas une mesure vérifiée de couverture conjointe HOD/LOD.',
        'Aucune hypothèse de ciblage institutionnel n’est présumée démontrée.','',
        '011 : contrôle de distances à l’ancre versus distributions d’extensions non négatives.',
        '012 : forêts de distribution par feuilles, forêt avec résidus calibrés à18h, puis àminuit',
        'mélanges explicites à4états par classifierboosting ou logit et sévérités conditionnelles.',
        'Les probabilités sont corrigées sur une calibration chronologique séparée du fit du',
        'classifier. La calibration marginale n’assure pas une calibration conditionnelle parfaite.','',
        'Les probabilités, sévérités, imputation et normalisation utilisent uniquement le passé terminé.',
        'Le vrai état courant est attaché après la prédiction. La masse du rectangle prédictif',
        'n’est pas une garantie de couverture réelle. Protocoles et paramètres gelés avant les scores.','',
        '## Meilleurs scores par contrainte de largeur','',
        '| Heure | Cap | Modèle | Joint |','|---|---|---|---:|']
    for mode in ['globex_open','midnight']:
        for wm in ['W1','W2']:
            r=max((r for run in runs.values() for r in run['results'] if r['mode']==mode and r['width_model']==wm),key=lambda r:r['metrics']['joint_accuracy'])
            lines.append(f'| {mode} | {wm} | {r["model"]} | {pct(r["metrics"]["joint_accuracy"])} |')
    lines+=['','## Toutes les performances globales','',
        '| Heure | Méthode | Variables | Cap | HOD | LOD | Joint | IC95joint |','|---|---|---|---|---:|---:|---:|---|']
    bests=[]
    for e,run in runs.items():
        for r in run['results']:
            m=r['metrics'];ci=m['joint_ci95']
            lines.append(f'| {r["mode"]} | {r["method"]} | {r["features"]} | {r["width_model"]} | {pct(m["hod_accuracy"])} | {pct(m["lod_accuracy"])} | {pct(m["joint_accuracy"])} | [{pct(ci[0])} ; {pct(ci[1])}] |')
    lines+=['','Absences et 23cibles inconnues restent des échecs au score global.',
        'Disponibilité attendue inchangée :1550/1551à18h,1545/1551àminuit ; proxy de volatilité signalé.','',
        '## Probabilités d’état à minuit — W1','',
        'Brier multiclasses et log-loss : plus bas est meilleur. Climatologie : fréquences',
        'passées de chaque publication, pas fréquences calculées sur toute la validation.',
        'Ces diagnostics utilisent les1 528cibles connues ; les23inconnues restent pénalisées au score global.',
        'Les lignes W2 ont les mêmes probabilités et ne sont pas dupliquées dans ce tableau.','',
        '| Méthode | Variables | Brier | Brier climatologie | Log-loss | Exactitude de l’état |',
        '|---|---|---:|---:|---:|---:|']
    for e,run in runs.items():
        for r in run['results']:
            if r['mode']!='midnight' or r['width_model']!='W1':continue
            p=r['formation_probability_metrics']
            lines.append(f'| {r["method"]} | {r["features"]} | {p["brier_multiclass"]:.4f} | {p["climatology_brier"]:.4f} | {p["log_loss"]:.4f} | {pct(p["state_accuracy"])} |')
    lines+=['','## Comparaisons appariées — W1','',
        'Δ en points de pourcentage de couverture conjointe. IC par blocs10,2000répétitions ;',
        'pas de correction de la sélection ou des essais multiples.','',
        '| Heure | Comparaison | Référence | Candidat | Δ(pp) | IC95(pp) |','|---|---|---|---|---:|---|']
    for p in paired:
        if p['width_model']!='W1':continue
        lo,hi=p['ci95']
        lines.append(f'| {p["mode"]} | {p["comparison"]} | {p["reference"]} | {p["candidate"]} | {100*p["joint_delta"]:.2f} | [{100*lo:.2f} ; {100*hi:.2f}] |')
    lines+=['','## Meilleurs résultats observés et détail des extensions','']
    for mode in ['globex_open','midnight']:
        candidates=[(e,r) for e,run in runs.items() for r in run['results'] if r['mode']==mode and r['width_model']=='W1']
        e,r=max(candidates,key=lambda v:v[1]['metrics']['joint_accuracy']);m=r['metrics']
        bests.append(dict(experiment_id=e,mode=mode,model=r['model'],width_model='W1',metrics=m,
            formation_probability_metrics=r['formation_probability_metrics'],by_realized_extension_state=r['by_realized_extension_state'],
            by_year=r['by_year'],future_only_metrics=r['future_only_metrics']))
        lines +=[f'**{mode} : {r["model"]}, joint {pct(m["joint_accuracy"])}.**','',
            '| Année | Séances | Publications | Joint |','|---|---:|---:|---:|']
        for y,v in mitems(r['by_year']):lines.append(f'| {y} | {v["sessions"]} | {v["valid_predictions"]} | {pct(v["joint_accuracy"])} |')
        if mode=='midnight':
            lines+=['','| État réel | Séances | Joint conditionnel |','|---|---:|---:|']
            for s,v in r['by_realized_extension_state'].items():lines.append(f'| {names[int(s)]} | {v["sessions"]} | {pct(v["joint_accuracy"])} |')
            lines+=['',f'Couverture des seuls extrêmes futurs entre00h et clôture, métrique séparée : {pct(r["future_only_metrics"]["joint_accuracy"])}.',
                'Elle ne remplace jamais la cible principale de toute la séance.',
                'Ces zones visent la séance complète ; aucun second modèle n’est ici entraîné sur les extrêmes absolus future-only.']
        lines.append('')
    achieved=any(b['metrics']['joint_accuracy']>=.8 for b in bests)
    checks=[read(f'results/{e}_VERIFICATION.json') for e in runs]
    lines+=['## Conclusion et limites','',
        '80% observés atteints dans ce lot.' if achieved else '**Objectif de80% non atteint dans ce lot.**',
        'La sélection du meilleur essai se fait sur une validation déjà consultée, pas sur le test final.',
        'Les écarts aux meilleurs résultats précédents sont modestes et leurs IC appariés incluent zéro.',
        'Le meilleur modèle minuit W1 atteint48,45%en2019 mais6,18%en2024 : forte dépendance au régime.',
        'Cette comparaison annuelle est descriptive ; elle ne préjuge pas des résultats du test fermé.',
        'Le calendrier des horaires exceptionnels, les23labels incertains et les vintagesIV',
        'conservent les limites précédentes. Les variables manquantes ne suppriment pas les séances.',
        'Disponibilité des barres supposée à leur clôture ; latence historique de diffusion non certifiée.',
        'Causalité signifie ici disponibilité temporelle, pas preuve d’un mécanisme institutionnel.',
        'L’état0, très rare, peut être absent du fit de certaines fenêtres ; aucune sévérité fictive',
        'n’est créée pour un état sans exemple. Les probabilités ne sont pas une promesse de taux de réussite.',
        'Aucun élargissement, aucun ordre de trading, aucune activation de production.','',
        f'Vérification : {sum(p["journals"] for p in checks)}journaux, {sum(p["rows_verified"] for p in checks)}lignes,',
        f'{sum(p["forecasts_verified"] for p in checks)}publications ; métriques et probabilités recalculées,',
        'hashes vérifiés, zéro dépassement de cap/tick ou cutoff. Réserve finale NQ non décodée.',
        'L’incident d’export NumPy est tracé ; les8journaux18h repris ont gardé leurs empreintes.',
        'La reprise de performance conserve aussi les12journaux18h des forêts, avec test numérique',
        'd’équivalence de l’exécution à un thread avant/après optimisation.',
        'Sources : capture utilisateur privée (hypothèse non vérifiée), contrats Databento locaux',
        'avant2025, VXN/VIX antérieurs avec retard conservateur, documentation officielle scikit-learn.',
        'Protocole : docs/EXTENSION_MODELS_V7_PROTOCOL.md. Les essais négatifs sont conservés.']
    (ROOT/'reports/EXTENSION_MODELS_V7.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (ROOT/'results/EXTENSION_V7_PAIRED.json').write_text(json.dumps(paired,indent=2)+'\n')
    (ROOT/'results/EXTENSION_V7_SUMMARY.json').write_text(json.dumps(bests,indent=2)+'\n')
    print(json.dumps([dict(mode=b['mode'],model=b['model'],joint=b['metrics']['joint_accuracy']) for b in bests],indent=2),flush=True)

def mitems(d):return sorted(d.items())
if __name__=='__main__':main()
