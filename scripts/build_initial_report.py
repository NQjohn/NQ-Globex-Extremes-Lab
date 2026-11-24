import json
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
run=json.loads((ROOT/'results/EXP-20261124-001.json').read_text())
rows=run['results']
best=max(rows,key=lambda r:r['metrics']['joint_accuracy'])
m=best['metrics']
text='''# Premier état du laboratoire — 24 novembre 2026

## Résultat réellement obtenu

12 comparaisons exploratoires sur données réelles : trois baselines × deux caps
× deux horaires. Validation chronologique 2019–2024 ; réserve >=2025 non évaluée.
Aucun modèle validé ni activé. Aucune preuve que 80% soit atteint ou impossible.
Les données synthétiques servent uniquement aux tests unitaires.

**Calendrier nominal non audité CME : les chiffres ci-dessous ne sont pas une
estimation définitive sur l'ensemble des véritables séances éligibles.** La règle
276 barres pénalise aussi des interruptions potentiellement légitimes. Ce diagnostic
mesure autant l'insuffisance d'admission des données que le modèle.

| Heure | Baseline | Cap | Journées nominales | Prévisions valides | HOD | LOD | Joint |
|---|---|---|---:|---:|---:|---:|---:|
'''
for r in rows:
    a=r['metrics']
    text+=f"| {r['mode']} | {r['model']} | {r['width_model']} | {a['sessions']} | {a['valid_predictions']} | {a['hod_accuracy']:.2%} | {a['lod_accuracy']:.2%} | {a['joint_accuracy']:.2%} |\n"
text+=f'''
Meilleur score observé : {best['mode']} / {best['model']} / {best['width_model']}.
{m['fully_successful']} doubles réussites sur {m['sessions']} journées nominales,
{m['missing_predictions']} prévisions manquantes pénalisées. Joint {m['joint_accuracy']:.2%},
IC95 bootstrap temporel [{m['joint_ci95'][0]:.2%}, {m['joint_ci95'][1]:.2%}].
Le meilleur a été choisi après comparaison de 12 variantes : cet IC n'est pas ajusté
à la sélection multiple. Largeur moyenne {m['mean_width']:.2f} points par zone.
HOD/LOD marginaux et métriques futures minuit, mois, années et jours sont dans le JSON.
Aucun avantage robuste minuit/18h démontré par ce diagnostic de qualité limité.

## Données et ATR

Historique brut local Databento OHLCV1s retrouvé ; dérivé 5m hérité : 982521 lignes
et 4155 dates observées jusqu'à août2026. Partie développement/validation nominale :
{run['manifest']['development_validation_sessions']} dates, {run['manifest']['complete_nominal_sessions']}
complètes selon règle nominale stricte. Source dérivée non reconstruite indépendamment.
Mapping de contrats = leader en volume de la séance observée précédente, non ajusté.
ATR réinitialisé aux changements de contrat et jours incomplets : forte perte de disponibilité.

Exports officiels du navigateur intégré : 317 barres5m et 2231 barres1h, sans volume.
ATR14 SMA calculé sur dernières séances nominales terminées, au 23novembre :
**1166,3214285714287 points**, provisoire. Série continue B-ADJ ; calendrier et mapping
réels encore à auditer. La séance en cours du24novembre est exclue.
La configuration garde atr_reference=null et production_enabled=false ; le candidat
réel est enregistré séparément avec méthode, date et manifeste.

## Références et documentation

Cahier des charges original, AGENTS, roadmap, dictionnaire, protocole et limitations
versionnés. Douze sources primaires enregistrées avec limites et licences ; SSRN403
explicite. Quatre fiches d'indicateurs, inventaire GitHub et mise à jour utilisateur
dans research/indicators/REFERENCE_UPDATE.md. La référence est le template/layout 🧊.
Code Quant VWAP lu en UI puis retrouvé dans indicators_TV/quant_vwap.
LIT candidat manuel trouvé sur GitHub : ne prédit pas causalement depuis son ancre.
Les quatre contributions individuelles ne sont pas encore mesurées.

## Vérification et sauvegardes

Premier commit : 87b7c48 (pipeline/protocole), poussé et SHA distant vérifié.
Correction de jointure temporelle : 69d6819, commit de l'expérience exécutée.
Échec initial pré-score conservé dans research/FAILED_EXPERIMENTS.md.
Tests : invariants ATR/DST/rollover/caps/ticks/absence de futur/joint/immutabilité ;
voir tests/test_invariants.py et logs/verification.txt pour le dernier résultat.
Les résultats et sources documentaires suivants sont sauvegardés par commit séparé.
Les prix bruts, codes sans licence établie et clés restent exclus du push.

## Travail restant

1. Remplacer le calendrier nominal par segments CME historiques vérifiés ; diagnostiquer
   les 273barres légitimes, trous fournisseurs et véritables journées manquantes.
2. Finaliser les correspondances des alias 🧊 avec leurs versions GitHub et enregistrer
   les sorties historiques causalement disponibles ; aucune substitution implicite.
3. Auditer la sélection de contrats et compléter les données récentes autorisées ;
   choisir une représentation cohérente pour ATR et modèles à travers rollover.
4. Geler l'ATRref final puis comparer W3/W5, volatilité et horizons, quantiles,
   distributions conjointes et ablations. W4 reste strictement alias W3.
5. Comparer Pareto précision/largeur en validation, garder les caps de production,
   puis tester la réserve après gel et démarrer la validation prospective.
6. Pine fidèle et planification réelle seulement après validation. Aucune prévision
   quotidienne chiffrée n'est inventée et aucune automatisation de production n'est active.
'''
(ROOT/'reports/INITIAL_STATUS.md').write_text(text,encoding='utf-8')
print('Initial report built from immutable actual results.')
