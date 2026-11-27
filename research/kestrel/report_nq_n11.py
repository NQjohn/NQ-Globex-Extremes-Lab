import json
from . import nq_n01 as core
from . import nq_n11 as model

def main():
    q=json.loads((model.OUT/'diagnostic.json').read_text());audit=json.loads((model.OUT/'independent_audit.json').read_text())
    lines=['# N11 — support direct des anciens extrema insuffisant','',
        'Oracle utilisant la vérité FUTURE pour choisir parmi un support figé, jamais une performance prévisionnelle ou une borne universelle. Aucun nouveau modèle entraîné, cumul34 inchangé. Protocole01aec65, code382d227, critère sur775 séances2021–2023 séparément18h/minuit ;2024 non scoré. Toutes dates conservées, inconnues échouent.', '',
        '| Heure / groupe | n | Oracle conjoint | Oracle H / L | Supports moyens H / L | Paires distinctes min/Q25/médiane/Q75/max |',
        '|---|---:|---:|---:|---:|---|']
    for k,v in q['results'].items():
        lines.append(f"| {k} | {v['n']} | {v['oracle_joint']} ({100*v['oracle_rate']:.2f}%) | {v['oracle_H']} / {v['oracle_L']} | {v['support_mean_H']:.2f} / {v['support_mean_L']:.2f} | {v['pair_count_quantiles_0_25_50_75_100']} |")
    lines+=['','Support avant publication : H/L des dernières1/5/20 séances connues clôturées du même contrat sélectionné, plus H/L du préfixe disponible àminuit uniquement. Fenêtres connues pouvant sauter des quarantaines ; toutes dates et fins sont journalisées. Pas de raccord intercontrat, ajustement futur, offset ou union croissante après scores.', '',
        'Décision préfixée : fermer cette bibliothèque aux DEUX horaires sans entraîner de sélecteur. Même le choix futur parfait ne peut atteindre50% dans CE support. Cela ne prouve ni impossibilité générale ni inutilité des anciens repères comme contexte ; EXP011/012 les utilisaient déjà comme features. Powell029 portait sur FVG/OB,041 sur Quant/Kestrel exclus, N10 sur poids de résidus. N11 est une contrainte directe de prix sans modèle de distribution.', '',
        f"Audit indépendant : {audit['contexts']} contextes et{audit['references_reconstructed']} références reconstruites depuis les prix5m, dates/contrats/qualité Q01/fins de séances vérifiés, toutes paires/oracles reproduits. Deux tests supplémentaires poison labels courants/futurs et autres contrats passent. Les inconnues n'alimentent pas les références complètes. Le préfixe est une observation partielle, pas une certification de la cible finale.", '',
        'Information manquante pour cette bibliothèque : les prix des nouveaux extrêmes qui ne sont proches d’aucun repère fixé. Un meilleur sélecteur de ces mêmes candidats ne peut créer ces prix. Aucun horizon ou offset ajouté pour augmenter artificiellement la couverture oracle. Une nouvelle famille devrait construire ces prix nouveaux par un mécanisme causal différent et un contraste isolé, après déduplication ; aucune certitude qu’un tel mécanisme existe.', '',
        'Contexte :2017–2023 développement déjà réutilisé ; support plus grand augmente mécaniquement la couverture oracle. Aucun score de sélection live, aucune confiance calibrée, aucune activation. Test final2025+ fermé, R2/caps inchangés.']
    (core.ROOT/'docs/NQ_N11_RESULTS.md').write_bytes(('\n'.join(lines)+'\n').encode('utf8'))
    print(q['decision'])

if __name__=='__main__':main()
