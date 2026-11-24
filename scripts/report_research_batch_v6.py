"""Final audit of 102 frozen-width variants; no model fit or final price read."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def pct(x):return f'{100*x:.2f} %'
def journal(exp,r):return read(f'data/processed/{exp}_{r["mode"]}_{r["model"]}_{r["width_model"]}_journal.json')
def hits(rows):
    return np.asarray([p['hod'] is not None and p['lod'] is not None and p['hod_zone'] is not None and
        p['hod_zone'][0]<=p['hod']<=p['hod_zone'][1] and p['lod_zone'][0]<=p['lod']<=p['lod_zone'][1] for p in rows],dtype=float)

def main():
    exps=[f'EXP-20261124-{i:03d}' for i in [7,8,9,10]]
    runs={e:read(f'results/{e}.json') for e in exps}
    verify={e:read(f'results/{e}_VERIFICATION.json') for e in exps}
    paired=[]
    for r in runs[exps[-1]]['results']:
        baseline='market' if r['model']=='market_iv' else 'all_market'
        source_exp='EXP-20261124-007' if r['mode']=='globex_open' else 'EXP-20261124-009'
        source_model=baseline if r['mode']=='globex_open' else '007_'+baseline
        ref=next(p for p in runs[source_exp]['results'] if p['model']==source_model and p['mode']==r['mode'] and p['width_model']==r['width_model'])
        a=journal(source_exp,ref);b=journal(exps[-1],r)
        assert [p['session'] for p in a]==[p['session'] for p in b]
        assert [(p['hod'],p['lod']) for p in a]==[(p['hod'],p['lod']) for p in b]
        delta=hits(b)-hits(a)
        paired.append(dict(mode=r['mode'],model=r['model'],width_model=r['width_model'],source_experiment=source_exp,
            source_model=source_model,joint_delta=float(delta.mean()),ci95=block_ci(delta)))
    lines=['# Indicateurs, autres sources et objectif80% — bilan de recherche','',
        'Étude du24novembre2026. **102 variantes terminées**, sur les mêmes **1 551 séances2019–2024**.',
        '**Réserve finale NQ>=2025 non décodée et non évaluée. Contraintes de largeur inchangées.**',
        'W1=50points totaux par zone ; W2=50×ancre/27000 ; tick0,25 sans dépassement.',
        'Aucune zone ancienne réécrite. Toutes les nouvelles règles sont enregistrées avant leur scoring.','',
        '## Meilleurs résultats observés','',
        '| Heure NY | Cap | Expérience / modèle | Prévisions | HOD | LOD | Joint | IC95joint |',
        '|---|---|---|---:|---:|---:|---:|---|']
    bests=[]
    for mode in ['globex_open','midnight']:
        for wm in ['W1','W2']:
            candidates=[(e,r) for e,run in runs.items() for r in run['results'] if r['mode']==mode and r['width_model']==wm]
            exp,r=max(candidates,key=lambda p:p[1]['metrics']['joint_accuracy']);m=r['metrics'];ci=m['joint_ci95']
            lines.append(f'| {mode} | {wm} | {exp[-3:]} / {r["model"]} | {m["valid_predictions"]} | {pct(m["hod_accuracy"])} | {pct(m["lod_accuracy"])} | **{pct(m["joint_accuracy"])}** | [{pct(ci[0])} ; {pct(ci[1])}] |')
            rows=journal(exp,r)
            unknown=sum(p['hod'] is None or p['lod'] is None or p['hod_zone'] is None for p in rows)
            bound=(hits(rows).sum()+unknown)/len(rows)
            bests.append(dict(mode=mode,width_model=wm,experiment_id=exp,model=r['model'],metrics=m,
                optimistic_unknown_cases_only=float(bound),unknown_or_missing_cases=unknown,by_year=r['by_year']))
    achieved=any(p['metrics']['joint_accuracy']>=.8 for p in bests)
    lines+=['','**80% atteints dans ce lot.**' if achieved else '**Les80% ne sont pas atteints. Aucun modèle de production validé.**','',
        'Le meilleur résultat est sélectionné sur une validation consultée ; son IC ne corrige pas',
        'la sélection et les essais multiples. Il ne constitue pas une performance finale indépendante.','',
        '## Apport des familles de référence','',
        'Les quatre pistes ont été inspectées dans GitHub et le modèle 🧊, avec les identités et',
        'paramètres réellement accessibles. Quant et Kestrel montrent de petits écarts positifs',
        'dans certaines configurations, mais les IC des apports individuels W1 englobent zéro.',
        'Josh et le challenger autoLIT ne démontrent pas de gain robuste. Réunir les groupes',
        'n’apporte pas de progression nette vers80%. Il ne s’agit pas d’une preuve d’inutilité universelle.','',
        '**LIT manuel : apport exact non mesurable sans journal historique des ancres.**',
        'Le challenger autoLIT est identifié séparément. Les ports Kestrel/Josh sont des versions',
        'de recherche sur contrats non ajustés, pas une certification de parité des originaux ou de B-ADJ.','',
        '## Autres pistes effectivement testées','',
        '- Prix/volume/volatilité/jour de semaine, avec voisinage conjoint et boosting mensuel.',
        '- Fit et calibration des résidus séparés chronologiquement pour le boosting.',
        '- Placement sur le support possible à minuit, avant publication ;34variantes dont un modèle',
        '  direct sans indicateur, basé seulement sur les extrêmes des six heures déjà réalisées.',
        '- VXN/VIX CBOE via FRED, décalés de deux dates ouvrées à18hNY ; huit variantes externes.',
        '  Les comparaisons ci-dessous isolent l’IV du changement de placement.','',
        '| Heure | Cap | Ajout IV à | Δ conjoint (pp) | IC95 (pp) |',
        '|---|---|---|---:|---|']
    for p in paired:
        lo,hi=p['ci95']
        lines.append(f'| {p["mode"]} | {p["width_model"]} | {p["source_model"]} | {100*p["joint_delta"]:.2f} | [{100*lo:.2f} ; {100*hi:.2f}] |')
    lines+=['','Les séries FRED sont historiques et sujettes à révision : le délai conservateur ne',
        'remplace pas des vintages et des horodatages historiques de diffusion certifiés.',
        'Le serveur a ignoré la borne de dates demandée ; seules les lignes2016–2024 ont été',
        'conservées avant parsing numérique, sans intégrer les autres valeurs au modèle.','',
        '## Qualité des données et limite de la réparation seule','',
        'Disponibilité1550/1551à18h et1545/1551àminuit, avec proxy de volatilité explicite',
        'distinct de l’ATR14 quotidien exact. Les23cibles incertaines restent pénalisées.',
        'Le manque de labels n’explique donc qu’une petite partie de l’écart à80%.','']
    for b in bests:
        if b['width_model']!='W1':continue
        lines.append(f'À {b["mode"]}, si les {b["unknown_or_missing_cases"]} cas inconnus/absents du journal fixe devenaient tous des succès, le maximum serait {pct(b["optimistic_unknown_cases_only"])}.')
    lines+=['Ce calcul est un diagnostic contrefactuel des journaux fixes, pas une nouvelle performance',
        'mesurée ni une borne sur tous les futurs modèles. Une nouvelle méthode réentraînée peut',
        'changer d’autres prédictions ; la réparation des seuls cas ouverts ne suffit pas au modèle actuel.','',
        '## Vérification','',
        f'{sum(v["journals"] for v in verify.values())}journaux, {sum(v["rows_verified"] for v in verify.values())}lignes et {sum(v["forecasts_verified"] for v in verify.values())}publications vérifiés.',
        'Hashes et recomputation des métriques réussis ; zéro dépassement de cap, zéro erreur de tick.',
        'Contrôle007 identique aux zones006conditional, aucune perte de succès compatible par',
        'le placement009. Les53tests passent, dont disponibilité, confirmation retardée, causalité,',
        'agrégation, calendrier, frontière finale et distinction fit/calibration.','',
        '## Suites de recherche justifiées','',
        'Les versions testées ne valident pas80%. Il reste à rechercher une information prédictive',
        'supplémentaire : distributions conditionnelles et modèles séparant extrêmes déjà formés',
        'et extensions futures, données externes avec disponibilité historique certifiée, événements',
        'macro annoncés et validation prospective. Ces pistes ne justifient aucun élargissement de',
        'zone ni ouverture anticipée du test final. La mission de performance reste ouverte.','',
        'Rapports détaillés : [ablations](INDICATOR_ABLATIONS_V4.md), [support possible](FEASIBLE_SUPPORT_V5.md).',
        'Protocoles : docs/INDICATOR_ABLATION_V4_PROTOCOL.md, docs/FEASIBLE_SUPPORT_V5_PROTOCOL.md,',
        'docs/IMPLIED_VOLATILITY_V6_PROTOCOL.md. Tous les essais négatifs restent dans le registre.','',
        'Sources : [indicators_TV](https://github.com/NQjohn/indicators_TV), [Kestrel](https://github.com/NQjohn/Kestrel),',
        '[Josh](https://github.com/NQjohn/josh_hod_lod), [layout 🧊](https://www.tradingview.com/chart/XnoIZcf0/),',
        '[CBOE VXN via FRED](https://fred.stlouisfed.org/series/VXNCLS),',
        '[CBOE VIX via FRED](https://fred.stlouisfed.org/series/VIXCLS). Données brutes privées non redistribuées.']
    prose='\n'.join(lines)+'\n'
    # Readable French spacing in prose, without modifying paths, hashes or tables.
    for a,b in [('objectif80%','objectif de 80 %'),('80%','80 %'),('102 variantes','102 variantes'),
        ('1 551 séances2019','1 551 séances 2019'),('W1=50points','W1=50 points'),
        ('caps W1/W2','caps W1/W2'),('4 130snapshots','4 130 snapshots'),
        ('53tests','53 tests'),('23cibles','23 cibles'),('102variantes','102 variantes'),
        ('23cas','23 cas'),('1550/1551à18h','1550/1551 à 18h'),('1545/1551àminuit','1545/1551 à minuit'),
        ('IC95joint','IC95 joint'),('34variantes','34 variantes'),('60 essais','60 essais'),
        ('blocs de10','blocs de 10'),('contre les60','contre les 60'),('de10','de 10'),
        ('journaux,',' journaux,'),('lignes et',' lignes et'),('publications vérifiés',' publications vérifiées'),
        ('du24novembre2026','du 24 novembre 2026')]:
        prose=prose.replace(a,b)
    (ROOT/'reports/RESEARCH_BATCH_V6.md').write_text(prose,encoding='utf-8')
    (ROOT/'results/RESEARCH_BATCH_V6_SUMMARY.json').write_text(json.dumps(bests,indent=2)+'\n')
    (ROOT/'results/IMPLIED_VOLATILITY_V6_PAIRED.json').write_text(json.dumps(paired,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in b.items() if k not in ['by_year','metrics']}|{'joint':b['metrics']['joint_accuracy']} for b in bests],indent=2),flush=True)

if __name__=='__main__':main()
