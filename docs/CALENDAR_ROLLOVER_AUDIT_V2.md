# Audit calendrier et rollovers v2 — 2026-11-24

## Périmètre et protection du test final

Développement2017–2018, validation2019–2024 uniquement. Le brut local
`C:\Users\John\Documents\NQ.parquet` est un export Databento OHLCV1s avec contrats
outrights et spreads. Reconstruction indépendante des seules lignes outright NQ.
Aucune ligne de prix >=2025 n'est décodée. Les row groups Parquet sont sélectionnés
avec **max(ts_event)<2025-01-01** ; le groupe1317, qui chevauche la frontière, est
laissé entièrement non lu. Conséquence explicite :30/31décembre2024 restent partiels
ou indisponibles dans le cache et demeurent pénalisés dans les scores. La lecture des
métadonnées et le hachage binaire du fichier ne constituent pas une analyse du test.
Les fichiers de prix dérivés et journaux de prévision restent locaux/exclus de Git.

## Causes établies avant lecture des nouveaux scores

1. Avant le28juin2021, pause16:15–16:30NY :273barres5m attendues. Après :276.
   La règle constante276 invalidait606journées2019–2024 qui avaient273barres.
2. Clôtures anticipées : typiquement228barres jusqu'à13hNY,231jusqu'à13h15,
   et183pour les exceptions Good Friday/NFP à09h15. Ce ne sont pas des séances tronquées
   par défaut. Fermetures complètes retirées du calendrier **avant** scoring.
3. La bibliothèque locale CMES d'exchange_calendars ferme à17hCT et reconnaît ses
   approximations multi-produits : elle n'est pas adaptée sans correction au NQ.
   pandas_market_calendars5.4.0 conserve la pause après2021 et ouvre à tort Good Friday2024.
   Ces erreurs sont corrigées explicitement ; pas de mise à jour silencieuse de dépendance.
4. L'ATR précédent réinitialisait14séances d'échauffement à chaque rollover. Le cache
   sélectionné ne conservait pas les clôtures du nouveau contrat avant le roll.
   La reconstruction garde tous les outrights. Le TR d'une séance sélectionnée utilise
   la clôture **du même contrat** à la séance précédente, puis alimente un état Wilder
   continu en points. Le seul changement de contrat ne réinitialise plus l'état.
5. À18h, l'ancre peut désormais lire la clôture historique du nouveau contrat, au lieu
   d'exiger l'identité du contrat sélectionné la veille. Volume utilisé pour choisir le
   contrat : dernière séance OPEN terminée seulement ; pas de retour à une échéance passée.
6. La complétude future de la séance ne décide plus si une prévision pouvait être publiée.
   La qualité des cibles est distincte et n'autorise l'entraînement qu'après clôture.
   Une prévision produite mais sans cible fiable compte dans les publications ; son
   succès reste inconnu et est compté comme échec dans la couverture conservatrice globale.

## Calendrier de recherche, pas certification totale

Horaires normaux et changement2021 corroborés par CME. Dates de jours fériés produites
par calendrier produit versionné et corrigé, puis rapprochées des imprimés réels sans
regarder les scores. Black Friday, veille de Noël et véritables veilles du4juillet :
13h15NY. Le3juillet2020 est le jour observé de la fête, donc13hNY et non une veille.
Good Friday2024 est fermé ; les exceptions2021/2023 ouvertes à09h15 sont conservées.

Les archives annuelles CME complètes n'ont pas toutes été récupérées. Les exceptions
holiday gardent `verified=false`, un statut de recherche distinct et un cohort reporting
séparé. La commande stricte ne doit pas transformer ce statut en calendrier de production.
Les dates sont des fenêtres de prévision se terminant le jour civil NY ; elles ne sont
pas assimilées automatiquement aux trade dates CME, qui peuvent regrouper des périodes
de jours fériés. DST géré par fuseaux IANA, jamais par un décalage UTC constant.

## Incidents non résolus sans inventer de données

Les OHLCV Databento n'impriment pas d'intervalle sans transaction. Une absence ne prouve
donc pas une panne fournisseur. Plusieurs trous de mars2020 coïncident avec limit-down
et MWCB officiels ; sans états de marché horodatés complets, ils restent signalés et
les cibles ne sont pas déclarées certaines. Aucun jour défavorable n'est supprimé.
Des imprimés aux limites de pause (16:15:00 ou16:29:57–59NY) génèrent des barres en
dehors des segments. Ils sont conservés dans l'audit et non déplacés ou remplis.
Des trous plus longs, notamment27février2019 et1juillet2020, restent non expliqués.
Un TR réellement incomplet continue à réinitialiser l'échauffement plutôt que d'injecter
une volatilité fabriquée. Ces choix conservateurs expliquent les absences résiduelles.

## Références consultées

- CME,14juin2021, suppression pause à compter du28juin :
  https://www.cmegroup.com/notices/electronic-trading/2021/06/20210614.html
- CME, certification21-244R,11juin2021 :
  https://www.cmegroup.com/market-regulation/rule-filings/2021/6/21-244R_2.pdf
- CME,14septembre2015, clôture avancée à16hCT :
  https://www.cmegroup.com/tools-information/lookups/advisories/electronic-trading/20150914.html
- Databento, convention OHLCV/barres sans transactions et daily UTC :
  https://databento.com/docs/schemas/ohlcv
- Code primaire pandas_market_calendars,Apache2.0, version locale5.4.0 inspectée :
  https://github.com/rsheftel/pandas_market_calendars/blob/master/pandas_market_calendars/calendars/cme.py
  Le master consulté contient déjà certaines corrections absentes de la version locale.
- CME, Good Friday2024, absence de mouvement de variation et prix reportés :
  https://www.cmegroup.com/tools-information/holiday-calendar/files/2024-good-friday-advisory.pdf
  Cette notice de clearing ne suffit pas seule à certifier tous les horaires Globex.
- CME, règles de roll coutumières ; ne pas imposer rétroactivement une convention courante
  à l'historique. Le laboratoire utilise une règle propre explicite au volume passé :
  https://www.cmegroup.com/trading/equity-index/rolldates.html
- SEC/NYSE,18mars2020, MWCB9/12/16mars :
  https://www.sec.gov/files/rules/sro/nyse/2020/34-88413.pdf
- Source institutionnelle SIFMA,23mars2023, heures CME Good Friday/NFP2023 :
  https://www.sifma.org/news/press-releases/sifma-recommends-an-early-market-close-on-april-7-in-the-u-s-in-observance-of-good-friday

Les documents sont référencés sans redistribution du texte intégral ou des prix licenciés.
Registres d'audit :results/audit_calendar_rollovers_v2/. Aucun paramètre de largeur ni
modèle n'est optimisé dans cette étape. Résultats antérieurs conservés intégralement.
