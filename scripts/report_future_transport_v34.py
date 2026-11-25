"""Frozen future-transport contrasts with paired temporal uncertainty."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-042';STEM='MIDNIGHT_FUTURE_TRANSPORT_V34'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Paired future excursion transport — v34',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    support=read(f'results/{EXP}_SUPPORT_VERIFICATION.json')
    comparisons=[]
    lines=['','## Representation and partition contrasts','',
        'Transport versus baseline changes historical-prefix censoring and the resulting Scott atoms/bandwidth.',
        'Learned versus transport changes partition targets. Both preserve same-date future pairs and current barriers.',
        'These are predictive scenarios, not newly observed paths or independently confirmed forecasts.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    for wm in ['W1','W2']:
        rows={k:read(f'data/processed/{EXP}_midnight_future_{k}__deviations_{wm}_journal.json')
            for k in ['baseline','transport','learned']}
        for kind,ref in [('transport','baseline'),('learned','transport'),('learned','baseline')]:
            a,b=rows[kind],rows[ref]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
    lines+=['','Support, barriers, state probabilities and CDF zone masses reconstructed from closed source history.',
        'See EXP-20261125-042_SUPPORT_VERIFICATION.json for aggregate audit details.',
        'All 1551 sessions retained, missing predictions and 23 unknown targets fail.',
        'Validation repeatedly reused; intervals do not correct for model selection.',
        'Calendar, ATR, receipts and vintages retain existing limitations. Final 2025+ closed; caps unchanged; no production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(future_transport_comparisons=comparisons,support_verification=support,
        raw_future_pairs_preserved=True)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
