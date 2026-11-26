# v56 — revue d’une seule hypothèse : contexte VVIX retardé

26 novembre 2026. Revue documentaire uniquement, sans implémentation, lecture de prix, extraction numérique, fit ou métrique nouvelle. Le meilleur valide reste **291/1551 W1 et 96/1551 W2**. EXP062 est invalidé et hors classement. Cette proposition ne rouvre aucune branche close ; elle reste **bloquée sur la source**, pas prête à exécuter.

**Hypothèse unique :** le dernier VVIX antérieur admissible à minuit apporte une information sur l’incertitude implicite de la volatilité qui manque aux niveaux VXN/VIX déjà utilisés, et améliore la couverture conjointe du modèle022 à largeur inchangée. Il s’agit d’une nouvelle information vis-à-vis des expériences effectivement réalisées, pas d’une idée jamais évoquée : la revue source v50 avait déjà proposé VVIX, sans extraction numérique ni modèle. Aucun bénéfice, proximité de30% ou indépendance économique vis-à-vis de VIX n’est présumé.

## Vérification des doublons

Le registre et les hypothèses/résultats consignés jusqu’à062, les protocoles pertinents et les fiches 🧊 ont été consultés. Les recherches ciblées de VVIX/VIX9D/VIX3M/vol-of-vol dans `src`, `configs`, `docs`, `research` et `reports` trouvent la revue/acquisition source v50, mais aucun producteur de variables VVIX ni expérience prédictive correspondante. C’est une vérification ciblée, pas une preuve d’absence de toute représentation indirecte.

| Élément déjà étudié | Distinction bornée |
|---|---|
| VXN/VIX et facteurs Kestrel ; références Quant/Kestrel ajoutées en041 | Selon la documentation source conservée, VVIX vient des options sur VIX et mesure la volatilité implicite du prix forward VIX à30jours. Ce n’est ni VXN/VIX, ni la volatilité réalisée de VIX, ni un indicateur NQ direct. Une forte redondance statistique reste possible. |
| Texture027, comptages056, séquences040/044–045 et chemins057 | Ces entrées sont des transformations OHLCV. Elles ne contiennent pas cette information issue d’options. Le contraste proposé conserve le modèle022 et n’ajoute aucune nouvelle séquence ou simulation. |
| CPI058, Fed v54 ; horloges059, DD/DU060 et covariance062 | Aucun taux/âge CPI, taux Fed, horloge passée, excursion, rho, bande ou modification de noyau n’est proposé. Le délai et l’âge de source sont des questions de provenance ; l’âge ne devient pas une variable explicative v56. |

Les fiches `REFERENCE_UPDATE.md`, `LAYOUT_AUDIT_V4.md`, `Kestrel.md`, `Josh_HOD_LOD.md` et `Quant_VWAP.md` distinguent copies personnelles, confirmations et dessins rétroactifs. Elles ne documentent pas une entrée VVIX active du modèle 🧊. Cette hypothèse externe ne revendique donc aucune identité ou validation implicite par ces références. Les variantes de politique de couverture018/025/043, mélanges037, transports021/042/051 et CNN044–045 ont également été écartées comme pistes de substitution trop proches d’essais déjà réalisés.

## Source identifiable, deux obstacles non levés

