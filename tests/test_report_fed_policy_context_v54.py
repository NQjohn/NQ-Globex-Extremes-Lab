from copy import deepcopy
import pytest
from scripts.report_fed_policy_context_v54 import gate,population,KINDS,CAPS


def fixtures():
    replay=dict(audit_passed=True,errors=[],final_freeze='a'*40,comparisons=12408,
      baseline_reference_rows=3102,nonmissing_forecasts=12360,missing_forecast_rows=48,
      monthly_reconstructions=288,all_eligible_sessions=1551,
      support_records_per_method={'fed_'+k:1545 for k in KINDS},
      unknown_targets_by_journal={'fed_'+k+':'+c:23 for k in KINDS for c in CAPS},
      reference_unknown_targets={c:23 for c in CAPS})
    feature=dict(audit_passed=True,errors=[],counts=dict(rows=4130,midnight_rows=2065,training_midnights=514,validation_rows=1551))
    source=dict(global_audit_passed=True,conditional_r1_documentary_review_passed=True,
      evidence_level='conditional dated-primary-text documentary support')
    generic=dict(metric_and_state_recomputation='passed',sha256='passed',rows_verified=12408,
      forecasts_verified=12360,holdout_price_rows_read=0)
    return [replay,feature,source,generic]


def test_positive_gate():assert all(gate(*fixtures(),'a'*40).values())


@pytest.mark.parametrize('index,key,value',[(0,'audit_passed',1),(0,'comparisons',12360),
 (0,'monthly_reconstructions',287),(0,'errors',['failure']),(1,'audit_passed',False),
 (2,'conditional_r1_documentary_review_passed',1),(3,'forecasts_verified',12408),
 (3,'holdout_price_rows_read',1)])
def test_failed_gate_stays_unranked(index,key,value):
    data=deepcopy(fixtures());data[index][key]=value
    assert not all(gate(*data,'a'*40).values())


def test_all_denominator_keeps_missing_unknown():
    from datetime import date,timedelta
    rows=[]
    for i in range(1551):
        rows.append(dict(session=(date(2019,1,1)+timedelta(days=i)).isoformat(),
          hod=None if i<23 else 1,lod=None if i<23 else 1,
          hod_zone=None if i<6 else [0,2],lod_zone=None if i<6 else [0,2]))
    metrics=population(rows)
    assert metrics['sessions']==1551 and metrics['fully_successful']==1528
    assert metrics['joint_accuracy']==1528/1551
    with pytest.raises(AssertionError):population(rows[6:])
