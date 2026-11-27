"""Record selected mechanism/protocol only; no source read or model fit."""
import json
from . import nq_n01 as core


def main():
    out=core.ROOT/'research/kestrel/nq_i07_remaining_pre2026';out.mkdir(exist_ok=True)
    paths=[core.ROOT/'docs/NQ_I07_MECHANISM_COMPARISON.md',core.ROOT/'docs/NQ_I07_REMAINING_PROJECTION_PROTOCOL.md',core.ROOT/'docs/NQ_I07_PATH_ANTICIPATION_PROTOCOL.md']
    core.save(out/'proposal_manifest.json',dict(status='selected_mechanism_A_protocol_only_no_fit',sha256={str(p):core.digest(p) for p in paths},previous_completed_I06_commit='aebdc1c',alternative_path_protocol='retained_not_selected_not_executed',new_2026_evaluation=False,active_workers=[],new_sources=0,primary_mission_joint_target=.5,intermediate_gate_not_replacing_mission=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I06 clos ; I07 projection restante retenue, protocole seulement\n\n[Comparaison de trois mécanismes](NQ_I07_MECHANISM_COMPARISON.md), puis [protocole retenu](NQ_I07_REMAINING_PROJECTION_PROTOCOL.md) : projection de prix restant09:25NY, sans limite de distance actuelle, P/U/R et gate pré2026. Aucunfit/scoreI07 ; trajetH1H4 conservé nonretenu, source externe insuffisante. I06négatif audité commit aebdc1c ; aucunworkeractif, R2intact, aucunpushretenté.\n\n').encode()+p.read_bytes())
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';s=p.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=s.index(marker)+len(marker);state,end=json.JSONDecoder().raw_decode(s[start:]);state.update(status='I06 closed negative; 3mechanisms compared; I07 remaining-price projection selected protocol only',report='docs/NQ_I06_CLOSEOUT.md',resume='research/kestrel/nq_i07_remaining_pre2026/proposal_manifest.json',next_family='I07 direct remaining-price projection at09:25; implement/test/freeze before pre2026 fit; no 2026 evaluation if gate fails',I07_protocol='docs/NQ_I07_REMAINING_PROJECTION_PROTOCOL.md',I07_comparison='docs/NQ_I07_MECHANISM_COMPARISON.md')
    p.write_bytes((s[:start]+json.dumps(state,ensure_ascii=False,indent=2).replace('\n','\n  ')+s[start+end:]).encode('utf-8'));print('I07 protocol only recorded; no fit, no worker')


if __name__=='__main__':main()
