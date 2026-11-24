"""Report newly replayed support policies, preserving all source experiments."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def pct(x):return f'{100*x:.2f} %'

def main():
    run=read('results/EXP-20261124-009.json');paired=read('results/EXP-20261124-009_PAIRED.json')
    lines=['# Placement à minuit sur le support possible — expérience009','',
        '**34 variantes**, 1 551 séances 2019–2024, mêmes caps W1/W2, aucune lecture de prix >=2025.',
        'À18h, résultats007/008 inchangés : il n’existe pas encore de préfixe de séance.','',
        '## Règle décidée avant le score','',
        'À minuit, le HOD final ne peut être inférieur au haut observé, et le LOD final ne peut',
        'être supérieur au bas observé. Une zone qui chevauche un côté déjà impossible est',
        'translatée avant sa nouvelle publication simulée pour utiliser toute sa largeur du',
        'côté possible. **Largeur exactement conservée**, pas d’élargissement.',
        'La transformation prend uniquement les deux zones sources et les extrema déjà connus.',
        'Tous les journaux006/007/008 restent inchangés ;009 est une nouvelle politique,',
        'pas une réécriture des anciennes prévisions après lecture du vrai HOD/LOD.','',
        'Le modèle observed_only est encore plus simple : HOD du haut déjà vu jusqu’à haut+cap,',
        'LOD de bas−cap au bas déjà vu, arrondis aux ticks sans dépasser le cap. Aucun indicateur',
        'ou apprentissage n’est nécessaire. Il teste directement une autre source d’information :',
        'les six heures de séance déjà réalisées.','',
        '## Tous les résultats','',
        '| Source/modèle | Cap | Prévisions | HOD | LOD | Joint | IC95 joint |','|---|---|---:|---:|---:|---:|---|']
    for r in run['results']:
        m=r['metrics'];ci=m['joint_ci95']
        lines.append(f'| {r["model"]} | {r["width_model"]} | {m["valid_predictions"]} | {pct(m["hod_accuracy"])} | {pct(m["lod_accuracy"])} | {pct(m["joint_accuracy"])} | [{pct(ci[0])} ; {pct(ci[1])}] |')
    lines+=['','## Effet apparié par rapport aux mêmes prévisions avant placement — W1','',
        '| Source | Δ conjoint (pp) | IC95 (pp) | Succès perdus |','|---|---:|---|---:|']
    for r in paired:
        if r['width_model']!='W1':continue
        lo,hi=r['ci95']
        lines.append(f'| {r["model"]} | {100*r["joint_delta"]:.2f} | [{100*lo:.2f} ; {100*hi:.2f}] | {r["successes_lost"]} |')
    best=max((r for r in run['results'] if r['width_model']=='W1'),key=lambda r:r['metrics']['joint_accuracy'])
    lines+=['','## Meilleur résultat observé','',
        f'{best["model"]}, W1 : **{pct(best["metrics"]["joint_accuracy"])}** sur toutes les séances.',
        'La sélection se fait sur une validation déjà consultée ; elle ne constitue pas un test indépendant.','',
        '| Année | Séances | Publications | Joint |','|---|---:|---:|---:|']
    for year,m in best['by_year'].items():lines.append(f'| {year} | {m["sessions"]} | {m["valid_predictions"]} | {pct(m["joint_accuracy"])} |')
    achieved=best['metrics']['joint_accuracy']>=.8
    lines+=['','## Interprétation','',
        '80 % observés atteints dans ce lot.' if achieved else '**L’objectif de 80 % n’est pas atteint.**',
        'L’inclusion du support possible explique pourquoi aucun ancien succès compatible avec le',
        'préfixe ne doit être perdu ; cette propriété est vérifiée séance par séance.',
        'Elle ne permet pas de savoir où se produiront les extrêmes encore à former.',
        'Les 23 cibles inconnues restent pénalisées, ainsi que les six absences à minuit.',
        'Les IC sont des bootstrap par blocs de10, non corrigés des essais multiples.',
        'Le test final reste fermé, les zones demeurent fixes après leur publication et',
        'les contraintes de largeur sont inchangées. Aucun modèle de production n’est activé.','',
        'Protocole : docs/FEASIBLE_SUPPORT_V5_PROTOCOL.md. Anciennes ablations : reports/INDICATOR_ABLATIONS_V4.md.']
    (ROOT/'reports/FEASIBLE_SUPPORT_V5.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (ROOT/'results/FEASIBLE_SUPPORT_V5_SUMMARY.json').write_text(json.dumps(best,indent=2)+'\n')
    print(json.dumps(dict(model=best['model'],metrics=best['metrics']),indent=2),flush=True)

if __name__=='__main__':main()
