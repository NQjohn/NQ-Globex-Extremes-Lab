"""Save compact N04/C01 handoff without rewriting historical sections."""
import json
from . import nq_n01 as core
from .nq_n04 import OUT

def main():
    ev=json.loads((OUT/'evaluation.json').read_text())['results'];selection=json.loads((OUT/'selection.json').read_text())['choices']
    values={c:ev[c+'/'+selection[c]] for c in selection}
    cal=core.ROOT/'research/kestrel/nq_c01_20261126';assert (cal/'verification.json').exists()
    calibration=json.loads((cal/'evaluation.json').read_text())['results']
    assert all(sum(b['n'] for b in m['reliability'] if b['low']==.02)==m['scored'] for m in calibration.values())
    cal_report=core.ROOT/'docs/NQ_C01_CALIBRATION_RESULTS.md';ct=cal_report.read_text();cm='\n## Lecture des courbes obtenues\n'
    ct=ct.split(cm)[0]+cm+'\nTous les scores candidats2024 émis se situent dans le même bin2–5%. Aux seuils gelés0%/2%, toutes les prévisions scorées sont sélectionnées ; dès5%, aucune ne l’est. Les points de la courbe fréquence se superposent donc : ces seuils ne produisent aucun tri intermédiaire utile. Aucun seuil plus fin n’est ajouté après observation. La proximité du taux moyen avec la diagonale sur un seul bin ne prouve ni discrimination ni fiabilité individuelle.\n'
    cal_report.write_text(ct,encoding='utf-8',newline='\n')
    report=core.ROOT/'docs/NQ_N04_RESULTS.md';text=report.read_text();marker='\n## Confiance distincte des niveaux\n'
    text=text.split(marker)[0]+marker+'\n[Diagnostic C01](NQ_C01_CALIBRATION_RESULTS.md) et [protocole de calibration](NQ_C01_CALIBRATION_PROTOCOL.md) enregistrés : prévisions antérieures clôturées seulement, courbes fiabilité/fréquence, aucun seuil sélectionné. Les deux niveaux diagnostiques ne portent aucune confiance live validée.\n\nConclusion du lot : N04 résiduel perd deux anticipations à18h face à N03 path, et en gagne une àminuit. Les deux IC appariés comprennent zéro ; aucun gain robuste établi. Cible50% non atteinte. Quatre essais N04 conservés, sans nouvelle grille. Les24tests N01–N04/C01 passent.\n'
    report.write_text(text,encoding='utf-8',newline='\n')
    resume=dict(status='N04 and C01 completed, no production, research target not demonstrated',report='docs/NQ_N04_RESULTS.md',
        calibration_report='docs/NQ_C01_CALIBRATION_RESULTS.md',protocol='docs/NQ_N04_PROTOCOL.md',choices=selection,
        local_level_model_comparisons=22,calibration_diagnostic_series=4,fixed_calibration_thresholds_per_series=6,
        pending_worker=False,designated_holdout_opened=False,R2_changed=False,
        next='Deduplicate lab047/051 then preregister conditional joint dispersion/asymmetry versus mean+global residual bank; no N04 retune or confidence threshold selection on reused2024',
        reproduction=['rtk proxy python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02 research.kestrel.test_nq_n03 research.kestrel.test_nq_n04 research.kestrel.test_nq_calibration_c01',
            'rtk proxy python -X utf8 -B -m research.kestrel.report_nq_n04','rtk proxy python -X utf8 -B -m research.kestrel.report_nq_calibration_c01',
            'rtk proxy python -X utf8 -B -m research.kestrel.complete_nq_n04'],
        full_replay='Immutable outputs refuse overwrite. Clean checkout with identical licensed fenced inputs: nq_n04 prepare; select; freeze choice; evaluate; nq_calibration_c01; reports; completion.',
        limitations=['2017-2024 reused development, no independent new hypothesis test','70 uncertified calendar exceptions','3 atypical pre18h bars','bar_end availability not measured receipt latency','first_event is interval start, no first-trade proof','designated holdout access inventory still to scope'],
        must_preserve=['R2 and alerts','NQ2025+ designated holdout','production caps','all negative trials','lab files and chats'])
    p=OUT/'resume.json'
    if p.exists():assert json.loads(p.read_text())==resume
    else:core.save(p,resume)
    p=core.ROOT/'docs/recovery/PROJECT_STATE.json';text=p.read_bytes().decode('utf-8');state=json.loads(text);h=state['NQ_fixed_extremes_current_handoff']
    h.update(status='N04/C01 completed, research target not demonstrated; no production',protocol='docs/NQ_N04_PROTOCOL.md',report='docs/NQ_N04_RESULTS.md',
        calibration_report='docs/NQ_C01_CALIBRATION_RESULTS.md',resume='research/kestrel/nq_n04_20261126/resume.json',registry='research/kestrel/nq_n04_20261126/experiments.json',
        primary_comparisons=22,calibration_series=4,next_family=resume['next'])
    h['2024_selected_N04']={c:dict(method=selection[c],strict_count=m['strict_joint']['count'],price_count=m['joint']['count'],n=m['sessions']) for c,m in values.items()}
    key='  "NQ_fixed_extremes_current_handoff": ';start=text.index(key)+len(key);end=text.index('  "selective_extremes_current_handoff"',start)
    p.write_bytes((text[:start]+json.dumps(h,indent=2,ensure_ascii=False).replace('\n','\n  ')+',\n'+text[end:]).encode('utf-8'))
    p=core.ROOT/'docs/REPRISE.md';t=p.read_bytes().decode('utf-8');start=t.index('Lot N0');end=t.index('**Direction prioritaire',start)
    a=values['18:00'];b=values['00:00'];new=f"Lot N04/C01 terminé : [résultats N04](NQ_N04_RESULTS.md),\n[confiance candidate et fréquence](NQ_C01_CALIBRATION_RESULTS.md).\n22comparaisons locales de niveaux ; aucun indicateur fiable démontré.\n2024 réutilisé, variante N04 retenue18h : {a['strict_joint']['count']}/259anticipations\nconjointes ({a['strict_joint']['rate']:.2%}) ; minuit : {b['joint']['count']}captures de prix,\n{b['strict_joint']['count']}anticipations/259. Test désigné2025+ fermé ; R2/alertes intacts.\nAucune confiance live ou seuil promu. Reprise précise :\n`research/kestrel/nq_n04_20261126/resume.json`, aucun worker en cours.\nPas de retune N04 ; distribution conditionnelle à dédupliquer avant N05.\n\n"
    p.write_bytes((t[:start]+new+t[end:]).encode('utf-8'));print(json.dumps(resume,indent=2))

if __name__=='__main__':main()
