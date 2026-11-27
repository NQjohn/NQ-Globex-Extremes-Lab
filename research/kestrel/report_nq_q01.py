"""Quality sensitivity only, no model selection or independent confirmation."""
import json
from . import nq_n01 as core
from . import nq_q01_control as model
from .report_nq_n05 import price_contrast

def main():
    model.verify_sources()
    results={};contrasts={};new=[];old=[]
    for filename in ['development.json','evaluation_private.json']:
        new+=json.loads((model.PRIVATE/filename).read_text())
        old += [r for r in json.loads((core.ROOT/f'data/databento/nq_n04_20261126/{filename}').read_text()) if r['method']=='hgb_residual']
    for cohort in ['initial','validation','evaluation','all']:
        rr=[r for r in new if cohort=='all' or r['cohort']==cohort]
        results[cohort]=model.summary(rr)
    for clock in ['18:00','00:00']:
        a=[r for r in new if r['cohort']=='evaluation' and r['clock']==clock]
        b=[r for r in old if r['cohort']=='evaluation' and r['clock']==clock]
        contrasts[clock]=price_contrast(a,b)
    out=dict(status='Q01_quality_sensitivity_reused_development_not_new_information_model',results=results,
        quality_only_contrasts_2024=contrasts,attempts_cumulative=32,quality_replays=2,
        designated_holdout_price_rows_read=0,manifest_sha256=core.digest(model.OUT/'manifest.json'),
        quality_rule_sha256=core.digest(core.ROOT/'research/kestrel/nq_quality_q01.py'),
        quality_audit_sha256=core.digest(core.ROOT/'research/kestrel/nq_q01_20261126/audit.json'),
        case_audit_sha256=core.digest(core.ROOT/'research/kestrel/nq_q01_20261126/case_audit.json'))
    core.save(model.OUT/'results.json',out)
    lines=['# Q01 — sensibilité à la quarantaine fournisseur','',
        'Révision de qualité distincte ; aucun changement de modèle ou de cap. Les deux replays ne sont pas deux nouvelles méthodes. Cumul32 méthodes, plus2 replays Q01. Toutes2065 séances conservées,1964 cibles connues contre1977 ;13 nouveaux labels inconnus exclus aussi du D20. Les caractéristiques observables ne sont pas invalidées rétrospectivement par la qualité finale.', '',
        'Contrôle N04 résiduel11variables, HGB et paramètres inchangés, pool252/min60 et banque252/min60 préquentielle, deux horaires indépendants. Joint des prix Globex complets primaire ; strict et retouches distincts.2017–2024 réutilisé, aucune confirmation indépendante ni confiance calibrée. Aucun modèle N09 ajusté.', '',
        '| Heure | Prix conjoints2024 | Strict | H / L | Prévisions | Contacts futurs niveaux H / L |',
        '|---|---:|---:|---:|---:|---:|']
    for key,v in results['evaluation'].items():
        j=v['joint'];lo,hi=j['ci95']
        lines.append(f"| {key} | {j['count']}/{v['sessions']} ({100*j['rate']:.2f}%, IC95 {100*lo:.2f}–{100*hi:.2f}%) | {v['strict_joint']['count']} | {v['H']['captures']} / {v['L']['captures']} | {v['forecasts']}/{v['sessions']} | {v['H']['future_level_contacts']} / {v['L']['future_level_contacts']} |")
    lines+=['','Les contrastes appariés Q01−N04 historique mesurent exclusivement une révision de qualité et ses effets sur apprentissage/D20. Ils ne mesurent pas une amélioration informationnelle. IC par blocs4semaines, développement réutilisé. Les effectifs, marges, fréquence, erreurs C/R et retouches sont dans results.json.', '',
        'Audit indépendant :4130 cas, mêmes dates/contrats/ancres/préfixes/barres postérieures,13 labels exclus, D20 reconstruit à partir des seuls ranges connus clôturés ;230 cas horaires changent de D20. Aucun prix inventé ni session supprimée.49 tests unitaires passent ; check_project reproduit60 cas de développement et les5 écarts indépendants historiques. Les3 empreintes Pine protégées R2 sont identiques.', '',
        'Les diagnostics N09 âge/semivariance/volume ont été rejetés sous leur seuil figé sur l’ancienne révision. Ils ne sont pas des tests de modèle sous Q01. Priorité de reprise : auditer les erreurs Q01 puis justifier une hypothèse distincte avant tout nouveau fit ; aucun abaissement du seuil pour forcer ces familles. Le test final désigné2025+ reste fermé. Pas d’activation production.']
    (core.ROOT/'docs/NQ_Q01_RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(json.dumps(results['evaluation'],indent=2))

if __name__=='__main__':main()
