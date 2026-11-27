"""Post-score descriptive contrasts, protected-source audit and handoff."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from .nq_n03 import OUT,PRIVATE,METHODS

def contrast(a,b):
    a=sorted(a,key=lambda r:r['day']);b=sorted(b,key=lambda r:r['day']);assert [r['day'] for r in a]==[r['day'] for r in b]
    ids=[];weeks={}
    for r in a:
        iso=pd.Timestamp(r['day']).isocalendar();key=(iso.year,iso.week)
        if key not in weeks:weeks[key]=len(weeks)
        ids.append(weeks[key])
    nw=len(weeks);ids=np.array(ids);den=np.bincount(ids,minlength=nw)
    values=np.array([int(x['strict_joint'])-int(y['strict_joint']) for x,y in zip(a,b)])
    sums=np.bincount(ids,weights=values,minlength=nw);rng=np.random.default_rng(26011)
    boot=((rng.integers(nw,size=(2000,(nw+3)//4))[:,:,None]+np.arange(4))%nw).reshape(2000,-1)[:,:nw]
    delta=sums[boot].sum(axis=1)/den[boot].sum(axis=1)
    return dict(n=len(a),delta_count=int(values.sum()),delta_rate=float(values.mean()),ci95=np.quantile(delta,[.025,.975]).tolist(),
        candidate_only=int(sum(values==1)),reference_only=int(sum(values==-1)))

def main():
    s=json.loads((OUT/'selection.json').read_text());ev=json.loads((OUT/'evaluation.json').read_text())['results'];rows=json.loads((PRIVATE/'evaluation_private.json').read_text());contrasts={}
    for clock in ['18:00','00:00']:
        aa=[r for r in rows if r['clock']==clock and r['method']==s['choices'][clock]]
        for family,method in [('nq_n01','median'),('nq_n02','kde_global' if clock=='18:00' else 'kde_context')]:
            bb=json.loads((core.ROOT/f'data/databento/{family}_20261126/evaluation_private.json').read_text())
            contrasts[clock+'/'+method]=contrast(aa,[r for r in bb if r['clock']==clock and r['method']==method])
    guard=json.loads((core.ROOT/'research/kestrel/r2_anticipation_20261124/protocol.json').read_text())['protected_sha256']
    assert all(core.digest(core.ROOT/f)==sha for f,sha in guard.items())
    source=core.LAB/'scripts/rebuild_databento_preholdout.py';code=source.read_text()
    assert "open=('open','first')" in code and 'data[\'available_at\']=data.bar_end' in code
    opening=dict(status='NO_FIRST_TICK_AVAILABILITY_PROOF_NO_MODEL_CHANGE',source_path=str(source),source_sha256=core.digest(source),
        input_kind='OHLCV1s records, not individual trades',aggregation='first one-second-record open becomes five-minute open; first_event=min(ts_event)',
        availability='All five-minute fields assigned bar_end; no component-specific receipt timestamp',
        conclusion='first_event is not proof of first-trade publication/receipt; exact 18h first-tick protocol not executable from this evidence alone',
        current_anchor='retain last available same-contract close; do not force levels to bracket stale18h anchor',designated_holdout_rows_read=0)
    diagnostic=json.loads((PRIVATE/'N01_N02_CR_diagnostic_private.json').read_text());groups={}
    for clock in ['18:00','00:00']:
        rr=[r for r in diagnostic if r['method']=='kde_global' and r['clock']==clock and r['cohort']=='evaluation']
        for variable in ['known_scale','known_range_over_scale']:
            if len(set(r[variable] for r in rr))<4:continue
            edges=np.quantile([r[variable] for r in rr],[0,.25,.5,.75,1]);buckets=[]
            for i in range(4):
                block=[r for r in rr if edges[i]<=r[variable] and (r[variable]<edges[i+1] if i<3 else r[variable]<=edges[i+1])]
                buckets.append(dict(n=len(block),low=float(edges[i]),high=float(edges[i+1]),C_MAE=float(np.mean([r['center_abs'] for r in block])),R_MAE=float(np.mean([r['range_abs'] for r in block]))))
            groups[clock+'/'+variable]=buckets
    registry=dict(status='closed_frozen_family_no_retuning',local_cumulative_comparisons=18,parallel_lots_reviewed=55,
        trials=[dict(clock=c,method=m,selected=s['choices'][c]==m,validation_strict=s['validation'][c+'/'+m]['strict_joint']['count'],
            evaluation2024_strict=ev[c+'/'+m]['strict_joint']['count'],evaluation2024_price=ev[c+'/'+m]['joint']['count'],n2024=259) for c in ['18:00','00:00'] for m in METHODS])
    for name,obj in [('paired_contrasts.json',contrasts),('opening_availability_audit.json',opening),('diagnostic_context_bins.json',groups),('experiments.json',registry)]:
        p=OUT/name
        if p.exists():assert json.loads(p.read_text())==obj
        else:core.save(p,obj)
    report=core.ROOT/'docs/NQ_N03_RESULTS.md';text=report.read_text();marker='\n## Contrastes appariés et audit de l’ouverture\n'
    text=text.split(marker)[0]+marker+'\n'
    for key,v in contrasts.items():
        lo,hi=v['ci95'];text+=f"- N03 retenu moins {key} : {v['delta_rate']*100:+.2f} point(s) de pourcentage, IC95 [{lo*100:+.2f} ; {hi*100:+.2f}], différence de {v['delta_count']:+d} cas sur259.\n"
    text+='\nTous ces intervalles comprennent zéro : aucun gain robuste établi. La ridge ponctuelle ne suffit pas ; le transport préquentiel et les quatre variables de trajet ne rapprochent pas le résultat de 50 %. Pas de nouvelle grille N03.\n\nAudit du constructeur de données : open est le premier open d’un enregistrement OHLCV1s, first_event son horodatage minimal ; available_at reste bar_end et aucune réception composant par composant n’est enregistrée. Cela ne prouve pas la disponibilité du premier tick à18h. Aucun remplacement de l’ancreclose ; il faut une source de transactions/réceptions documentée pour ce protocole distinct. Empreinte du constructeur dans opening_availability_audit.json. R2/alertes vérifiés par empreintes, identiques au protocole protégé.\n'
    report.write_text(text,encoding='utf-8',newline='\n')
    resume=dict(status='N03 lot completed, objective50pct not achieved, no live worker',report='docs/NQ_N03_RESULTS.md',protocol='docs/NQ_N03_PROTOCOL.md',
        choices=s['choices'],attempts_cumulative=18,pending_worker=False,designated_holdout_opened=False,
        next='N04 preregister a genuinely different information hypothesis after lab deduplication; resolve first-trade availability from documented source before any opening-tick variant; no N03 retune',
        commands=['rtk proxy python -X utf8 -B -m unittest research.kestrel.test_nq_n01 research.kestrel.test_nq_n02 research.kestrel.test_nq_n03',
            'rtk proxy python -X utf8 -B -m research.kestrel.report_nq_n03','rtk proxy python -X utf8 -B -m research.kestrel.complete_nq_n03'],
        limitations=['2017-2024 reused development','70 uncertified calendar exceptions','3 atypical pre18h bars','archive availability not measured receipt latency','holdout prior-access inventory incomplete'],
        preserve=['R2 and alerts','2025+ designated holdout','production caps','all failed experiments'])
    p=OUT/'resume.json'
    if p.exists():assert json.loads(p.read_text())==resume
    else:core.save(p,resume)
    state_path=core.ROOT/'docs/recovery/PROJECT_STATE.json';state_text=state_path.read_bytes().decode('utf-8');state=json.loads(state_text);h=state['NQ_fixed_extremes_current_handoff']
    h.update(status='N03 lot completed;50pct not achieved; research continues',protocol='docs/NQ_N03_PROTOCOL.md',report='docs/NQ_N03_RESULTS.md',
        resume='research/kestrel/nq_n03_20261126/resume.json',registry='research/kestrel/nq_n03_20261126/experiments.json',primary_comparisons=18,
        **{'2024_best_descriptive_18h':'11/259=4.25pct predictive joint; paired gain not established','2024_selected_N03_midnight':'4/259 predictive joint,6/259 price joint',
        'next_family':'N04 distinct causal information; first-tick availability not proven'})
    key='  "NQ_fixed_extremes_current_handoff": ';start_state=state_text.index(key)+len(key);end_state=state_text.index('  "selective_extremes_current_handoff"',start_state)
    block=json.dumps(h,indent=2,ensure_ascii=False).replace('\n','\n  ')
    state_path.write_bytes((state_text[:start_state]+block+',\n'+state_text[end_state:]).encode('utf-8'))
    rp=core.ROOT/'docs/REPRISE.md';t=rp.read_bytes().decode('utf-8');start=t.index('Lot N0');end=t.index('**Direction prioritaire',start)
    t=t[:start]+'Lot N03 terminé, **objectif50% non atteint, recherche à poursuivre** :\n[rapport N03](NQ_N03_RESULTS.md),18 comparaisons locales cumulées.\n2024 réutilisé : N03 retenu18h11/259 anticipations conjointes (4,25%,\nIC descriptif1,98–6,54%), contre10 N02 et9 baseline ; gain non établi.\nMinuit retenu6 captures de prix,4 anticipations sur259. Test final fermé,\nR2 inchangé, aucune activation. Reprise :\n`research/kestrel/nq_n03_20261126/resume.json`. Aucun worker en cours.\nLa source ne prouve pas la disponibilité du premier tick18h ; conserver\nl’ancreclose en attendant un protocole distinct documenté.\n\n'+t[end:];rp.write_bytes(t.encode('utf-8'))
    print(json.dumps(contrasts,indent=2));print('Protected R2 hashes identical; handoff saved')

if __name__=='__main__':main()
