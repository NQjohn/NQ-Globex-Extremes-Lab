"""Archive the failed anticipation gate without changing frozen execution."""
import json
from . import nq_i08 as run
from . import nq_n01 as core


def main():
    run.verify()
    result=json.loads((run.OUT/'evaluation_pre2026.json').read_text())
    audit=json.loads((run.OUT/'independent_audit.json').read_text())
    assert not result['gate_passed'] and audit['status'].startswith('PASS')
    core.save(run.OUT/'resume.json',dict(status='closed_failed_anticipation_gate',n=775,joint_full=dict(M=74,U=20),joint_strict1m=dict(M=18,U=20),audit='PASS',active_workers=[],no2026_model_evaluation=True,report='docs/NQ_I08_CLOSEOUT.md',next='I09 asynchronous clocks and future objective; protocol only',push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md'
    p.write_bytes(('## I08 clos : gate anticipation échoué\n\n[Clôture](NQ_I08_CLOSEOUT.md) : joint complet M74/U20 sur775, joint strict minute M18/U20. Audit PASS, aucun worker actif, aucun test2026. [I09 proposé](NQ_I09_ASYNCHRONOUS_FUTURE_OBJECTIVE_PROTOCOL.md) : horaires causaux par côté, contraste full/future sur mêmes horaires ; pas encore de fit. R2 intact, aucun push retenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json'
    s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:])
    state.update(status='I08 closed failed anticipation gate; I09 protocol before fit',report='docs/NQ_I08_CLOSEOUT.md',resume='research/kestrel/nq_i08_joint_modal_pre2026/resume.json',next_family='I09 common causal side clocks; full versus strict-future modal reward',I08=dict(gate_passed=False,n=775,joint_full_M=74,joint_full_U=20,joint_strict1m_M=18,joint_strict1m_U=20,audit='PASS',no2026_model_evaluation=True))
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode())
    print('I08 closed; no active worker; I09 protocol only',flush=True)


if __name__=='__main__':main()
