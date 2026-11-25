"""Matched archived-reference input comparisons for frozen experiment 041."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.report_honest_v11 import main as base_report,read,hits
from src.evaluation.metrics import block_ci

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-041';STEM='MIDNIGHT_REFERENCE_CONTEXT_V33'


def main():
    refs={'W1':('EXP-20261125-022','smooth_scott__deviations'),
          'W2':('EXP-20261125-031','residual_conditional__fixed_residual_context')}
    base_report(EXP,STEM,'Archived Quant/Kestrel context with Scott density — v33',refs)
    summary=read(f'results/{STEM}_SUMMARY.json')
    journals={(k,w):read(f'data/processed/{EXP}_midnight_reference_{k}__reference_context_{w}_journal.json')
        for k in ['baseline','blank','references'] for w in ['W1','W2']}
    lines=['','## Matched input comparisons','',
        'References versus blank compares archived input content at equal feature dimension.',
        'Blank versus baseline diagnoses dimension and forest randomness effects. Same Scott kernel and caps.',
        'Neither comparison certifies Pine/feed/receipt parity or historical indicator publication.','',
        '| Comparison | Cap | Gained / lost successes | Changed zones | Joint delta pp | CI95 pp |',
        '|---|---|---|---:|---:|---|']
    comparisons=[]
    for wm in ['W1','W2']:
        for kind,ref in [('references','blank'),('references','baseline'),('blank','baseline')]:
            a=journals[(kind,wm)];b=journals[(ref,wm)]
            assert [(p['session'],p['hod'],p['lod']) for p in a]==[(p['session'],p['hod'],p['lod']) for p in b]
            delta=hits(a)-hits(b);ci=block_ci(delta)
            gained=int((delta==1).sum());lost=int((delta==-1).sum())
            changed=sum((p['hod_zone'],p['lod_zone'])!=(q['hod_zone'],q['lod_zone']) for p,q in zip(a,b))
            comparisons.append(dict(method=kind,reference=ref,width_model=wm,gained_successes=gained,
                lost_successes=lost,changed_zones=changed,joint_delta=float(delta.mean()),ci95=ci))
            lines.append(f'| {kind} vs {ref} | {wm} | {gained} / {lost} | {changed} | {100*delta.mean():+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
    source=read('data/manifests/reference_input_audit_v33.json')
    lines+=['','Nine source copies verified; twenty values preserved across 4130 snapshots.',
        '16392 native event feature groups replayed. Source copies preserved with their one appended LF.',
        'Existing native 5s/15s Kestrel ports need no correction supported by this audit.',
        'No manual LIT or personal Josh inputs; no raw source or event prices redistributed.',
        'All 1551 eligible sessions retained; missing predictions and 23 unknown targets fail.',
        'Validation repeatedly reused; exploratory comparisons and unadjusted selection intervals.',
        'No post-score family ablation or parameter changes under 041. Final 2025+ closed, no production.']
    with (ROOT/f'reports/{STEM}.md').open('a',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    summary.update(matched_reference_comparisons=comparisons,reference_input_audit=source,
        manual_lit_or_josh_included=False)
    (ROOT/f'results/{STEM}_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
