"""Authorized 2026 application of unchanged C05. No fresh fit or extraction."""
import argparse
from datetime import date
import json
from pathlib import Path
import numpy as np
import pandas as pd
from . import nq_n01 as core
from . import nq_c05 as original
from . import nq_n14_2026 as base26
from .nq_n14_2026_cases import cases
from .nq_n03 import record
from .nq_n15 import flag
from .complete_nq_n03 import contrast

OUT=core.ROOT/'research/kestrel/nq_c05_2026_authorized';PRIVATE=core.ROOT/'data/databento/nq_c05_2026_authorized'
PROTOCOL=core.ROOT/'docs/NQ_C05_2026_FROZEN_PROTOCOL.md'


def query(c,a,spans,baseline):
    return original.snapshot(a,original.intervals(c,spans),c['pub'],c['contract'],c['scale'],c['past'],baseline,date.fromisoformat(c['day']).toordinal())


def register():
    original.verify();base26.verify()
    paths=[Path(__file__),Path(__file__).with_name('test_nq_c05_2026.py'),Path(original.__file__),Path(__file__).with_name('nq_c05_projection.py'),Path(__file__).with_name('nq_c04_projection.py'),Path(__file__).with_name('nq_n14_2026_cases.py'),PROTOCOL,base26.CAL,base26.AUDIT,base26.NEW,base26.PRIVATE/'predictions2026.json']
    core.save(OUT/'freeze.json',dict(status='before_C05_2026_aggregation',registered_at=pd.Timestamp.now(tz='UTC').isoformat(),sha256={str(p):core.digest(p) for p in paths},period=['2026-01-02','2026-08-06'],sessions=155,new_variants=0,new_fits=0,period_status='authorized_reused_development'))


def verify():
    original.verify();base26.verify()
    for p,h in json.loads((OUT/'freeze.json').read_text())['sha256'].items():assert core.digest(Path(p))==h,p


def prepare():
    verify();cc=[c for c in cases() if c['clock']=='00:00' and c['day'].startswith('2026')]
    bases={r['day']:r for r in json.loads((base26.PRIVATE/'predictions2026.json').read_text()) if r['clock']=='00:00' and r['method']=='marginal_sum'}
    assert len(cc)==len(bases)==155 and [c['day'] for c in cc]==sorted(bases)
    d=pd.read_parquet(base26.NEW);a=np.column_stack([core.epoch_seconds(d.timestamp),d.instrument_id,d[['open','high','low','close','volume']].to_numpy(),core.epoch_seconds(d.available_at)]);a=a[np.argsort(a[:,0],kind='stable')]
    source={int(cid):a[a[:,1]==cid] for cid in np.unique(a[:,1])}
    cal=pd.read_csv(base26.CAL);cal['s']=core.epoch_seconds(cal.start);cal['e']=core.epoch_seconds(cal.end);spans={day:[(float(r.s),float(r.e)) for r in z.itertuples()] for day,z in cal.groupby('session',sort=True)}
    rows=[];arc=[]
    for c in cc:
        b=bases[c['day']];assert c['contract']==b['contract'] and c['scale']==b['D20']
        data=source.get(c['contract'],np.empty((0,8)));legs,decisions=query(c,data,spans[c['day']],b['levels'])
        poisoned={**c,'target_known':not c['target_known'],'target':np.array([1e10,-1e10]),'first':np.array([0,0]),'post':np.empty((0,3))}
        assert query(poisoned,data,spans[c['day']],b['levels'])[1]==decisions
        for method in original.METHODS:
            if method=='baseline':r={**b,'method':method}
            else:
                lev=decisions[method]['levels'];lev=None if lev is None else np.array(lev)
                r=record(c,method,b['forecast'],lev,None,b['max_fit_label_end'],b['max_residual_label_end']);r.update(projection_reason=decisions[method]['reason'],selected_sides=[v is not None for v in decisions[method]['selected']])
            r.update(first_past=[bool(c['target_known'] and c['first'][j]<c['pub']) for j in [0,1]],first_boundary=[bool(c['target_known'] and c['first'][j]==c['pub']) for j in [0,1]],signed_error=None if r['levels'] is None or not c['target_known'] else (np.array(r['levels'])-c['target']).tolist());rows.append(r)
        arc.append(dict(day=c['day'],pub=c['pub'],contract=c['contract'],scale=c['scale'],past=None if c['past'] is None else list(c['past']),legs=legs,decisions=decisions))
    core.save(PRIVATE/'predictions.json',rows);core.save(PRIVATE/'archive.json',arc);core.save(OUT/'run.json',dict(sessions=155,rows=465,unknown_days=sum(not c['target_known'] for c in cc),new_fits=0,current_outcome_poison_pass=True,freeze_sha256=core.digest(OUT/'freeze.json')))
    print('C05_2026 prepared155sessions, no new fit')


