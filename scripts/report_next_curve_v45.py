"""Observed cross-maturity context: full-denominator matched comparisons."""
import json,sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci,evaluate

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261126-053';STEM='MIDNIGHT_NEXT_CURVE_V45'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Observed next-quarter NQ context in matched event buckets — v45',refs,
                report_date='26 novembre 2026')
    summary=read(f'results/{STEM}_SUMMARY.json');audit=read(f'results/{EXP}_CURVE_VERIFICATION.json')
    features=read('data/manifests/next_curve_features_v45.json')
    examples=[r for r in read(features['output']) if r['mode']=='midnight' and '2019-01-01'<=r['session']<='2024-12-31']
    assert len(examples)==1551
    available=sum(r['features']['next_curve_available']==1 for r in examples)
    reasons=dict(Counter(r['next_curve_reason'] for r in examples if r['features']['next_curve_available']==0))
    lines=['','## Matched next-quarter context comparisons','',
        'Values minus quality retains the flag, aligned-record fraction, bucket age and complete missingness pattern.',
        'Four value inputs are last/mean/change of next-close minus front-close, divided by known ATR, and the log-volume ratio on those same observed5m records.',
        'The front close comes from its native5s bucket containing the next contract last OHLCV1s record timestamp.',
        'No synchronous quote, full-prefix volume, aggressor flow, fair value or sentiment measurement is claimed.',
        f'Context is available on {available} of1551validation sessions; unavailable reasons: {json.dumps(reasons,sort_keys=True)}.',
        'Missing context uses original imputation and does not omit publications.','',
        '| Comparison | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---:|---:|---:|---|']
    comparisons=[];annual=[]
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_curve_{k}__curve_context_{wm}_journal.json')
              for k in ['baseline','blank','quality','values']}
        for a,b in [('blank','baseline'),('quality','blank'),('values','quality'),('values','baseline')]:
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
    lines+=['','## Source interpretation and limits','',
        'Metadata feasibility preceded any new source-value analysis. Raw5m close-event skew had median95seconds, so it was not treated as synchronous.',
        'The chosen same5s bucket limits observational timing mismatch under the source aggregation convention; actual last-trade and receipt times remain unknown.',
        'Both5m records and front5s bucket must be closed plus a fixed60second assumed delivery lag. This is not receipt certification.',
        'No missing bars are filled or treated as zero trades. Mean and volume ratio describe observed alignable records, not an unobserved complete prefix.',
        'The next-quarter label uses the existing as_of-relative expiry parser, not a certified security master. Ambiguous aliases or duplicates produce missing context.',
        'Prices are raw unadjusted outrights. No cross-roll TR, return adjustment, new ATR or target-calendar change is introduced.',
        'All1551sessions remain in the primary denominator; missing forecasts and unknown targets fail.',
        'Repeated validation and unadjusted intervals do not provide independent confirmation. Calendar/ATR/vintage/receipt limits remain.',
        'FinalNQ2025+closed, W1/W2 unchanged, no production activation.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_comparisons=comparisons,annual_all_methods=annual,
        primary_coverage_denominator=1551,curve_available_validation_sessions=available,
        unavailable_validation_reasons=reasons,curve_verification=audit,source_feature_manifest=features)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
