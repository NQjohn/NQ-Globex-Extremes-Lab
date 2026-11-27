"""Close the first intraday attempt, preserve negatives and source scope."""
import json
from pathlib import Path
import hashlib
import pandas as pd
from . import nq_i01 as run
from . import nq_n01 as core


def main():
    run.verify();audit=json.loads((run.OUT/'independent_audit.json').read_text());assert audit['cap_two_total_one_per_side_verified']
    ev=json.loads((run.OUT/'evaluation.json').read_text());rows=json.loads((run.PRIVATE/'signals.json').read_text());detail={}
    for method in run.METHODS:
        rr=[r for r in rows if r['method']==method];ss=[s for r in rr for s in r['signals'].values()]
        detail[method]=dict(emissions_before_midnight=sum(s['emitted_at']<core.stamp(r['day'],'00:00') for r in rr for s in r['signals'].values()),
            emission_hour_NY={str(h):sum(pd.Timestamp(s['emitted_at'],unit='s',tz='UTC').tz_convert('America/New_York').hour==h for s in ss) for h in range(24)},groups={})
        for group,test in [('recognized_past',lambda s:s['hit'] and s['first_past']),('anticipated',lambda s:s['strict_hit']),('boundary',lambda s:s['hit'] and s['boundary'])]:
            z=[s for s in ss if test(s)];detail[method]['groups'][group]=dict(n=len(z),distance_current=run.describe([s['distance_current_to_center'] for s in z]),minutes_until_close=run.describe([s['minutes_until_close'] for s in z]),signed_error=run.describe([s['error'] for s in z]))
    core.save(run.OUT/'timing_supplement.json',detail)
    with (core.ROOT/'docs/NQ_I01_2026_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n## Verdict du premier essai, sans retuning\n\nPremierrejet :19/155=12,26%unioncomplète,8/155=5,16%unionstrictementfuture,0joint. Filtrevolume/petitcorps :8/155=5,16%unioncomplète,3/155=1,94%unionfuture,0joint. Le filtre dégrade ce premieressai ;ne pas baisser sonseuil ni chercher une heure gagnante danscesrésultats.\n\n')
        f.write('Extrêmecourant auxmêmesheures :62/155=40%unioncomplète,mais6/155=3,87%unionfuture et0jointstrict ;jointcomplet2/155=1,29%.58capturesdecôtésreconnaissentdesextrêmesdéjàpassés. Leur délai médian depuisla premièrebougieextrême est395à400minutes ;ce témoin ne démontre pas une anticipation de40%. Soncentreestà58points médians duclosecourant sur l’ensembledes226signaux,contre18,5pourlefiltre. Les distances spécifiquement surcapturespassées etanticipées figurent dans timing_supplement.json.\n\n')
        f.write(f"Audit :{audit['events_checked']}tentatives enregistrées,{audit['signals_checked']}signaux audités ;normalisateurs20jours/heure reconstruits,sources/bornes/référencesetpremierschoix vérifiés,cap2total/unparcôté etbuffer60min contrôlés. Portée :événements enregistrés etpremierschoixparmieux,pas preuveindépendante de complétude de tous démarrages ni certificationfournisseur.5testsPASS,dontmêmepréfixe etdeuxsuitesopposées gardentlesmêmessignauxémis etlecompteur2. Signaux copiés àémission,aucune référence mutable substituée plus tard.\n\n")
        f.write('Les heures sont issues debarrescloses,cetteexpérience est un replay2026réutilisé,pas un flux live certifié. SourcevolumeDatabentoagrégée ;aucunfootprintagresseur généré. TradingViewa été inspecté danslepanneau :mode agrégé,mode tickpayantnonacheté,CSV357lignessansvolume/delta. R2/alertes/productioninchangés. Les travauxfixes49variantes etI013politiques sont comptés séparément. CFTCpause418rapportsacquis,sansfeatureoufit.\n\nProchaine décision scientifique :fermer ce premierfiltre négatif. Le principalécart observéest entre reconnaissance etanticipation ;un simple rejet n’identifiepas quel événement sera l’extrêmefinal. Toute évolution de timing/flux doit avoir une hypothèse et un protocole distincts,aveccompteur2séquentiel ;pasun meilleurévénement rétrospectif ni une nouvellegrillepourréécrirece résultat.\n')
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256']
    assert all(hashlib.sha256((core.ROOT/p).read_bytes()).hexdigest()==h for p,h in guard.items())
    resume=dict(status='I01 first intraday attempt negative, volume filter degrades, no live feed or production',report='docs/NQ_I01_2026_RESULTS.md',protocol='docs/NQ_I01_INTRADAY_PROTOCOL.md',mission='docs/NQ_MISSION_INTRADAY_AMENDMENT_2026-11-26.md',
        period=['2026-01-02','2026-08-06'],sessions=155,unknown_days=5,max_signals_total=2,max_HOD=1,max_LOD=1,end_buffer_minutes=60,
        fixed_variants_completed=49,intraday_policies_completed=3,active_workers=[],prepare_session=21556,audit_session=78396,
        captures={m:v['captures'] for m,v in ev['results'].items()},new_fits=0,R2_unchanged=True,
        TradingView='Integrated inspected and restored; Premium, tick-mode upgrade blocked normally,357bar CSV no volume or delta; adjusted continuous separate',
        CFTC='paused after8annuals418reports16weekly6docs; no feature or fit',next='No I01 retuning. New timing/flow hypothesis must be separately bounded; no retrospective best event.',
        push='not retried after auto-review refusal; direct authorization pending')
    core.save(run.OUT/'resume.json',resume)
    rp=core.ROOT/'docs/REPRISE.md';note=('## Mission courante : intraday, deux signaux TOTAL irrévocables\n\n'
        '[I01résultats](NQ_I01_2026_RESULTS.md) :155sessions ;premierrejet304signaux/8unionfuture/0joint ;filtrevolume226signaux/3unionfuture/0joint. '
        'Extrêmecourantmêmesheures62unioncomplète,mais6unionfuture,2jointcomplet/0strict. Aucungainrobuste. '
        '[Mission modifiée](NQ_MISSION_INTRADAY_AMENDMENT_2026-11-26.md),unHOD/unLODmaximum,niveauxfigés. '
        '[C05_2026](NQ_C05_2026_RESULTS.md)21/155unionfuture,pas de gainrobuste. '
        '[TradingViewinspecté](NQ_TRADINGVIEW_VOLUME_SOURCE_AUDIT_2026-11-26.md),tickpayantnonacheté,CSV sansvolume/delta ;graphiquerestauré. '
        'CFTCpause,aucunworkeractif,R2intact,pushnonretenté.\n\n')
    rp.write_bytes(note.encode('utf-8')+rp.read_bytes())
    sp=core.ROOT/'docs/recovery/PROJECT_STATE.json';txt=sp.read_bytes().decode('utf-8');marker='"NQ_fixed_extremes_current_handoff": ';start=txt.index(marker)+len(marker);obj,n=json.JSONDecoder().raw_decode(txt[start:])
    obj.update(status=resume['status'],report=resume['report'],protocol=resume['protocol'],resume='research/kestrel/nq_i01_2026/resume.json',I01=resume,
        mission_mode='intraday max2total oneHOD oneLOD irreversible',publication_clocks_NY=[],historical_fixed_clocks_NY=['18:00','00:00'],
        current_mission=resume['mission'],max_signals_total=2,intraday_policies_completed=3,next_family=resume['next'])
    replacement=json.dumps(obj,ensure_ascii=False,indent=2).replace('\n','\n  ');sp.write_bytes((txt[:start]+replacement+txt[start+n:]).encode('utf-8'))
    print('I01closed,cap2,R2unchanged,no new threshold or worker')


if __name__=='__main__':main()