La seule source envisagée est celle **déjà inventoriée** dans [la revue Cboe](CBOE_DERIVATIVE_CONTEXT_SOURCE_REVIEW_20261126.md) et `data/manifests/cboe_vvix_source_v50.json` : [historique officiel Cboe](https://www.cboe.com/tradable-products/vix/vix-historical-data), [CSV VVIX identifié](https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VVIX_History.csv), [conditions Cboe](https://www.cboe.com/terms/). Ces liens sont repris des preuves existantes, sans nouvelle consultation web.

Le manifeste rapporte2264dates retenues2016–2024, sans doublon, aucune conversion numérique, et un fichier privé filtré SHA256 `7dd005953da660e3a40a407e18c4ada68be577011032726e6730b1b547e8ed64`. Ce fichier n’a pas été ouvert dans cette revue. HTTP200 et accès public ne prouvent ni droits dérivés ni vintages.

Les deux obstacles principaux, droits et preuve historique, se décomposent en vérifications séparées :

1. **Licence d’usage et stockage :** l’autorisation documentée couvre seulement la consultation et le téléchargement personnel non commercial. Le calcul de dérivés de recherche et leur stockage privé ne sont pas encore établis comme usages autorisés. Le caractère privé ne fournit pas à lui seul cette permission ; ni redistribution ni production ne sont autorisées. Vérifier les conditions applicables à ces deux usages avant d’ouvrir les valeurs, sans les déduire de l’autorisation personnelle d’acquisition.
2. **Heures officielles :** la revue conservée rapporte une méthodologie actuelle de diffusion intrajournalière VVIX9:31–16:15ET, version9.0 révisée en2026. Cela ne prouve ni les mêmes horaires en2016–2024, ni l’heure initiale de publication du CSV quotidien final. Établir séparément observation, diffusion, finalisation, publication du fichier et disponibilité conservatrice à minuit.
3. **Révisions :** le fichier actuel et son Last-Modified2026 ne donnent pas les valeurs initialement diffusées ou la chronologie de corrections. Rechercher la politique officielle et les avis applicables, versions remplacées et portée des changements de méthodologie. Aucun silence du catalogue, lag ou hash de téléchargement ne certifie l’absence de révision.
4. **Calendrier VVIX :** établir le calendrier officiel applicable à cet indice pour2016–2024, fermetures et séances abrégées comprises, ainsi que le sens de sa date quotidienne. Les jours ouvrés pandas, le calendrier fédéral et le calendrier Globex NQ ne sont pas des substituts. Les84absences par rapport aux lundi–vendredi rapportées dans l’inventaire ne sont pas84observations manquantes certifiées. Vérifier les jours et horaires avant de figer les jointures.
5. **Limite PIT globale :** le délai candidat `date_observation+2BDay à18hNY`, identique à la convention VXN/VIX existante, reste une hypothèse à examiner en revue de source, pas une disponibilité déjà prouvée ou un réglage à tester en plusieurs versions. Le CSV actuel ne fournit pas de reçus historiques. Il faut un contrat séparé et une décision documentaire explicite avant extraction ; date d’observation, calendrier conservateur et contrats CPI/Fed ne suffisent pas. Une lacune de preuve requise bloque toute l’expérience, sans masque rétrospectif des jours difficiles.

## Contraste minimal si ces obstacles sont levés

Deux colonnes seulement : disponibilité et `log(VVIX)` de la dernière observation admissible. Un seul indice, une seule transformation, aucun ratio, variation, pente, combinaison avec VIX9D/VIX3M, seuil de régime ou recherche de délai. Âge et qualité restent dans l’audit de source, pas dans les prédicteurs. Cette réduction explicite de l’ancienne proposition source non testée isole une seule valeur nouvelle.

Comparer original022 exact, dimensions vides, disponibilité seule avec valeur connue zéro, puis valeur réelle : quatre méthodes ×W1/W2, soit huit évaluations fixées avant valeurs et scores. Le contraste principal est valeurs moins disponibilité, W1 prioritaire ; publier aussi W2, ALL1551 et les intervalles appariés sans sélection de sous-groupes. Forêt, contexte deviations,504/min60, cadence mensuelle, Scott, grille, ticks et caps demeurent inchangés. Une cellule invalide ne devient ni zéro ni substitution par une observation plus ancienne valide.

Avant tout calcul : revue des droits et de la preuve historique, protocole de source gelé, contrôle des2065jointures de minuit, extraction/variables auditées, puis gel prédictif distinct. Après un résultat négatif : fermer cette hypothèse, sans VVIX en variation, fenêtre, ratio, âge explicatif, stage, autre indice ou réglage de noyau. Les validations répétées restent exploratoires ; NQ2025+ demeure fermé et aucune activation n’est autorisée.