def report():
    verify();rows=json.loads((PRIVATE/'predictions.json').read_text());v=original.summary(rows);paired={}
    for ref in ['baseline','placebo']:
        for k in original.METRICS:
            x=contrast([{**r,'strict_joint':flag(r,k)} for r in rows if r['method']=='projection'],[{**r,'strict_joint':flag(r,k)} for r in rows if r['method']==ref])
            if k=='future_sum':x.pop('candidate_only');x.pop('reference_only')
            paired[ref+'/'+k]=x
    core.save(OUT/'evaluation.json',dict(status='authorized2026_reused_not_independent',period=['2026-01-02','2026-08-06'],results=v,paired=paired,new_variants=0))
    text='# C05 figé —2026autorisé et réutilisé\n\n2janvier–6août2026,155séances,mêmescontrats/calendrierD20et5ciblesinconnues en échec. Aucun réglage ni nouveau fit,formule2024C05inchangée ;pas d’extrapolation après6août.\n\n|Méthode|H|L|Joint|Union complète|Hfutur|Lfutur|Unionfuture|\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
    for m in original.METHODS:text+='|'+m+'|'+'|'.join(str(v[m]['captures'][k]['count'])+'/155' for k in ['H','L','joint','union','future_H','future_L','future_union'])+'|\n'
    for m in original.METHODS:
        z=v[m];future=z['captures']['future_union'];text+=f"\n{m}:unionfuture{100*future['rate']:.2f}%,IC95%[{100*future['ci95'][0]:.2f};{100*future['ci95'][1]:.2f}]%;publications{z['forecasts']}/155,inconnues{z['unknown_targets']},sélection0/1/2côtés{z['selected_sides']},modifications réelles{z['changed_sides']},erreurs{z['errors']}.\n"
    for key,x in paired.items():
        if key.split('/')[-1] in ['future_union','future_sum','joint']:
            unit='côtés/100séances' if key.endswith('future_sum') else 'pp'
            text+=f"\nProjection moins{key}:{x['delta_count']:+d}/155,{100*x['delta_rate']:+.2f}{unit},IC[{100*x['ci95'][0]:+.2f};{100*x['ci95'][1]:+.2f}].\n"
    text+='\nLes taux complets incluent des extrêmes déjàformés ;ils ne remplacent pas les captures réellement futures. Première occurrence de barre strictement après00,frontière séparée,pas heure exacte de tick. Plus de sources/scénarios ne sont pas optimisés.49variantes locales restent le compteur de méthodes ;ce lot est leur évaluation sur une nouvelle période désormais réutilisée. Pas de confiancecalibrée,d’activation,deproduction ni de50%joint revendiqué.\n'
    with (core.ROOT/'docs/NQ_C05_2026_RESULTS.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print({m:{k:v[m]['captures'][k]['count'] for k in ['H','L','joint','union','future_union']} for m in original.METHODS},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['register','prepare','report']);a=p.parse_args();globals()[a.action]()
