"""Future-using C/R counterfactuals: diagnostics only, never model inputs."""
import json
import math
from pathlib import Path
import numpy as np
from . import nq_n01 as core
from . import nq_q01_control as model

def wilson(k,n):
    z=1.959963984540054;p=k/n;den=1+z*z/n
    mid=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return dict(count=k,n=n,rate=p,ci95=[max(0,mid-half),min(1,mid+half)])

def summarize(rows):
    valid=[r for r in rows if r['forecast'] and r['geometry'] is not None]
    ec=np.array([r['geometry']['center_signed'] for r in valid]);er=np.array([r['geometry']['range_signed'] for r in valid])
    n=len(rows)
    for r in valid:
        g=r['geometry'];assert abs(max(r['error'])-(abs(g['center_signed'])+abs(g['range_signed'])/2))<1e-7
    def stats(v):
        return dict(n=len(v),mean=float(v.mean()),MAE=float(abs(v).mean()),quantiles_05_25_50_75_95=np.quantile(v,[.05,.25,.5,.75,.95]).tolist())
    return dict(sessions=n,known_forecasts=len(valid),unknown_targets=sum(not r['target_known'] for r in rows),
        abstentions=sum(not r['forecast'] for r in rows),signed_center_points=stats(ec),signed_range_points=stats(er),
        actual_joint=wilson(sum(r['joint'] for r in rows),n),
        future_oracle_center_known=wilson(int(sum(abs(er)<=40+1e-8)),n),
        future_oracle_range_known=wilson(int(sum(abs(ec)<=20+1e-8)),n))

def main():
    model.verify_sources();rows=[]
    for name in ['development.json','evaluation_private.json']:rows+=json.loads((model.PRIVATE/name).read_text())
    blocks={}
    for clock in ['18:00','00:00']:
        rr=[r for r in rows if r['clock']==clock]
        groups={'all':rr,**{c:[r for r in rr if r['cohort']==c] for c in ['initial','validation','evaluation']},
            **{str(y):[r for r in rr if r['day'].startswith(str(y))] for y in range(2017,2025)}}
        for name,g in groups.items():blocks[f'{clock}/{name}']=summarize(g)
    result=dict(status='FUTURE_ORACLES_DIAGNOSTIC_NOT_PREDICTIONS_NOT_UNIVERSAL_BOUNDS',results=blocks,
        protocol_sha256=core.digest(core.ROOT/'docs/NQ_Q01_BOTTLENECK_PROTOCOL.md'),source_sha256=core.digest(Path(__file__)),
        model_manifest_sha256=core.digest(model.OUT/'manifest.json'),identity_checked_all_known_forecasts=True,
        IC='Wilson descriptive, ignores serial dependence and adaptivity',holdout_price_rows_read=0,
        antecedent='N03 N01_N02_CR_diagnostic: same identity and future C/R oracles')
    core.save(core.ROOT/'research/kestrel/nq_q01_20261126/bottleneck.json',result)
    lines=['# Verrou quantitatif Q01 : diagnostics C/R','',
        'Contrefactuels utilisant le futur, jamais des prédictions ou des bornes universelles. Antécédent N03 sur N01/N02, adapté sans revendication de nouveau modèle. Protocole gelé fe457a8. IC Wilson descriptifs, sans correction de dépendance ou adaptativité. Inconnues/absences en échec, toutes les séances conservées. Identité algébrique vérifiée sur chaque prévision connue.', '',
        '| Heure / groupe | n | Prévisions connues | Joint réel | Centre réel connu | Amplitude réelle connue | eC moyen / MAE | eR moyen / MAE |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for key,b in blocks.items():
        def fmt(k):
            v=b[k];return f"{v['count']} ({100*v['rate']:.2f}%)"
        c=b['signed_center_points'];r=b['signed_range_points']
        lines.append(f"| {key} | {b['sessions']} | {b['known_forecasts']} | {fmt('actual_joint')} | {fmt('future_oracle_center_known')} | {fmt('future_oracle_range_known')} | {c['mean']:.2f} / {c['MAE']:.2f} | {r['mean']:.2f} / {r['MAE']:.2f} |")
    lines+=['','Quantiles signés et IC/effectifs complets : research/kestrel/nq_q01_20261126/bottleneck.json. Les erreurs sont en points, D20 ne devient pas un ATR.2024 décrit uniquement ; la prochaine décision doit utiliser2017–2023 et le registre des expériences. Aucun nouveau fit, aucun test final ouvert.']
    (core.ROOT/'docs/NQ_Q01_BOTTLENECK_RESULTS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf8'))
    print(json.dumps({k:v for k,v in blocks.items() if k.endswith('/initial') or k.endswith('/validation')},indent=2))

if __name__=='__main__':main()
