"""Report frozen experiment031, including causal calibration cohorts."""
import json,sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-031';STEM='MIDNIGHT_FORECAST_RESIDUAL_V23'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-027','smooth_scott__native_compact')}
    base_report(EXP,STEM,'Closed forecast residual calibration — v23',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    lines=['','## Calibration et provenance','',
        'Les sources sont des simulations historiques as-of, pas des publications prospectives de2019–2024.',
        'Leurs erreurs ne deviennent accessibles qu’après clôture. Les références ont été choisies sur validation consultée.',
        'Les sources originales et leurs manifests sont vérifiés par hash ; les zones originales restent inchangées.',
        'W2 hérite du délai natif supposé60s, sans horodatages de réception certifiés.','',
        '| Modèle | Cap | Cohorte déterminée à publication | Séances | Succès conjoints | Joint % |',
        '|---|---|---|---:|---:|---:|']
    cohorts=[];modes=[]
    for r in run['results']:
        rows=read(f'data/processed/{EXP}_midnight_{r["model"]}_{r["width_model"]}_journal.json')
        groups={'source_absente':[],'warmup_copie':[],'calibration':[]}
        mode=Counter()
        for p in rows:
            m=p
            if p.get('hod_zone') is None:key='source_absente'
            elif m.get('fallback'):key='warmup_copie'
            else:key='calibration'
            groups[key].append(p)
            mode[m.get('residual_calibration_mode',key)]+=1
        assert sum(map(len,groups.values()))==1551
        for key,rr in groups.items():
            n=len(rr);success=int(hits(rr).sum());score=success/n if n else None
            cohorts.append(dict(model=r['model'],width_model=r['width_model'],cohort=key,
                sessions=n,joint_successes=success,joint_accuracy=score))
            lines.append(f'| {r["model"]} | {r["width_model"]} | {key} | {n} | {success} | {100*score:.2f} |' if n else
                f'| {r["model"]} | {r["width_model"]} | {key} | 0 | 0 | — |')
        modes.append(dict(model=r['model'],width_model=r['width_model'],counts=dict(mode)))
    lines+=['','Les cohortes dépendent de la disponibilité et du nombre d’erreurs closes, jamais de la cible courante.',
        'Chaque score principal conserve1551séances, dont23cibles noncertifiables comptées en échecs.',
        'La copie de warmup ne constitue pas un gain nouveau. Les scénarios résiduels sont des distributions de modèle.',
        'Aucune nouvelle observation de marché fabriquée, aucun ajustement rétrospectif des zones sources.',
        'Aucun choix de méthode par année ou après observation de la séance. Test final fermé, aucune activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(calibration_cohorts=cohorts,calibration_modes=modes,
        historical_sources_are_retrospective_asof_simulations=True,original_source_zones_unchanged=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
