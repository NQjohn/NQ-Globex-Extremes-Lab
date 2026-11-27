"""Save provenance and handoff; never modifies frozen predictors or private prices."""
import json
from pathlib import Path
import shutil
import numpy as np
from . import nq_n14_2026 as run

def main():
    core=run.core;run.verify();ev=json.loads((run.OUT/'evaluation.json').read_text());audit=json.loads(run.AUDIT.read_text())['sessions']
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256']
    assert all(core.digest(core.ROOT/p)==sha for p,sha in guard.items())
    # Public source metadata and builder only; paid OHLCV/cache/ledgers stay local.
    for source,name in [(core.LAB/'data/processed/nq_2026_user_authorized_extract.py','extract_source_2025_2026.py'),(core.LAB/'data/manifests/databento_2025_2026_user_authorized.json','source_metadata.json')]:
        destination=run.OUT/name;assert not destination.exists();shutil.copyfile(source,destination)
        assert core.digest(source)==core.digest(destination)
    roll=[];previous=None
    for r in audit:
        if r['day'].startswith('2026'):
            if r['contract']!=previous:roll.append(dict(day=r['day'],previous=previous,contract=r['contract']))
            previous=r['contract']
    core.save(run.OUT/'final_checks.json',dict(protected_sha256=guard,R2_unchanged=True,tests='8 passed: authorized2026 and N14',project_check='PASS reproducibility; 60 development matches',independent_R15_require_exact='expected exit1: 5 historical discrepancies, unchanged; unrelated to extrema model',roll_changes=roll,complete_calendar_unknowns=[r['day'] for r in audit if r['day'].startswith('2026') and not r['target_known']],all_2026_regular_sessions_complete=all(not r['missing_slots'] for r in audit if r['day'].startswith('2026') and r['calendar_verified'])))
    resume=dict(status='authorized2026 test completed, formula remains frozen, no activation',report='docs/NQ_N14_2026_RESULTS.md',protocol='docs/NQ_N14_2026_AUTHORIZED_PROTOCOL.md',sessions=155,period=ev['period'],midnight_N14_future_union='19/155=12.26%; paired advantage +2, CI includes0',midnight_N14_union='86/155=55.48%; 67 captured days past-only',midnight_N14_joint='3/155=1.94%',comparison_count=40,new_level_methods=0,history2025='causal initialization read, no aggregate capture scores',holdout2026='explicitly authorized and consumed, not certified independent',prospective_pack='saved, paused; no real feed connected',next='No N14 retuning on2026. Report loss of anticipation; new research needs a separate predeclared hypothesis and fresh validation. No permission or technical worker pending.')
    core.save(run.OUT/'resume.json',resume)
    state_path=core.ROOT/'docs/recovery/PROJECT_STATE.json';text=state_path.read_text(encoding='utf-8');needle='"NQ_fixed_extremes_current_handoff": ';start=text.index(needle)+len(needle);old,end=json.JSONDecoder().raw_decode(text[start:]);new={**old,'as_of':'2026-11-26','status':resume['status'],'protocol':resume['protocol'],'report':resume['report'],'resume':'research/kestrel/nq_n14_2026_authorized/resume.json','authorized2026':resume,'previous_research_status':old.get('status')}
    encoded=json.dumps(new,indent=2,ensure_ascii=False).replace('\n','\n  ')
    state_path.write_text(text[:start]+encoded+text[start+end:],encoding='utf-8',newline='\n')
    reprise=core.ROOT/'docs/REPRISE.md';old=reprise.read_bytes()
    header='## Priorité actuelle : test N14 2026 terminé (autorisé par John)\n\n[Résultats 2026](NQ_N14_2026_RESULTS.md) : minuit, 19/155=12,26 % capturent au moins un extrême dont la première occurrence est future ; union complète86/155=55,48 % dont67jours seulement passés ; joint3/155. Aucun gain anticipatif robuste contre contrôle17/155. Fenêtre2janvier–6août,5inconnues en échec,2025lu comme initialisation causale sans score. R2 intact, aucune activation. Formule non retunée. Le statut fermé2025+ des blocs ci-dessous est historique, remplacé pour ce test2026explicitement autorisé.\n\n'
    reprise.write_bytes(header.encode('utf-8')+old)
    report=core.ROOT/ev.get('report','docs/NQ_N14_2026_RESULTS.md')
    with report.open('a',encoding='utf-8',newline='\n') as f:
        m=ev['results']['00:00/marginal_sum']['captures']['future_union'];u=ev['results']['00:00/marginal_sum']['captures']['union']
        f.write(f"\n## Lecture prioritaire et contrôles finaux\n\nAnticipation d’au moins un côté : **19/155 =12,26 %**, IC descriptif [{m['ci95'][0]*100:.2f} ; {m['ci95'][1]*100:.2f}] %. Union complète :86/155=55,48 %, IC [{u['ci95'][0]*100:.2f} ; {u['ci95'][1]*100:.2f}] %, dont67jours avec captures uniquement déjà passées. Le gain anticipatif apparié de2jours a un IC comprenant zéro. La première occurrence future avait atteint78/259=30,12 % en2024réutilisé ; elle ne se maintient pas sur cette période2026. Cela ne prouve pas que la seule volatilité explique la baisse.\n\nLa comparaison de volatilité porte sur2024complet versus2026partiel ; périodes, niveaux de prix et saisonnalité diffèrent. Médianes510vs269,75points, largeur fixe inchangée. Un bootstrap empirique d’un événement jamais observé peut donner[0;0] : ce n’est pas la preuve d’une probabilité réelle nulle.\n\n8tests passent (gel/DST/calendrier, abstention, poison des barres futures, optimiseur N14). Intégrité projet PASS et60références de développement. Le banc historique R15 `--require-exact` échoue toujours avec ses5écarts déjà connus ; sans lien avec ces prévisions d’extrêmes. Empreintes R2/alertes/MTF inchangées. Métadonnées et constructeur d’extraction versionnés ; aucun parquet ni journal de prix privé publié. Reproduction locale : `nq_n14_2026 setup`, puis `prepare`, puis `report_nq_n14_2026` ; sorties exclusives, choisir une nouvelle destination de reprise pour ne pas écraser les archives. Pack prospectif sauvegardé et mis en attente. Aucun nouveau modèle lancé après ce test.\n")
    print('Provenance, protected hashes and handoff saved')

if __name__=='__main__':main()
