"""Scientific decision and immutable local handoff for the bounded N16 lot."""
import json
from pathlib import Path
import numpy as np
from . import nq_n16 as model

def main():
    model.verify();core=model.core;ev=json.loads((model.OUT/'evaluation.json').read_text());audit=json.loads((model.OUT/'independent_audit.json').read_text());coverage=json.loads((model.source.OUT/'coverage_audit.json').read_text());rows=[]
    for name in ['development.json','evaluation_private.json']:rows+=json.loads((model.PRIVATE/name).read_text())
    cases={(c['day'],c['clock']):c for c in model.cases()};equality={};errors={}
    for cohort in ['validation','evaluation']:
        rr=[r for r in rows if r['cohort']==cohort];reference={r['day']:r for r in rr if r['method']=='reference11'};quality=[r for r in rr if r['method']=='quality13']
        equality[cohort]=dict(sessions=len(quality),quality_levels_equal_reference=sum(r['levels']==reference[r['day']]['levels'] for r in quality),quality_status_equal_reference=sum(r['forecast']==reference[r['day']]['forecast'] for r in quality))
    for method in model.METHODS:
        rr=[r for r in rows if r['cohort']=='evaluation' and r['method']==method and r['forecast'] and r['target_known']]
        errors[method]=dict(n=len(rr),C_MAE=float(np.mean([r['geometry']['center_abs'] for r in rr])),R_MAE=float(np.mean([r['geometry']['range_abs'] for r in rr])),sides={s:dict(MAE=float(np.mean([r['error'][i] for r in rr])),bias=float(np.mean([r['levels'][i]-cases[(r['day'],r['clock'])]['target'][i] for r in rr]))) for i,s in enumerate(['H','L'])})
    core.save(model.OUT/'supplement.json',dict(source_coverage=coverage['summary'],quality_reference_equality=equality,errors=errors))
    d=ev['paired']['quality13/future_sum'];u=ev['paired']['quality13/future_union'];gain=d['ci95'][0]>0
    status='exploratory positive matched future-side contrast, not independent confirmation' if gain else 'bounded N16 contrast completed; no robust future-side gain established'
    with (core.ROOT/'docs/NQ_N16_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Décision scientifique\n\n'+status+'. Choix de validation conservé :'+ev['choice']+'. Aucun réglage après ces scores, aucun nouveau test2026.\n\n')
        for cohort,z in coverage['summary'].items():f.write(f"Source,{cohort} :{z['available']}/{z['sessions']}contextes disponibles ; raisons{z['reasons']}. Aucune séance retirée.\n\n")
        for cohort,z in equality.items():f.write(f"{cohort} : quality13 reproduit les niveaux de reference11 sur{z['quality_levels_equal_reference']}/{z['sessions']}jours et son statut sur{z['quality_status_equal_reference']}/{z['sessions']}. Une identité est une duplication, pas une confirmation indépendante.\n\n")
        for m,z in ev['results'].items():
            er=errors[m];f.write(f"{m} : publications{z['forecasts']}/259,inconnues{z['unknown_targets']},passé-seul{z['captures']['past_only']['count']},mixte{z['captures']['mixed']['count']},frontière{z['captures']['boundary_capture']['count']}. MAE H{er['sides']['H']['MAE']:.2f},L{er['sides']['L']['MAE']:.2f},biais H{er['sides']['H']['bias']:+.2f},L{er['sides']['L']['bias']:+.2f},C_MAE{er['C_MAE']:.2f},R_MAE{er['R_MAE']:.2f},n={er['n']}. Contacts futurs niveau H/L{z['H']['future_level_contacts']}/{z['L']['future_level_contacts']},zone{z['H']['future_zone_contacts']}/{z['L']['future_zone_contacts']},distincts des captures.\n\n")
        f.write('L’information existe dans le cache et passe les tests de construction, ce qui ne suffit pas à démontrer un progrès prédictif. Aucun plafond universel ou formule cachée n’est déduit des échecs. Ne pas retuner signe/durée/range/lag/fenêtre/résolution après ce lot. Les données2017–2024sont réutilisées ;2026est déjà consommé parN14 et n’a pas été lu ici. Un autre candidat nécessiterait un nouveau protocole et une validation honnête distincte.\n')
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256'];assert all(core.digest(core.ROOT/p)==sha for p,sha in guard.items())
    assert core.digest(model.source.SOURCE)==coverage['source_sha256'];assert core.digest(core.DATA)==json.loads((model.q.OUT/'manifest.json').read_text())['price_sha256']
    resume=dict(status=status,report='docs/NQ_N16_RESULTS.md',protocol='docs/NQ_N16_PHASE_B_PROTOCOL.md',choice=ev['choice'],cumulative_level_evaluations=43,main_future_side_contrast=d,main_future_union_contrast=u,source_and_audit=audit,tests='11 targeted tests passed; includes4 N16 source tests',R2_unchanged=True,no2025plus_read=True,push='not attempted after auto-review denial; direct human authorization pending',next='Close this bounded representation without retuning; no automatic2026confirmation. Any next hypothesis must be separately justified and preregistered. Live source remains unconnected, not a reason to call development replay prospective.')
    core.save(model.OUT/'resume.json',resume)
    path=core.ROOT/'docs/recovery/PROJECT_STATE.json';text=path.read_text(encoding='utf-8');needle='"NQ_fixed_extremes_current_handoff": ';start=text.index(needle)+len(needle);state,end=json.JSONDecoder().raw_decode(text[start:]);state.update(status=status,report=resume['report'],protocol=resume['protocol'],resume='research/kestrel/nq_n16_20261126/resume.json',N16=resume,primary_comparisons=43);encoded=json.dumps(state,indent=2,ensure_ascii=False).replace('\n','\n  ');path.write_text(text[:start]+encoded+text[start+end:],encoding='utf-8',newline='\n')
    path=core.ROOT/'docs/REPRISE.md';old=path.read_bytes();header='## Dernier lot : N16, ordre intrabougie5s\n\n[Rapport N16](NQ_N16_RESULTS.md),43comparaisons locales cumulées. '+status+'. Source auditée,contratQ01inchangé,71parentslag65s.2026nonrelu,R2intact,pushenattented’autorisationdirecte.\n\n';path.write_bytes(header.encode('utf-8')+old)
    print(status,flush=True)

if __name__=='__main__':main()
