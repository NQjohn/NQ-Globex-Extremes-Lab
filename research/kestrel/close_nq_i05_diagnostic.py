"""Save diagnostic/proposal handoff only; never modifies fitted I05 artifacts."""
import json
from pathlib import Path
from . import nq_i05 as run
from . import nq_n01 as core


def main():
    run.verify();paths=[run.OUT/'pre2026_score_diagnostic.json',run.OUT/'within_day_auc_supplement.json',core.ROOT/'docs/NQ_I05_DIAGNOSTIC_CONCLUSIONS.md',core.ROOT/'docs/NQ_I06_CONTINUATION_POLICY_PROPOSAL.md']
    core.save(run.OUT/'diagnostic_handoff.json',dict(status='pre2026_diagnostics_completed_I06_proposal_only',sha256={str(p):core.digest(p) for p in paths},I05_local_commit='e4a2f91',active_workers=[],new_fits=0,new_thresholds=0,new_2026_model_evaluation=False,next='review_I06_policy_continuation_protocol_before_implementation',push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I05 diagnostic terminé ; I06 protocole seulement\n\n[Conclusions](NQ_I05_DIAGNOSTIC_CONCLUSIONS.md) : rang intra-journée2021–23 H0,647/L0,530, raw et calibré identiques ; L2025 à0,406. Pas un gain de politique. [I06 proposition](NQ_I06_CONTINUATION_POLICY_PROPOSAL.md) : deux améliorations bornées de continuation, ni prochain candidat confondu avecoptimal ni maxoracle ; aucun fit/implémentation. I05clos e4a2f91, aucunworkeractif, R2intact, pushnonretenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I05 closed negative; pre2026 discrimination diagnostics complete; I06 continuation proposal only',report='docs/NQ_I05_DIAGNOSTIC_CONCLUSIONS.md',resume='research/kestrel/nq_i05_2026/diagnostic_handoff.json',next_family='review I06 two bounded policy improvements, no implementation or fit yet',I06_proposal='docs/NQ_I06_CONTINUATION_POLICY_PROPOSAL.md')
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode('utf-8'));print('Diagnostics archived, I06 proposal only, no active worker')


if __name__=='__main__':main()
