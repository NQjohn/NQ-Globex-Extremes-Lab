"""Descriptive support/errors and final handoff; no retuning or new predictions."""
import json
import numpy as np
from . import nq_n01 as core
from . import nq_c05 as run
from .nq_q01_cases import cases


def distribution(values):
    return dict(n=len(values),quantiles10_50_90=np.quantile(values,[.1,.5,.9]).tolist()) if values else dict(n=0,quantiles10_50_90=[])


def main():
    run.verify();audit=json.loads((run.OUT/'independent_audit.json').read_text());assert audit['all_captures_and_contacts_verified']
    ev=json.loads((run.OUT/'evaluation.json').read_text());sel=json.loads((run.OUT/'selection.json').read_text())
    assert ev['selection_sha256']==core.digest(run.OUT/'selection.json') and sel['freeze_sha256']==core.digest(run.OUT/'freeze.json')
    arc=json.loads((run.PRIVATE/'archive.json').read_text());rows=[r for n in ['development.json','evaluation_private.json'] for r in json.loads((run.PRIVATE/n).read_text())]
    cc={c['day']:c for c in cases() if c['clock']=='00:00'};detail={}
    for cohort in ['initial','validation','evaluation']:
        aa=[r for r in arc if core.cohort(r['day'])==cohort];rr=[r for r in rows if r['cohort']==cohort]
        item=dict(sessions=len(aa),legs={})
        for j,name in enumerate(['H4','H1']):
            valid=[r for r in aa if len(r['legs'])==2]
            item['legs'][name]=dict(amplitude_points=distribution([r['legs'][j]['amplitude'] for r in valid]),
                signed_open_close=distribution([r['legs'][j]['b']['price']-r['legs'][j]['a']['price'] for r in valid]),
                duration_minutes=distribution([(r['legs'][j]['b']['t']-r['legs'][j]['a']['t'])/60 for r in valid]),
                minutes_available_before_publication=distribution([(r['pub']-r['legs'][j]['available_at'])/60 for r in valid]))
        item['projection_span_points']=distribution([abs(r['legs'][0]['value']-r['legs'][1]['value']) for r in aa if len(r['legs'])==2])
        item['methods']={}
        for m in run.METHODS:
            group=[r for r in rr if r['method']==m];known=[r for r in group if r['forecast'] and r['target_known']]
            e=np.array([np.array(r['levels'])-cc[r['day']]['target'] for r in known]);e=np.column_stack([e,e.mean(axis=1),e[:,0]-e[:,1]])
            item['methods'][m]=dict(active_selected_days=sum(r['forecast'] and any(r.get('selected_sides',[])) for r in group),
                diagnostic_only_selected_days=sum(not r['forecast'] and any(r.get('selected_sides',[])) for r in group),
                errors={s:dict(n=len(known),MAE=float(abs(e[:,j]).mean()),signed_mean=float(e[:,j].mean())) for j,s in enumerate(['H','L','C','R'])})
        detail[cohort]=item
    core.save(run.OUT/'descriptive_supplement.json',detail)
    with (core.ROOT/'docs/NQ_C05_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Verdict et audit final\n\nUnionfutureP80/259=30,89%contre78/259=30,12%N14 ;écart+0,77pp,IC95%[-1,61;+3,85]pp. Hfuture45etLfuture37inchangés : les mêmes82côtés sont répartis sur davantage de jours, pas davantage de côtés capturés. Joint complet7contre9. Les captures complètesH72/L73restent aussi identiques,union138contre136. Aucun gain robuste de précision démontré ; conserver le choix historiquePde validation271contre269/268, sans promotion ni changement après2024.\n\n')
        f.write('Les deux sources sont présentes255/259jours ;confluence76/259,un niveau effectivement remplacé47/259,aucune paire doublement remplacée. Les autres jours copientN14 et restent au dénominateur. Le placebo modifie71jours : ce n’est pas un contraste àparticipation égale. Les distributions d’amplitude,span,durée et disponibilité,ainsi que les erreursH/L/C/Rsignées et absolues avecn,sont dans descriptive_supplement.json.\n\n')
        f.write(f"Audit source local :{audit['source_candles_checked']}bougies reconstruites,2065snapshots,4130décisions,6195lignes ;contrats,slots attendus,bornes,disponibilité,ticks,choix,retouches futures et captures vérifiés. Aucun fournisseur certifié par cet audit.6testsC05PASS,incluant chemin du driver et poison de qualité/labels courants ;aucun2025/2026lu. Empreintes du gel inchangées. Les5écarts historiquesR15restent antérieurement documentés ;aucune nouvelle recherche de réglages àleur sujet.\n\n")
        for m,v in ev['results'].items():
            f.write(f"{m}:passé-seul{v['captures']['past_only']['count']},mixte{v['captures']['mixed']['count']},frontière{v['captures']['boundary_capture']['count']};contacts futurs niveauH/L{v['H']['future_level_contacts']}/{v['L']['future_level_contacts']},zone{v['H']['future_zone_contacts']}/{v['L']['future_zone_contacts']}. Contacts≠captures.\n\n")
        f.write('Clôture :49évaluations locales. Aucune grille complémentaire de coefficients,heures,bougies ou filtres ;aucun retest2026. Les sept projections de John attendent sa conventionSTDV ;les exemples145/65définissent seulement notre hypothèse. R2intact,aucune activation. Push non retenté après refus automatique,réponse directe utilisateur toujours attendue.\n')
    resume=dict(status='C05 bounded complete; no robust precision gain over N14',report='docs/NQ_C05_RESULTS.md',
                protocol='docs/NQ_C05_CLOSED_H1_H4_PROJECTION_PROTOCOL.md',audit='research/kestrel/nq_c05_20261126/independent_audit.json',
                sessions=2065,cumulative_level_evaluations=49,new_fits=0,active_workers=[],prepare_session=30267,prepare_exit=0,audit_session=79085,audit_exit=0,
                validation_choice='projection271future sides vs269N14,268placebo',evaluation_future_union={'projection':80,'N14':78,'placebo':71,'n':259},
                interpretation='future marginal H45/L37 unchanged; tiny union redistribution, CI includes0, full joint7vs9',
                source_context_available=255,confluence=76,modified_days=47,no2025plus_read=True,R2_unchanged=True,
                next='No coefficient/time/grid retuning. User STDV seven-coefficient convention still pending; next distinct hypothesis requires a bounded protocol.',
                push='not retried after automatic refusal; direct user authorization pending')
    core.save(run.OUT/'resume.json',resume)
    rp=core.ROOT/'docs/REPRISE.md';note=('## Dernier lot : C05 clos, pas de gain robuste\n\n'
        '[Rapport C05](NQ_C05_RESULTS.md) :unionfuture80/259contre78N14,maisH45/L37futurs inchangés,joint7contre9. '
        '49évaluations,source/audit achevés,aucun workeractif. Pas de retuning ni de nouveau2026. '
        'STDV utilisateur en attente ;PDFpartiellementutiles,C03descriptif ;R2inchangé,push non retenté.\n\n')
    rp.write_bytes(note.encode('utf-8')+rp.read_bytes())
    sp=core.ROOT/'docs/recovery/PROJECT_STATE.json';txt=sp.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": '
    start=txt.index(marker)+len(marker);obj,n=json.JSONDecoder().raw_decode(txt[start:])
    obj.update(status=resume['status'],report=resume['report'],protocol=resume['protocol'],resume='research/kestrel/nq_c05_20261126/resume.json',
               primary_comparisons=49,C05=resume,next_family=resume['next'],next_protocol_only_review={'STDV_user':'await convention, no next score prepared'})
    replacement=json.dumps(obj,ensure_ascii=False,indent=2).replace('\n','\n  ')
    sp.write_bytes((txt[:start]+replacement+txt[start+n:]).encode('utf-8'))
    print('C05 closed49evaluations,no worker or new score')


if __name__=='__main__':main()
