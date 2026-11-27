"""Close frozen authorized 2026 C05 replay, without selecting another rule."""
import json
from . import nq_n01 as core
from . import nq_c05_2026 as run


def main():
    run.verify();audit=json.loads((run.OUT/'independent_audit.json').read_text());assert audit['snapshots']==155
    ev=json.loads((run.OUT/'evaluation.json').read_text());arc=json.loads((run.PRIVATE/'archive.json').read_text())
    support={m:dict(source_legs_available=sum(len(r['legs'])==2 for r in arc),confluence=sum(bool(r['decisions'][m]['clusters']) for r in arc),
        selected_H=sum(r['decisions'][m]['selected'][0] is not None for r in arc),selected_L=sum(r['decisions'][m]['selected'][1] is not None for r in arc)) for m in ['projection','placebo']}
    core.save(run.OUT/'support.json',support)
    x=ev['paired']['baseline/future_union']
    with (core.ROOT/'docs/NQ_C05_2026_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Verdict audité\n\n**21/155=13,55%union réellementfuture**,contre19/155=12,26%N14. Hfuture8inchangé,Lfuture14contre12 ;joint complet4/155=2,58%contre3/155=1,94%. Union complète87/155=56,13%inclut beaucoup de passé etne constitue pas56%anticipés.\n\n')
        f.write(f"Deuxjournées gagnées,aucune perdue pourunionfuture ;{x['candidate_only']}discordances favorables/{x['reference_only']}défavorables. L’ICbootstrap95%de l’écart est[0;+3,23]pp :avec deux événements ajoutés et zéro perte observée,ce bootstrap est au bordzéro etne prouve pas un gain robuste. Ne pas promouvoir ni régler sur ces scores. 2026a été explicitement autorisé et est développement réutilisé.\n\n")
        f.write('Participation :'+json.dumps(support,ensure_ascii=False)+'. Septjours modifiés parP,148replis identiquesN14 ;le faible nombre de changements limite fortement les conclusions. Source/calendrier/contrat/D20identiques au contrôle ;les5inconnues demeurent en échec.\n\n')
        f.write('Audit indépendant155snapshots,310décisions et465lignes :bougies/calendrier/bornes/disponibilité/arrondis reconstruits,contrôleN14exact,flags temporels et captures vérifiés. Modèle de disponibilitéhistorique barend,pas certification de réceptiontempsréel.7tests ciblés PASS,dont équivalence etpoison. Aucun fit ajouté,aucune nouvelle extraction.\n\n')
        for m,v in ev['results'].items():
            f.write(f"{m}:passé-seul{v['captures']['past_only']['count']},mixte{v['captures']['mixed']['count']},frontière{v['captures']['boundary_capture']['count']},contacts futurs niveauH/L{v['H']['future_level_contacts']}/{v['L']['future_level_contacts']},zones{v['H']['future_zone_contacts']}/{v['L']['future_zone_contacts']}. Contacts≠captures.\n\n")
        f.write('R2inchangé,pas de production/push. Prochaine priorité expliciteJohn :audit du volume/footprint accessible dans TradingView INTÉGRÉ,avec distinction estimationTV/bid-askréel. SourceCFTCsauvegardée et miseenattente. N18_2026reste éventuel etnonexécuté ;aucune grille de variante lancée.\n')
    resume=dict(status='authorized2026 frozen C05 complete; small descriptive gain, not robust',report='docs/NQ_C05_2026_RESULTS.md',
        protocol='docs/NQ_C05_2026_FROZEN_PROTOCOL.md',sessions=155,period=['2026-01-02','2026-08-06'],unknown_days=5,
        future_union={'C05':21,'N14':19},joint={'C05':4,'N14':3},new_fits=0,new_variants=0,local_variant_count=49,
        prepare_session=95984,audit_session=88513,active_workers=[],source_CFTC='paused,8annuals418reports16weekly6docs acquired; no feature/fit',
        next='TradingView integrated volume/footprint source audit authorized; no trades or purchases',push='pending direct authorization, not retried')
    core.save(run.OUT/'resume.json',resume)
    rp=core.ROOT/'docs/REPRISE.md';note=('## Priorité2026 : C05figé testé, auditvolumeTradingView intégré ensuite\n\n'
        '[Résultat C05_2026](NQ_C05_2026_RESULTS.md) :21/155=13,55%unionfuture contre19/155N14 ;joint4/155. '
        'Deuxséances gagnées seulement,pas de gain robuste.2026autorisé etréutilisé,7testsPASS,audit terminé. '
        'CFTCacquis8annuels/418rapports,enattente ;pas de fit. N18_2026nonexécuté. R2intact,push toujoursbloqué.\n\n')
    rp.write_bytes(note.encode('utf-8')+rp.read_bytes())
    sp=core.ROOT/'docs/recovery/PROJECT_STATE.json';txt=sp.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=txt.index(marker)+len(marker);obj,n=json.JSONDecoder().raw_decode(txt[start:])
    obj.update(status=resume['status'],report=resume['report'],protocol=resume['protocol'],resume='research/kestrel/nq_c05_2026_authorized/resume.json',C05_2026=resume,
        next_family=resume['next'],NQ2026_status='explicitly authorized development/reused, no longer closed')
    replacement=json.dumps(obj,ensure_ascii=False,indent=2).replace('\n','\n  ');sp.write_bytes((txt[:start]+replacement+txt[start+n:]).encode('utf-8'))
    print('C05_2026 closed,21/155future union,not robust')


if __name__=='__main__':main()
