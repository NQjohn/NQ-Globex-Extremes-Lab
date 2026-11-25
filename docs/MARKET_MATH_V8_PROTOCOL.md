# Protocole gelé — mathématiques et calendrier v8

25 novembre 2026, avant consultation des scores de ce lot.
Demande utilisateur : déviations, volatilité robuste/asymétrique, rythme horaire,
calendrier macro. Recherche de couverture HOD/LOD, aucune exécution.

## Population, métriques et contraintes conservées

Training 2017–2018 puis fenêtres glissantes des 504 dernières observations
certifiables déjà closes, validation 2019–2024 : **1551 séances par publication**.
Même disponibilité d'entrée que v7 ; aucune suppression de séance si variable
nouvelle absente. Manquants et cibles inconnues restent des échecs au score global.
Test NQ >=2025 fermé ; lecture uniquement des caches physiquement pré-2025.
W1=50 et W2=50×ancre/27000 points **totaux par zone**, ticks0,25 sans dépassement.
À minuit, apprendre les extensions au-delà du préfixe connu, puis reconstituer
les extrêmes de la séance complète. États réalisés attachés après prévision.

## Facteurs précisément définis

- σ20 : écart-type de20 rendements clôture / dernière clôture du même contrat.
  MAD20 : médiane des écarts absolus à la médiane ×1,4826022185.
  EWMA λ0,94, Parkinson20 : moyenne de log(H/L)²/(4log2).
- RV5m et semi-variances : rendements log de clôtures adjacentes **même contrat**,
  retour open→close de la barre en cas de rupture, jamais différence au rollover.
  RV1/5/20, semi-variances sur20 séances complètes et closes.
- GJR(1,1,1) à moyenne nulle, QMLE gaussienne, refit mensuel sur<=504 jours clos,
  minimum80. ω>0, α/γ/β>=0, α+γ/2+β<0,999. Échec explicite, pas de faux fit.
- HAR-RANGE : OLS régularisée1e-4, log range normalisé log(H/L) retardé1/5/22,
  fit sur le passé disponible, minimum80. Ce n'est pas le HAR-RV de Corsi exact.
- Diagnostic de queue α par pente de la fonction caractéristique empirique
  à fréquences0,25/0,5 après normalisationMAD, borné[0,5;2]. **Pas de fit MLE
  α-stable**, pas de variance théorique finie supposée pour α<2.
- VWAP hlc3 pondérévolume et SD prix session et semaine connue, même contrat.
  À18h : dernière séance close, **aucune ouverture18h issue d'une barre future**.
  Àminuit : seulement18h–00h fermé, pas la bougie00h.
- « Manipulation leg » devient une hypothèse reproductible : plus grand mouvement
  signé close→close60min contigu du parcours déjà connu ; projections opposées
  endpoint−k×mouvement, k=2/2,5/4. Ce sont des multiples de jambe, pas une preuve
  de manipulation et pas une convention propriétaire présumée identique.
- Horloge de variance NY : moyenne des profils5m des60 dernières séances closes,
  minimum20 ; variance restante sur le calendrier connu, ratios du préfixe,
  parts des barres débutant:00 et:30 et dernière heure. Pas de signal de l'heure
  future supposé connu. Hypothèse de fermeture/pause héritée du calendrier v2.
- Réflexion : 2Φ(−distance/σ_restante) comme diagnostic brownien sans drift/jumps.
  Loi t4 : mélange d'échelles d'un mouvement brownien, variance finie normalisée,
  modèle de comparaison, pas loi empirique tenue pour vraie.
- Jours de semaine, lundi, trois premiers/derniers jours **civils** du mois,
  semaine du3e vendredi trimestriel (proxy déterministe d'expiration standard,
  pas nouvelle certification du dernier jour négociable CME), jour cyclique.
- CPI/NFP/PPI : calendriers annuels OMB archivés2018/2020/2023/2024 seulement ;
  indicateurs de dates **annoncées**, pas réécriture par les réalisations finales.
  Disponibilité conservatrice au1erjanvier, sources et années dans la config.
  Années non couvertes : NaN et masque de connaissance, jamais0 fictif.
  FOMC : calendriers préannoncés Fed ; exclure réunions d'urgence imprévisibles.
  Les révisions contemporaines de calendrier non récupérées restent une limite.
  Aucune surprise macro ou valeur révisée exploitée.
- VIX/VXN déjà présents via v6 : facteur retardé, vintages historiques non
  certifiés, nouveau ratio VXN quotidien/RV20 ; aucun flux IV actuel importé.

## Expériences fixées avant les scores

Par publication, contrôler exactement le meilleur jeu v7 : path à18h,
liquidity àminuit, forêt128 arbres profondeur6 feuille20 graine271828.
Ajouter séparément vol_math / deviations / clock / calendar, puis tous ensemble.
Comparer aussi une normalisation empirique par EWMA (252 observations closes,
minimum60) et deux simulations de parcours brownien / mélange t4 normalisé
(512 chemins,288 incréments fixes, seed271828 ; varianceEWMA ouGJR disponible).
Les simulations ne sont **jamais des données réelles** : elles produisent des
prévisions qui sont exclusivement évaluées contre les vrais extrêmes certifiés.
Préfixe minuit intégré aux extrema simulés sans utiliser le futur réel.
Si échelle nouvelle absente, utiliser ATR uniquement comme fallback signalé.

9 variantes ×2 publications ×2 caps =36 résultats. Paramètres fixes ; pas
de recherche additionnelle après inspection dans ce même identifiant.
Comparer chaque candidat au contrôle apparié, IC bootstrap circulaire
blocs10×2000, puis annuel/régime et état réalisé de minuit. Aucune correction
magique du biais de sélection : validation déjà consultée, essais multiples
exploratoires ; le meilleur score n'est pas une preuve de gain ni de80%.
Toute adaptation ultérieure exige un nouvel identifiant et ses échecs conservés.
