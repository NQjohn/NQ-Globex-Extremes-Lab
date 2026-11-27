import json
from . import nq_n01 as core
from . import nq_n12_r1 as model
from .report_nq_n05 import price_contrast
from .complete_nq_n03 import contrast

def main():
    model.verify();s=json.loads((model.OUT/'selection.json').read_text());assert s['manifest_sha256']==core.digest(model.OUT/'manifest.json')
    rows=json.loads((model.PRIVATE/'evaluation_private.json').read_text());result=model.summary(rows);comp={}
    for a,b in [('bridge_posterior','bridge_prior'),('bridge_posterior','control'),('bridge_prior','control')]:
        aa=[r for r in rows if r['method']==a];bb=[r for r in rows if r['method']==b];comp[a+'-'+b]=dict(price=price_contrast(aa,bb),strict=contrast(aa,bb))
    core.save(model.OUT/'evaluation.json',dict(status='reused2024_exploratory',choice=s['choice'],results=result,contrasts=comp,
        selection_sha256=core.digest(model.OUT/'selection.json'),attempts_cumulative=36,holdout_price_rows_read=0))
    lines=['# N12 r1 — ponts conditionnés par un état terminal latent','',
        'Deux nouvelles règles àminuit, cumul36. Prior empirique des252 états terminaux clôturés, variance médiane20 connue, trajets de ponts futurs engendrés avec mêmes innovations/scénarios pour prior et posterior. Contrairement àN10, aucun scénario C/logR ou résidu du contrôle ne construit les prix. N12 ne prétend pas inventer les modèles browniens : le conditionnement terminal et sa mise à jour sont le contraste avec la loi àdrift nul déjà étudiée dans H-v8-law.', '',
        'Le contrôle prior tient DÉJÀ compte du dernier prix P par le point de départ des ponts et des extrema connus par le support. Le contraste mesure seulement la repondération des états terminaux via la vraisemblance du déplacement du préfixe ; pas l’apport de toute l’information du préfixe.', '',
        f"Choix gelé avant2024 : **{s['choice']}**, sur toutes775 séances2021–2023 : contrôle={s['validation']['control']['joint']['count']}, prior={s['validation']['bridge_prior']['joint']['count']}, posterior={s['validation']['bridge_posterior']['joint']['count']}.2024 et le reste sont du développement réutilisé, aucune preuve indépendante.", '',
        '| Méthode00h | Prix conjoints2024, IC95 | Strict | H / L | Prévisions | Générateur actif | Contacts futurs H / L | C / R MAE |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for k,v in result.items():
        j=v['joint'];lo,hi=j['ci95'];g=v['geometry']
        lines.append(f"| {k} | {j['count']}/259 ({100*j['rate']:.2f}%, {100*lo:.2f}–{100*hi:.2f}%) | {v['strict_joint']['count']} | {v['H']['captures']} / {v['L']['captures']} | {v['forecasts']}/259 | {v['bridge_active']} | {v['H']['future_level_contacts']} / {v['L']['future_level_contacts']} | {g['C_MAE']:.2f} / {g['R_MAE']:.2f} |")
    lines+=['','247 cibles connues2024,12inconnues en échec ; aucune séance retirée. Conditionnel et fréquence dans evaluation.json. Pas de confiance calibrée. Deux niveaux fixés une fois àminuit, largeur40/ticks.25,18h Q01 conservé séparément. IC appariés par blocs4semaines sans correction d’adaptativité :']
    for k,v in comp.items():
        q=v['price'];lo,hi=q['ci95'];lines.append(f"- {k} : {q['delta_count']:+d}/259, {100*q['delta_rate']:+.2f}pp, IC95[{100*lo:+.2f};{100*hi:+.2f}].")
    lines+=['','Incident de source préservé : worker initial6dad55f possédait la garde de dernière barre mais pas le filtrage explicite de TOUS les blocs actifs pour Q. Aucune sélection/agrégation des scores initiaux consultée. Sorties initiales conservées invalides, source inchangée ; r1 séparée31005fa vérifie grille active unique complète et terminal attendu, n’ajoute aucun label sinon. Paramètres/hypothèse inchangés, pas deux nouvelles variantes ajoutées au compte pour corriger ce défaut.', '',
        'Q ignore les différences de closes àtravers trous/pauses, ne crée pas d’imprimés. Les deux sources de label Y/Q sont toujours dans leur propre contrat et disponibles seulement après clôture. D20 Q01 inchangé, pas ATR. Une variance en slots actifs n’est pas une mesure prouvée de la vraie horloge du marché.', '',
        'Limites du modèle : Gaussianité et endpoint latent sont hypothèses ; prior historique non stationnaire, un seul pont par donneur, extrêmes sur grille de closes5m et non extrema continus exacts. Pas de grille de seed/budget/variance/horloge après scores. Les trajectoires simulées sont des prédictions, pas des parcours OHLC inventés. Le test final2025+ reste fermé ; calendrier/latence et provenance fournisseur restent partiellement certifiés, pas d’activation ni de modification R2/caps. Aucun50% démontré.']
    (core.ROOT/'docs/NQ_N12_RESULTS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf8'))
    print(json.dumps({k:dict(joint=v['joint']['count'],strict=v['strict_joint']['count'],active=v['bridge_active']) for k,v in result.items()}));print(json.dumps(comp))

if __name__=='__main__':main()
