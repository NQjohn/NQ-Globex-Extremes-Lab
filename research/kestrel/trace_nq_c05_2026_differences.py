"""Trace rare paired differences privately; no tuning from these examples."""
import json
from . import nq_n01 as core
from . import nq_c05_2026 as run
from .nq_n15 import flag


def main():
    run.verify();cc={c['day']:c for c in run.cases() if c['day'].startswith('2026') and c['clock']=='00:00'}
    rows={(r['day'],r['method']):r for r in json.loads((run.PRIVATE/'predictions.json').read_text())}
    arcs={r['day']:r for r in json.loads((run.PRIVATE/'archive.json').read_text())};trace=[];public={}
    for metric in ['future_union','joint','H','L']:
        gained=[];lost=[]
        for day,c in cc.items():
            p=rows[(day,'projection')];b=rows[(day,'baseline')]
            delta=int(flag(p,metric))-int(flag(b,metric))
            if not delta:continue
            (gained if delta>0 else lost).append(day)
            source=arcs[day];assert all(l['available_at']<=c['pub'] for l in source['legs'])
            trace.append(dict(day=day,metric=metric,delta=delta,publication=c['pub'],contract=c['contract'],
                C05_levels=p['levels'],N14_levels=b['levels'],target=None if c['target'] is None else c['target'].tolist(),
                first=None if c['first'] is None else c['first'].tolist(),error_C05=p['error'],error_N14=b['error'],
                source_legs=source['legs'],fixed_decision=source['decisions']['projection']))
        public[metric]=dict(gained_dates=gained,lost_dates=lost,gained_count=len(gained),lost_count=len(lost))
    core.save(run.PRIVATE/'paired_difference_trace.json',trace);core.save(run.OUT/'paired_difference_dates.json',public)
    with (core.ROOT/'docs/NQ_C05_2026_RESULTS.md').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\nTraçabilité des discordances :'+json.dumps(public,ensure_ascii=False)+'. Niveaux/erreurs/premiersinstants et bougies sources sont conservés uniquement dans le journal privé paired_difference_trace.json ;aucun réglage d’après ces cas.\n')
    print(public)


if __name__=='__main__':main()
