"""Report fixed experiment026 and date-known cohorts without excluding sessions."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import evaluate,block_ci
ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-026';STEM='MIDNIGHT_ADVANCE_CALENDAR_V16'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-022','smooth_half_scott__deviations')}
    base_report(EXP,STEM,'Advance macro calendar dates — v16',refs)
    summary=read(f'results/{STEM}_SUMMARY.json');run=read(f'results/{EXP}.json')
    features=read(run['config']['feature_input'])
    cohorts={}
    for p in features:
        if p['mode']!='midnight' or p['session']<'2019-01-01':continue
        f=p['features']
        cohorts[p['session']]='unknown' if f['advance_bls_known']!=1 else (
            'scheduled_BLS_today' if any(f[f'advance_{k}_today']==1 for k in ['CPI','NFP','PPI']) else 'other_known_day')
    assert len(cohorts)==1551
    lines=['','## Cohortes de calendrier connu à minuit','',
        'Ces cohortes utilisent les dates annoncées, pas les résultats des annonces.',
        'Toutes les séances restent dans la métrique principale ; aucun retrait des jours macro.','',
        '| Modèle | Cap | Cohorte | Séances | Publications | HOD % | LOD % | Joint % | Δ vs022 pp | IC95 Δ pp |',
        '|---|---|---|---:|---:|---:|---:|---:|---:|---|']
    all_cohorts=[]
    for r in run['results']:
        wm=r['width_model'];rows=read(f'data/processed/{EXP}_midnight_{r["model"]}_{wm}_journal.json')
        re,rm=refs[wm];reference=read(f'data/processed/{re}_midnight_{rm}_{wm}_journal.json')
        assert [p['session'] for p in rows]==[p['session'] for p in reference]
        count=0
        for name in ['scheduled_BLS_today','other_known_day','unknown']:
            a=[p for p in rows if cohorts[p['session']]==name]
            b=[p for p in reference if cohorts[p['session']]==name]
            m=evaluate(a);count+=len(a)
            if not a:continue
            delta=hits(a)-hits(b);ci=block_ci(delta)
            all_cohorts.append(dict(model=r['model'],width_model=wm,cohort=name,metrics=m,
                delta_vs_022=float(delta.mean()),delta_ci95=ci))
            interval=f'[{100*ci[0]:+.2f}; {100*ci[1]:+.2f}]' if ci else 'insuffisant'
            lines.append(f'| {r["model"]} | {wm} | {name} | {len(a)} | {m["valid_predictions"]} | '
                f'{100*m["hod_accuracy"]:.2f} | {100*m["lod_accuracy"]:.2f} | {100*m["joint_accuracy"]:.2f} | {100*delta.mean():+.2f} | {interval} |')
        assert count==1551
    lines+=['','Les blocs temporels des sous-cohortes suivent leur ordre de séance ; ils ne représentent',
        'pas des blocs calendaires de jours consécutifs. Analyses secondaires exploratoires.',
        'Disponibilité des éditions étayée par citations Census antérieures ; octets historiques exacts non certifiés.',
        'Les features macro historiques v8 restent inchangées ; seules les dix nouvelles variables sont ajoutées.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary['advance_calendar_cohorts']=all_cohorts
    summary['exact_historical_pdf_bytes_certified']=False
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
