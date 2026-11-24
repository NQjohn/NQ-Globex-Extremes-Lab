# Premier état du laboratoire — 24 novembre 2026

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
| globex_open | atr_half | W1 | 1566 | 319 | 2.49% | 3.00% | 0.32% |
| globex_open | atr_half | W2 | 1566 | 319 | 1.34% | 2.11% | 0.19% |
| globex_open | atr_median | W1 | 1566 | 319 | 3.13% | 3.58% | 0.83% |
| globex_open | atr_median | W2 | 1566 | 319 | 1.66% | 1.98% | 0.38% |
| globex_open | empirical_mass | W1 | 1566 | 319 | 4.60% | 4.98% | 0.77% |
| globex_open | empirical_mass | W2 | 1566 | 319 | 2.62% | 2.94% | 0.06% |
| midnight | atr_half | W1 | 1566 | 323 | 2.87% | 2.94% | 0.26% |
| midnight | atr_half | W2 | 1566 | 323 | 1.60% | 1.85% | 0.06% |
| midnight | atr_median | W1 | 1566 | 323 | 3.13% | 4.53% | 0.83% |
| midnight | atr_median | W2 | 1566 | 323 | 1.85% | 2.87% | 0.32% |
| midnight | empirical_mass | W1 | 1566 | 323 | 6.32% | 6.58% | 1.02% |
| midnight | empirical_mass | W2 | 1566 | 323 | 4.47% | 5.24% | 0.64% |

Meilleur score observé : midnight / empirical_mass / W1.
16 doubles réussites sur 1566 journées nominales,
1243 prévisions manquantes pénalisées. Joint 1.02%,
IC95 bootstrap temporel [0.45%, 1.79%].
Le meilleur a été choisi après comparaison de 12 variantes : cet IC n'est pas ajusté
à la sélection multiple. Largeur moyenne 50.00 points par zone.
HOD/LOD marginaux et métriques futures minuit, mois, années et jours sont dans le JSON.
Aucun avantage robuste minuit/18h démontré par ce diagnostic de qualité limité.

## Données et ATR

Historique brut local Databento OHLCV1s retrouvé ; dérivé 5m hérité : 982521 lignes
et 4155 dates observées jusqu'à août2026. Partie développement/validation nominale :
3779 dates, 877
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
