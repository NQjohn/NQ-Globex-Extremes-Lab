"""Independent chronological reconstruction of Q01 D20 from frozen old labels."""
import json
import numpy as np
from . import nq_n01 as core
from .nq_geometry_cases import cases as original
from .nq_q01_cases import cases as revised

def main():
    old=original();new=revised()
    audit=json.loads((core.ROOT/'research/kestrel/nq_q01_20261126/audit.json').read_text())
    bad={r['day'] for r in audit['sessions']};history=[];changed=0;removed=0
    assert len(old)==len(new)==4130
    for i in range(0,len(old),2):
        for a,b in zip(old[i:i+2],new[i:i+2]):
            for k in ['day','clock','pub','end','contract','anchor','anchor_age_seconds','calendar_verified']:
                assert a[k]==b[k],(a['day'],k)
            for k in ['past','post']:
                if a[k] is None:assert b[k] is None
                else:np.testing.assert_array_equal(a[k],b[k])
            expected=float(np.median([r['range'] for r in history[-20:]])) if len(history)>=20 else np.nan
            np.testing.assert_allclose(b['scale'],expected,equal_nan=True,rtol=0,atol=0)
            assert all(r['end']<b['pub'] for r in history)
            assert b['target_known']==(a['target_known'] and a['day'] not in bad)
            if b['target_known']:np.testing.assert_array_equal(a['target'],b['target'])
            else:assert b['y'] is None and b['target'] is None
            changed+=not np.isclose(a['scale'],b['scale'],equal_nan=True)
        a=old[i];b=new[i]
        removed+=a['target_known'] and not b['target_known']
        if b['target_known']:
            history.append(dict(day=a['day'],end=a['end'],range=float(a['target'][0]-a['target'][1])))
    assert removed==13 and len(history)==1964
    core.save(core.ROOT/'research/kestrel/nq_q01_20261126/case_audit.json',dict(cases=4130,
        daily_denominator=2065,known_targets=len(history),newly_unknown=removed,
        scale_changed_case_count=int(changed),D20_independently_reconstructed=True,
        all_D20_sources_closed_before_publication=True,contracts_anchors_prefix_post_unchanged=True,
        quarantined_targets_and_labels_absent=True,holdout_price_rows_read=0))
    print('Q01 case audit PASS',len(history),changed)

if __name__=='__main__':main()
