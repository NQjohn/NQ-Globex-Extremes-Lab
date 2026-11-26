"""EXP061 report; failed gates retain diagnostics but prohibit ranking."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.evaluation.metrics import evaluate,block_ci
from scripts.report_correlated_renderer_v55 import hits

EXP='EXP-20261126-061'
KINDS=('baseline','blank','quality','values')
CAPS=('W1','W2')
STEM='MIDNIGHT_FED_POLICY_CONTEXT_V54'
REFERENCES={'W1':('EXP-20261125-022','smooth_scott__deviations'),
            'W2':('EXP-20261126-054','residual_curve_values__fixed_curve_context')}


def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8'))


def gate(replay,feature,source,generic,freeze):
    checks={
      'prediction':replay.get('audit_passed') is True and replay.get('errors')==[]
        and replay.get('final_freeze')==freeze and replay.get('comparisons')==12408
        and replay.get('baseline_reference_rows')==3102 and replay.get('nonmissing_forecasts')==12360
        and replay.get('missing_forecast_rows')==48 and replay.get('monthly_reconstructions')==288
        and replay.get('all_eligible_sessions')==1551
        and replay.get('support_records_per_method')=={'fed_'+k:1545 for k in KINDS}
        and replay.get('unknown_targets_by_journal')=={'fed_'+k+':'+c:23 for k in KINDS for c in CAPS}
        and replay.get('reference_unknown_targets')=={c:23 for c in CAPS},
      'feature':feature.get('audit_passed') is True and feature.get('errors')==[]
        and all(feature.get('counts',{}).get(k)==v for k,v in
          {'rows':4130,'midnight_rows':2065,'training_midnights':514,'validation_rows':1551}.items()),
      'source':source.get('global_audit_passed') is True
        and source.get('conditional_r1_documentary_review_passed') is True
        and source.get('evidence_level')=='conditional dated-primary-text documentary support',
      'generic':generic.get('metric_and_state_recomputation')=='passed' and generic.get('sha256')=='passed'
        and generic.get('rows_verified')==12408 and generic.get('forecasts_verified')==12360
        and generic.get('holdout_price_rows_read')==0}
    return checks


def population(rows):
    assert len(rows)==1551 and len({r['session'] for r in rows})==1551
    assert all('2019-01-01'<=r['session']<='2024-12-31' for r in rows)
    metrics=evaluate(rows)
    assert metrics['sessions']==1551 and metrics['missing_predictions']==6 and metrics['unscorable_targets']==23
    return metrics


def comparison(rows,reference):
    assert [(r['session'],r['hod'],r['lod']) for r in rows]==[(r['session'],r['hod'],r['lod']) for r in reference]
    delta=hits(rows)-hits(reference)
    return dict(sessions=len(rows),gained_successes=int((delta==1).sum()),lost_successes=int((delta==-1).sum()),
      changed_zones=sum((a['hod_zone'],a['lod_zone'])!=(b['hod_zone'],b['lod_zone']) for a,b in zip(rows,reference)),
      joint_delta=float(delta.mean()),ci95=block_ci(delta,block=10,repetitions=2000,seed=271828))


def bound_journal(name,manifest):
    entries=[r for r in manifest['journals'] if r['file'].replace('\\','/')==name]
    assert len(entries)==1
    raw=(ROOT/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==entries[0]['sha256']
    return json.loads(raw)


def main():
    run=read(f'results/{EXP}.json');manifest=read(f'data/manifests/{EXP}.json')
    replay=read('results/FED_POLICY_PREDICTIONS_V54_INDEPENDENT_AUDIT.json')
    feature=read('results/FED_POLICY_CONTEXT_V54_INDEPENDENT_AUDIT.json')
    source=read('results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json')
    generic=read(f'results/{EXP}_VERIFICATION.json')
    checks=gate(replay,feature,source,generic,run['code_commit']);passed=all(checks.values())
    rows={c:{k:bound_journal(f'data/processed/{EXP}_midnight_fed_{k}__fed_policy_context_{c}_journal.json',manifest)
      for k in KINDS} for c in CAPS}
    metrics=[];annual=[];future=[];matched=[];references=[]
    for cap in CAPS:
        exp,method=REFERENCES[cap]
        ref=bound_journal(f'data/processed/{exp}_midnight_{method}_{cap}_journal.json',read(f'data/manifests/{exp}.json'))
        population(ref)
        for kind in KINDS:
            rr=rows[cap][kind];mm=population(rr)
            saved=next(r for r in run['results'] if r['width_model']==cap and r['model']==f'fed_{kind}__fed_policy_context')
            assert saved['metrics']==mm
            metrics.append(dict(width_model=cap,method=kind,**mm))
            references.append(dict(width_model=cap,method=kind,reference_experiment=exp,reference_model=method,**comparison(rr,ref)))
            for year in range(2019,2025):annual.append(dict(width_model=cap,method=kind,year=year,
              **evaluate([r for r in rr if r['session'].startswith(str(year))])))
            fm=evaluate([{**r,'hod':r['future_hod'],'lod':r['future_lod']} for r in rr])
            assert saved['future_only_metrics']==fm
            future.append(dict(width_model=cap,method=kind,**fm))
        for kind,other in (('values','quality'),('quality','blank'),('blank','baseline'),('values','baseline')):
            matched.append(dict(width_model=cap,method=kind,reference=other,primary=(kind,other)==('values','quality'),
              **comparison(rows[cap][kind],rows[cap][other])))
    summary=dict(experiment_id=EXP,freeze=run['code_commit'],audit_gates=checks,rank_eligible=passed,
      status='AUDITED_EXPLORATORY' if passed else 'GLOBAL_INVALID_DIAGNOSTIC_UNRANKED',
      primary_coverage_denominator=1551,primary_contrast='values-quality',all_method_metrics=metrics,
      matched_comparisons=matched,frozen_reference_comparisons=references,annual_all_methods=annual,
      future_only_all_methods=future,bootstrap=dict(block=10,repetitions=2000,seed=271828),
      diagnostic_observed_target30=any(r['joint_accuracy']>=.3 for r in metrics),
      validated_target30=passed and any(r['joint_accuracy']>=.3 for r in metrics),
      source_evidence_level='conditional dated-primary-text documentary support',
      visual_certification=False,forensic_certification=False,exhaustive_absence_certification=False,
      final_test_opened=False,production_allowed=False)
    lines=['# Midnight Fed policy context v54','',summary['status'],'',
      'ALL1551 is the denominator. Six missing forecasts and 23 unknown targets per journal remain failures.',
      'Primary contrast: values minus quality. Caps, original forest weights and Scott rules remain frozen.','',
      '| Method | Cap | Joint successes / ALL1551 | Joint % |','|---|---|---:|---:|']
    for r in metrics:lines.append(f"| {r['method']} | {r['width_model']} | {r['fully_successful']}/1551 | {100*r['joint_accuracy']:.6f} |")
    lines+=['','Matched contrasts (exploratory circular block10 / 2000 / seed271828):','']
    for r in matched:lines.append(f"- {r['width_model']} {r['method']} minus {r['reference']}: {100*r['joint_delta']:+.6f} pp; CI95 {list(100*x for x in r['ci95'])}.")
    lines+=['','All annual, future-only and frozen022-W1/054-W2 comparisons are preserved in the summary JSON.',
      'Source admission is conditional R1 dated-primary-text documentary support, not visual, forensic or exhaustive-absence certification.',
      'Active-target and ALL-evidence provenance are distinct. Inherited ATR proxy, calendar, contract/source and IV-vintage limitations remain.',
      'The audit shares the original forest and renderer. Only predictive mass uses predeclared absolute1e-12; zones, supports and weights require exact identity.',
      'Validation is repeatedly consulted; intervals are exploratory and unadjusted for adaptive selection. No production promotion or final-test opening is authorized.',
      'A failed gate leaves all metrics diagnostic and unranked; it cannot establish30%. No feature/window/source/grid tuning follows this bounded contrast.','']
    outputs=[(f'reports/{STEM}.md','\n'.join(lines)),(f'results/{STEM}_SUMMARY.json',json.dumps(summary,indent=2)+'\n')]
    assert all(not (ROOT/p).exists() for p,_ in outputs)
    for name,text in outputs:
        with (ROOT/name).open('x',encoding='utf-8',newline='\n') as stream:stream.write(text)


if __name__=='__main__':main()
