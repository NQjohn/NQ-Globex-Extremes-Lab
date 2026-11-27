"""Evaluate all frozen branches after chronological choice; no retuning."""
import json
from . import nq_n01 as core
from . import nq_n10 as model
from .nq_n10_verify import verify
from .report_nq_n05 import price_contrast
from .complete_nq_n03 import contrast

def main():
    verify();selection=json.loads((model.OUT/'selection.json').read_text());assert selection['manifest_sha256']==core.digest(model.OUT/'manifest.json')
    rows=json.loads((model.PRIVATE/'evaluation_private.json').read_text());summaries=model.summary(rows);comp={}
    for a,b in [('event','placebo'),('event','control'),('placebo','control')]:
        x=[r for r in rows if r['method']==a];y=[r for r in rows if r['method']==b]
        comp[a+'-'+b]=dict(price=price_contrast(x,y),strict=contrast(x,y))
    result=dict(status='reused2024_exploratory_not_independent',results=summaries,contrasts=comp,
        selection_sha256=core.digest(model.OUT/'selection.json'),choice=selection['choice'],holdout_price_rows_read=0)
    core.save(model.OUT/'evaluation.json',result)
    lines=['# N10 — événement de close contre placebo','',
        'Protocole676280d, code1f08edf, choix validationa712b5c avant agrégation2024. Deux nouvelles règles àminuit, cumul34 ; contrôle Q01 rejoué exactement, pas de nouvelle régression. Toutes2017–2024 sont du développement réutilisé.', '',
        'Événement = premier close disponible s’écartant d’au moins D20/20 du dernier close événement, un seul par bougie sans interpolation ;12 derniers signes, minimum4. Distance d’édition, kernel exp(−d/2), moitié masse uniforme sur tous les résidus, moitié sur donneurs admissibles. Même banque252, scénarios physiques et candidats que Q01. Placebo permute les signes par date avec seed fixe ; conserve compte et longueur. Ce n’est pas un test de permutation donnant une p-value.', '',
        f"Choix gelé sur775 séances2021–2023 : **{selection['choice']}**. Prix conjoints contrôle={selection['validation']['control']['joint']['count']}, placebo={selection['validation']['placebo']['joint']['count']}, event={selection['validation']['event']['joint']['count']}. Toutes variantes rapportées ; aucun remplacement du choix après2024.", '',
        '| Méthode00h | Prix conjoints2024, IC95 | Strict | H / L | Prévisions | Contextes actifs | Contacts futurs H / L | C / R MAE |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for k,v in summaries.items():
        j=v['joint'];lo,hi=j['ci95'];g=v['geometry']
        lines.append(f"| {k} | {j['count']}/259 ({100*j['rate']:.2f}%, {100*lo:.2f}–{100*hi:.2f}%) | {v['strict_joint']['count']} | {v['H']['captures']} / {v['L']['captures']} | {v['forecasts']}/259 | {v['event_active']} | {v['H']['future_level_contacts']} / {v['L']['future_level_contacts']} | {g['C_MAE']:.2f} / {g['R_MAE']:.2f} |")
    lines+=['','247 cibles connues,12 inconnues conservées en échec. Fréquence/conditionnel et tous effectifs détaillés dans evaluation.json. Aucun niveau déplacé après publication. D20 médiane de ranges, pas ATR ; les masses ne sont pas une confiance calibrée.', '', 'Contrastes appariés de prix, blocs4semaines/2000/seed26011, sans correction de sélection adaptative :']
    for key,v in comp.items():
        q=v['price'];lo,hi=q['ci95'];lines.append(f"- {key} : {q['delta_count']:+d}/259, {100*q['delta_rate']:+.2f}pp, IC95[{100*lo:+.2f};{100*hi:+.2f}].")
    lines+=['','Déduplication : EXP023 horaire, EXP040 aligné/DTW, EXP057 blocs OHLC, N03/path et N07 sont des antécédents distincts. Ici le contraste vise seulement l’ordre des événements de closes et ses poids sur les mêmes résidus. Le placebo garde information de déséquilibre/longueur ; un contraste nul ne prouve pas que tout trajet est inutile. Aucun seuil, pas, longueur, seed ou poids ajusté après scores.18h reste le contrôle Q01 :9/259 en2024, protocole conservé séparément.', '',
        'Le diagnostic C/R Q01 porte sur le placement FINAL après optimisation de masse. Le biais négatif d’amplitude n’est pas directement un défaut de la régression HGB brute ; une perte0/1 peut privilégier un mode étroit. Aucune grille d’offsets ajoutée.', '',
        'Limites : bar-end nominal, latence de réception inconnue, calendriers partiellement certifiés, quarantaine fournisseur conservatrice sans preuve de correction locale. Pas d’ordre high/low intrabougie inventé. Test final2025+ fermé, aucun cap/production/R2 modifié. Aucun50% ni indicateur fiable démontré.']
    (core.ROOT/'docs/NQ_N10_RESULTS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf8'))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],active=v['event_active']) for k,v in summaries.items()}));print(json.dumps(comp))

if __name__=='__main__':main()
