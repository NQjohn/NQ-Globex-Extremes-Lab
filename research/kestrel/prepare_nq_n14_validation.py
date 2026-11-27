"""Export frozen development-only initial state; does NOT enroll a trial."""
import json
from pathlib import Path
from . import nq_n01 as core
from . import nq_n14 as model
from .nq_n14_verify import verify
from .nq_q01_cases import cases
from .nq_n14_prospective import checksum,utc,epoch

OUT=core.ROOT/'research/kestrel/nq_n14_validation_20261126';PRIVATE=core.ROOT/'data/databento/nq_n14_validation_20261126'

def main():
    verify();now=utc();paths=['nq_n01.py','nq_q01_cases.py','nq_quality_q01.py','nq_q01_control.py','nq_n03.py','joint_rectangle.py','nq_n14.py','nq_n14_sum.py','nq_n14_prospective.py']
    frozen={f'research/kestrel/{name}':core.digest(core.ROOT/f'research/kestrel/{name}') for name in paths}
    bundle=dict(status='frozen_candidate_validation_not_started',policies={'18:00':'Q01_joint','00:00':'N14_marginal_sum'},
        frozen_sources=frozen,publication_timezone='America/New_York',epsilon_points=20,tick=.25,
        control_manifest_sha256=core.digest(model.control.OUT/'manifest.json'),decision_manifest_sha256=core.digest(model.OUT/'manifest.json'),
        selection_sha256=core.digest(model.OUT/'selection.json'),validation_spec_sha256=core.digest(core.ROOT/'docs/NQ_N14_VALIDATION_SPEC.md'),
        params=json.loads((model.control.OUT/'manifest.json').read_text())['model_params'],
        sklearn_version=json.loads((model.control.OUT/'manifest.json').read_text())['sklearn_version'],
        horizon_sessions=260,primary='midnight paired difference in H+L capture count, not union/joint',
        holdout_integrity_status='not_established_do_not_decode',prospective_feed_adapter='not_connected')
    old={}
    for name in ['development.json','evaluation_private.json']:old.update({(r['day'],r['clock']):r for r in json.loads((model.control.PRIVATE/name).read_text())})
    histories={c:[] for c in ['18:00','00:00']};banks={c:[] for c in histories};ranges=[];cc=cases()
    assert all(c['day']<'2025-01-01' for c in cc)
    for i in range(0,len(cc),2):
        for c in cc[i:i+2]:
            if c['y'] is None:continue
            clock=c['clock'];histories[clock].append(dict(day=c['day'],end=c['end'],available_at=epoch(now),x=c['features'].tolist(),y=c['y'].tolist()))
            r=old[(c['day'],clock)]
            if r['raw_prediction'] is not None:banks[clock].append(dict(day=c['day'],end=c['end'],available_at=epoch(now),publication=c['pub'],fit_end=r['max_fit_label_end'],error=(c['y']-r['raw_prediction']).tolist()))
        c=cc[i]
        if c['target_known']:ranges.append(dict(day=c['day'],end=c['end'],available_at=epoch(now),range=float(c['target'][0]-c['target'][1])))
    state=dict(mode='prepared',created_at_utc=now,enrollment_start=None,runtime_calendar_sha256=None,
        feature_builder_sha256=frozen['research/kestrel/nq_q01_cases.py'],frozen_sources=frozen,bundle_hash=checksum(bundle),
        histories={k:v[-252:] for k,v in histories.items()},banks={k:v[-252:] for k,v in banks.items()},ranges=ranges[-20:],
        last_record_hash=None,pending={},admitted_labels=[],synthetic_tests_only=False,
        initialization_note='only pre2025 Q01 labels/residuals; gap after2024 is unobserved, no silent holdout initialization')
    core.save(OUT/'candidate_bundle.json',bundle);core.save(PRIVATE/'bootstrap_state.json',state)
    core.save(OUT/'prepared_state_metadata.json',dict(status='prepared_not_enrolled_no_prospective_forecast',bundle_hash=state['bundle_hash'],
        state_sha256=core.digest(PRIVATE/'bootstrap_state.json'),histories={k:len(v) for k,v in state['histories'].items()},
        residual_banks={k:len(v) for k,v in state['banks'].items()},D20_source_days=[r['day'] for r in state['ranges']],
        latest_seed_label_end=max(h['end'] for v in state['histories'].values() for h in v),
        source_gap_policy='retain last known observations; record age and include entry/warmup failures after enrollment',holdout_price_rows_read=0))
    print('Prepared private development-only state; no enrollment/feed/forecast')

if __name__=='__main__':main()
