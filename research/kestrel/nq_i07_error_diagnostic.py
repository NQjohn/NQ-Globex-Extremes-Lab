"""Post-result error/zero-mixture and temporal-feasibility description, no fit."""
import json
from pathlib import Path
import numpy as np
from . import nq_i07 as run
from . import nq_n01 as core


def main():
    cases=[d for d in json.loads((run.PRIVATE/'cases2020_2023.json').read_text()) if d['day']>='2021-01-01'];assert len(cases)==775
    rows=json.loads((run.PRIVATE/'predictions2020_2023.json').read_text());table={(r['day'],r['method']):r for r in rows};eligible=[d for d in cases if d['target_known'] and d['snapshot']['published']];temporal=[d for d in eligible if d['first1m'] is not None]
    future=np.array([[d['first1m'][j]>d['pub'] for j in range(2)] for d in temporal]);result=dict(status='post_results_pre2026_descriptive_no_fit_no_2026',n=775,known_targets=sum(d['target_known'] for d in cases),published_snapshots=sum(d['snapshot']['published'] for d in cases),known_and_published=len(eligible),minute_certified_days=sum(d['first1m'] is not None for d in cases),known_published_certified=len(temporal),temporal_oracle_NOT_prediction=dict(H=int(future[:,0].sum()),L=int(future[:,1].sum()),joint=int(np.all(future,axis=1).sum()),union=int(np.any(future,axis=1).sum())),extensions={},errors={})
    for j,side in enumerate(['H','L']):
        ext=np.array([d['target'][0]-d['snapshot']['high'] if side=='H' else d['snapshot']['low']-d['target'][1] for d in eligible]);result['extensions'][side]=dict(n=len(ext),zero_count=int((ext==0).sum()),quantiles0_25_50_75_90_100=np.quantile(ext,[0,.25,.5,.75,.9,1]).tolist())
        for method in ['U','P']:
            errors=np.array([table[(d['day'],method)]['prices'][j]-d['target'][j] for d in eligible]);projection_errors=errors if side=='H' else -errors;hits=abs(errors)<=20+1e-8
            result['errors'][method+'/'+side]=dict(n=len(errors),absolute_error_median=float(np.median(abs(errors))),absolute_error_mean=float(np.mean(abs(errors))),hits=int(hits.sum()),hits_zero_extension=int((hits&(ext==0)).sum()),overproject_more20=int((projection_errors>20+1e-8).sum()),underproject_more20=int((projection_errors<-20-1e-8).sum()))
    assert result['temporal_oracle_NOT_prediction']==dict(H=450,L=420,joint=205,union=665)
    core.save(run.OUT/'error_diagnostic_pre2026.json',{**result,'script_sha256':core.digest(Path(__file__))})
    text='# I07 : erreurs et mixture zéro, diagnostic pré2026\n\nAucun nouveau modèle, offset, heure ou prix2026.775dates conservées ;749ciblesconnues,697snapshots publiables,682jours connus+publiables.\n\nÀ09:25, le plafond temporel ORACLE du joint strict minute certifié est205/775=26,45 %, même si les prix futurs étaient connus. H450,L420,union665 ; ce ne sont pas des prévisions ni un plafond du joint COMPLET ou d’autres horaires/politiques.09:25 simultané n’était pas une demande de John.\n\n'
    for side,r in result['extensions'].items():text+=side+' extensions restantes : '+json.dumps(r)+'\n\n'
    for name,r in result['errors'].items():text+=name+' : '+json.dumps(r)+'\n\n'
    text+='P capture58H/34L déjà à extensionexactement0 contre0/0pourU. Ses gains de prix complets viennent donc surtout de reconnaissance passée ; anticipations H119→108 et L101→105. Une médiane d’erreur un peu moindre ne suffit pas à démontrer une meilleure localisation du futur. La log-MSE cible une position moyenne, pas la masse d’une fenêtre40points ; cela motive un contraste de perte à définir, pas une correction d’offset après scores. Les zéros et la grande dispersion positive doivent être conservés dans toute future loi. GateI07 échoué, aucune promotion rétroactive deU et aucun test2026.\n'
    with (core.ROOT/'docs/NQ_I07_ERROR_DIAGNOSTIC.md').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    print(result,flush=True)


if __name__=='__main__':main()
