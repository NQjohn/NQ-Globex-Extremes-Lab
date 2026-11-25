"""Descriptive error/oracle audit only; no new selector is evaluated here."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from src.models.regime_ensemble_v9 import load_experts,EXPERTS,expert_key,joint_hit
from src.prediction.zones import width

ROOT=Path(__file__).resolve().parents[1]


def main():
    sources,manifest=load_experts(str(ROOT))
    lines=['# Audit des erreurs à minuit et complémentarité des experts','',
        '25 novembre2026. Diagnostic **après réalisation**, distinct de l’évaluation017.',
        '1551 séances éligibles2019–2024, absences et23 cibles inconnues restent des échecs.',
        'Réserve finale fermée. Aucun nouveau sélecteur n’est évalué dans ce document.',
        'La bibliothèque de17experts était fixée avant ce calcul descriptif.','',
        '| Cap | Meilleur expert fixe de la bibliothèque | Joint | Union oracle après coup | Désaccord de couverture |',
        '|---|---|---:|---:|---:|']
    audit={};forecasts_checked=0
    for wm,experts in sources.items():
        names=list(experts);sessions=sorted(next(iter(experts.values())))
        assert len(sessions)==1551
        first=experts[names[0]]
        for source in experts.values():
            assert sorted(source)==sessions
            for sid in sessions:
                assert source[sid]['truth']==first[sid]['truth']
                row=source[sid]
                if row['hod_zone'] is None or row['lod_zone'] is None:continue
                forecasts_checked+=1;cap=width(wm,row['anchor'])
                assert row['width_cap']==cap
                for key in ['hod_zone','lod_zone']:
                    lo,hi=row[key]
                    assert 0<=hi-lo<=cap+1e-9 and lo*4==round(lo*4) and hi*4==round(hi*4)
                assert row['hod_zone'][0]>=row['observed'][0] and row['lod_zone'][1]<=row['observed'][1]
        h=np.asarray([[joint_hit(experts[name][sid]) for name in names] for sid in sessions])
        best=int(np.argmax(h.mean(axis=0)));union=h.max(axis=1)
        disagree=(h.max(axis=1)>h.min(axis=1))
        lines.append(f'| {wm} | {names[best]} | {100*h[:,best].mean():.2f}% | {100*union.mean():.2f}% | {100*disagree.mean():.2f}% |')
        yearly={y:dict(sessions=sum(s.startswith(y) for s in sessions),
            best_fixed=float(h[[s.startswith(y) for s in sessions],best].mean()),
            oracle_union=float(union[[s.startswith(y) for s in sessions]].mean())) for y in map(str,range(2019,2025))}
        audit[wm]=dict(sessions=len(sessions),library=len(names),best_expert=names[best],
            joint=float(h[:,best].mean()),oracle_union=float(union.mean()),
            disagreement=float(disagree.mean()),by_year=yearly)
        if wm=='W1':
            truth=[first[sid] for sid in sessions if first[sid]['truth'][0] is not None and first[sid]['observed'] is not None]
            dh=np.array([r['truth'][0]-r['observed'][0] for r in truth])
            dl=np.array([r['observed'][1]-r['truth'][1] for r in truth])
            audit[wm]['known_prefix_toy_50_points']=dict(
                known_targets=len(truth),both_extensions_le50=float(((dh<=50)&(dl<=50)).sum()/1551),
                high_extension_median=float(np.median(dh)),low_extension_median=float(np.median(dl)))
    lines+=['','## Détail annuel W1','',
        '| Année | Séances | Expert fixe global W1 | Oracle après coup |','|---|---:|---:|---:|']
    for y,r in audit['W1']['by_year'].items():
        lines.append(f'| {y} | {r["sessions"]} | {100*r["best_fixed"]:.2f}% | {100*r["oracle_union"]:.2f}% |')
    p=audit['W1']['known_prefix_toy_50_points']
    lines+=['','## Lecture et limites','',
        f'Placer systématiquement HOD dans[Hconnu,Hconnu+50] et LOD dans[Lconnu−50,Lconnu] '
        f'couvrirait{100*p["both_extensions_le50"]:.2f}%des1551séances, après pénalisation des cibles inconnues.',
        f'Parmi les{p["known_targets"]}cibles connues, médiane des extensions restantes '
        f'H={p["high_extension_median"]:.2f}points, L={p["low_extension_median"]:.2f}points.',
        'Ce calcul décrit la difficulté ; il ne sélectionne pas un état réel courant pour prédire.',
        'L’union oracle indique seulement qu’au moins un expert a couvert les deux extrêmes.',
        'Elle nécessite de connaître les extrêmes réalisés pour choisir le bon expert :',
        '**ce n’est pas une performance de prévision réalisable, ni une borne universelle.**',
        'Le sélecteur causal n’utilise jamais cette union sur la séance courante.',
        'Une union supérieure à30% montre une complémentarité de la bibliothèque,',
        'sans démontrer qu’un routage disponible àminuit saurait l’exploiter.',
        'Le choix des sources sur une validation déjà consultée conserve un biais de sélection.',
        f'Contrôle exhaustif des{forecasts_checked}prévisions sources valides : aucune violation',
        'de cap, largeur totale, tick0,25 ou support du préfixe, y compris009/007_baseW2.',
        'Tous les journaux sources sont locaux privés ; seules statistiques et empreintes sont publiées.']
    (ROOT/'reports/MIDNIGHT_ERROR_AUDIT_V9.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
