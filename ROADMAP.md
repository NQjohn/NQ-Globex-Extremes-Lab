# Feuille de route

26 novembre 2026 — poursuivre vers 30 % : meilleurs valides inchangés291/1551 W1 (18,7621 %) et96/1551 W2 (6,1896 %).442évaluations sauvegardées de60fichiers,438classables et4invalidées062. Contrôles et répétitions compris, pas442expériences indépendantes.

Fed061 terminé et audité sous gel053ae4c : values281/78, quality285/74, baseline291/76. Audit général12408lignes/12360prévisions/4130variables et replay12408comparaisons/288reconstructions mensuelles passés. Contraste prioritaire W1 négatif ; les deux intervalles exploratoires values-quality incluent0. Branche niveau annoncé plus âge close sans variantes.062 reste invalidé sans rerun.

Étape active : faisabilité d’une famille continue de sévérités par splines, avec primitives scalaires et banc mixte inventé séparément revus, incidents conservés, aucune architecture apprise ni fit historique encore admis. Démontrer gradients, domaines, normalisation, enveloppes tous candidats, causalité et coût avant nouveau gel statistique. VVIX reste non admis sur preuves droits/PIT insuffisantes. Final2025+ fermé, caps W1/W2 et ticks inchangés, aucune production.

25 novembre 2026 — objectif utilisateur : 30 % de couverture conjointe à minuit.
Trois agents ont étudié les densités conjointes, les quantiles/copules et la sélection
causale d’experts, puis les scores de couverture, la géométrie et les paires HOD/LOD.
36 évaluations terminées (34 nouvelles, 2 contrôles), sur les mêmes 1 551 séances.
Meilleur nouveau W1 : 17,34 % ; référence conservée : 17,99 % (279/1 551).
Meilleur nouveau W2 : 4,51 % ; référence conservée : 5,16 % (80/1 551).
Objectif 30 % non atteint. Aucun nouveau modèle promu, aucune activation en production.
143 tests réussis ; 55 836 lignes et 55 620 prévisions vérifiées, sans violation détectée.
Les 23 cibles non certifiables et les prévisions absentes comptent comme échecs.
Test final fermé ; caps, ticks et publication à minuit inchangés. Le modèle de 18h
et l’afficheur TradingView restent à leur version antérieure.
Voir reports/MIDNIGHT_TARGET30_V9.md et results/MIDNIGHT_TARGET30_V9_SUMMARY.json.

25 novembre 2026 — 011/012 terminées : 48 variantes de distributions d'extensions,
forêts par feuilles, mélanges de probabilités d'état/sévérité et nouvelles variables
de parcours et de niveaux connus. Meilleurs joints W1 : 11,09 % à 18h et 17,09 %
à minuit ; gains appariés non établis et forte dépendance annuelle. L'objectif
de 80 % reste ouvert, sans changement des caps ni du test final.
La capture Λ_σ(MD) est conservée comme hypothèse : pas de formule ou de preuve
de taux HOD/LOD fournie ; niveaux jour/semaine/mois testés sans mécanisme présumé.

Étude007–010 terminée : inspection réelle des références GitHub/🧊, reconstruction
native5s/15s/1m,48ablations,12boostings,34placements sur support et8variantesVXN/VIX.
Meilleurs joints W1 :10,51%à18h et16,05%àminuit ;80%non atteints. Les apports
individuels testés ne sont pas établis par les IC. LIT manuel reste non mesurable
sans journal d'ancres. Parité numérique Pine/B-ADJ et vintagesIV non certifiés.
Prochain verrou : information prédictive conditionnelle sur les extrêmes encore
à former et disponibilité historique des sources, sans relâcher les caps ni le test final.

Audit résiduel v3 : cinq cibles avec extrema invariants réadmises ; avis de captures
dégradées intégrés, 23 cibles encore en quarantaine. Contrôle ATR strict et proxy
borné séparés ; modèles de masse conjointe et conditionnelle gelés avant scoring.
La certification des halts NQ et des horaires exceptionnels reste ouverte.
32 variantes nouvelles terminées : meilleurs joints W1 9,99 % (18h) et 15,80 %
(minuit). La restauration des publications est presque complète avec le proxy ;
la précision prédictive devient le verrou principal. Prochaines recherches :
sorties point-in-time des quatre indicateurs de référence, régimes et modèles
conditionnels, sans modifier les caps ni libérer le test final.

Mise à jour du 24 novembre 2026 : reconstruction Databento, correction de la pause CME,
rollovers causaux et douze backtests 18h/minuit terminés (EXP-20261124-002).
Certification historique des fermetures exceptionnelles et résolution des 18 cibles
incertaines encore ouvertes. Objectif de couverture conjointe de 80 % non atteint.

- [x] Accès GitHub : dépôt privé existant NQjohn/NQ-Globex-Extremes-Lab.
- [x] Inspection TradingView via navigateur intégré ; exports officiels 5m et 1h.
- [x] Scaffold, pipeline strict, ATR, caps, baselines, métriques, tests.
- [ ] Audit complet calendrier CME historique, interruptions, jours fériés et données manquantes.
- [ ] Identités originales/version des quatre indicateurs ; ne pas assimiler les reconstructions.
- [ ] ATR de référence final validé sur calendrier audité.
- [ ] Backtests exploratoires sur historique réel local, puis validation stricte indépendante.
- [ ] Quantiles, distributions conjointes, ablations des quatre indicateurs, confluence.
- [ ] RF/boosting/ensembles uniquement si baselines insuffisantes ; sélection train/validation.
- [ ] Pareto largeur/couverture, régimes, événements macro point-in-time, bootstrap apparié.
- [ ] Test final après gel ; >=250 sessions puis validation prospective.
- [ ] Pine fidèle après validation ; ordonnanceur NY avec contrôle de fraîcheur.
# Mise à jour25novembre2026 — mathématiques / calendrier

- [x] 52 comparaisons013/014, volatilités robustes/asymétriques et normalisation
  des cibles, déviations, horloge, calendriers préannoncés avec inconnus explicites.
- [x] Audit indépendant80652 lignes, contrôles v7 identiques,85 tests ; rapport v8.
- [ ] Gain robuste indépendant :11,86%/17,99%observés, IC de gains incluant0.
- [ ] Compléter/certifier les vintages de calendriers macro et leurs révisions.
- [ ] Objectif80% et validation prospective ; test final reste fermé, caps inchangés.
