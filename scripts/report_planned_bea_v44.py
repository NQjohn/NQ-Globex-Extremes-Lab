"""Initial planned GDP/PIO information; all-session matched comparisons."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-052';STEM='MIDNIGHT_PLANNED_BEA_V44'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Initial planned GDP and Personal Income/Outlays dates — v44',refs,
                report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json')
    audit=read(f'results/{EXP}_BEA_VERIFICATION.json')
    feature_manifest=read('data/manifests/planned_bea_features_v44.json')
    examples=[r for r in read(feature_manifest['output']) if r['mode']=='midnight'
              and '2019-01-01'<=r['session']<='2024-12-31']
    known=sum(r['features']['planned_bea_known']==1 for r in examples);assert len(examples)==1551
    schedules=read(feature_manifest['calendar_config'])
    lines=['','## Matched planned-calendar comparisons','',
        'The main contrast calendar minus availability retains all seven columns and their complete missingness pattern.',
        'Availability minus blank adds source-year and boundary-direction missingness information, not just a single availability flag.',
        'Unknown editions remain missing; a known edition can also have no prior or next event within its own year.',
        f'An initial plan is usable on {known} of 1551 validation sessions. Missing calendar context does not omit forecasts.',
        'PIO is the exact source family Personal Income and Outlays, not an invented PCE price series.',
        'No GDP/PIO values, surprises, actual reschedules or intraday release times enter the model.','',
        '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---:|---:|---:|---|']
    comparisons=[];annual=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_bea_{k}__planned_context_{wm}_journal.json')
              for k in ['baseline','blank','availability','calendar']}
        for a,b in [('blank','baseline'),('availability','blank'),('calendar','availability'),('calendar','baseline')]:
            assert [r['session'] for r in rows[a]]==[r['session'] for r in rows[b]]
            delta=hits(rows[a])-hits(rows[b]);ci=block_ci(delta)
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone'])
                        for p,q in zip(rows[a],rows[b]))
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            comparisons.append(dict(method=a,reference=b,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {a} vs {b} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
        for year in range(2019,2025):
            for kind,rr in rows.items():
                annual.append(dict(width_model=wm,year=year,method=kind,
                    **evaluate([r for r in rr if r['session'].startswith(str(year))])))
    lines+=['','## Annual joint coverage on all eligible sessions','',
        '| Cap | Year | Method | Sessions | Joint % |','|---|---|---|---:|---:|']
    for r in annual:
        lines.append(f'| {r["width_model"]} | {r["year"]} | {r["method"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines+=['','## Source identity and limits','']
    for year,edition in schedules['years'].items():
        lines.append(f'- Initial [{year} OMB plan]({edition["source_url"]}), page3; local SHA {edition["source_sha256"]}.')
    lines+=['',
        'All72dates independently checked against complete rendered page3 tables. Empty months and two-date months are preserved.',
        'The conservative knowledge date is January1 New York under the existing publication evidence; exact historical PDF bytes remain uncertified.',
        'These initial plans can differ from actual releases, especially during the2019shutdown. No claim of a fully revised as-of calendar is made.',
        'All1551eligible sessions remain in the primary denominator. Missing forecasts and unknown targets fail.',
        'Validation repeatedly reused; intervals do not correct selection. Calendar/ATR/vintage/receipt limits remain.',
        'FinalNQ2025+closed, widths unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons,annual_all_methods=annual,
        primary_coverage_denominator=1551,planned_calendar_known_validation_sessions=known,
        bea_verification=audit,source_feature_manifest=feature_manifest,initial_plan_only=True,
        exact_historical_pdf_bytes_certified=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
