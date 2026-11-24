# Inspection réelle du layout 🧊 et des dépôts — 24 novembre 2026

Le layout XnoIZcf0 a été inspecté dans le navigateur intégré, puis le modèle 🧊
appliqué. Les paramètres ont été ouverts depuis les légendes et fermés avec
Cancel ; aucun script n'a été ajouté, modifié ou publié. Le graphique utilise
NQ1! 1m, ETH, B-ADJ. Ces prix courants n'ont pas été exportés ni utilisés dans
les modèles ; l'historique de prix du test final du laboratoire reste fermé.

| Famille demandée | Référence réellement disponible | Traitement de recherche |
|---|---|---|
| Quant VWAP | quant vwap / Session Levels + VWAP Sweeps | Moments et sweeps confirmés sur 1m ; état antérieur à 18h, préfixe connu à minuit |
| Kestrel | 15s et 5s dans le layout ; C8/C9 dans GitHub, rebuild principal documenté | Événements natifs clôturés ; facteurs GK/YZ/HAR ; pas de VXN inventé |
| Josh HOD/LOD | Deux copies dans My scripts ; Josh_actif V36 dans le dépôt | Cœur 5m confirmé EX/EQ/delayed, sans apparitions provisoires ni confirmation antidatée |
| LIT Sniper | OB refiner / Refiner! v8, ancre manuelle ; erreur runtime visible | Référence manuelle non backtestable faute de journal d'ancres ; challenger auto distinct |

Autres objets du layout : Separator, PD/PW H/L, IMP. IMP utilise une approximation
du fixing par clôture de la bougie 16h–17h NY, unité 729, niveaux 10/24/36.
Il ne constitue ni un settlement officiel certifié, ni une identité alternative de Josh.

Kestrel 15s : structure 240, ATR28, attente4, rejet0,4ATR, réarmement2ATR,
4 clôtures, nouvelle région4ATR. Kestrel 5s : structure720, ATR84, attente12,
12 clôtures, autres seuils identiques. L'option de n'afficher que dix signaux
ne supprime pas les détections historiques : l'analyse conserve les événements,
au lieu de compter les dix seuls dessins survivants.

Quant : VWAP et ±2SD, sweeps actifs ; ±1/3SD, VWAP précédent et zones de volume
désactivés dans l'UI. Les sommes de volume internes restent calculables. Les
sorties d'une bougie encore ouverte ne sont jamais utilisées aux cutoffs.

Refiner! : ancre 23 novembre 2026 à15h55, deux bougies, extension60,
statistiques affichées. Code accessible de124 lignes lu via sélection/copie
de l'éditeur, v8 (UI : Yesterday,16:01). Le profil utilise HLC3/volume du graphique,
pas les variables 1m demandées mais inutilisées. Sa valeur peut dépendre de
barres postérieures à l'ancre. Il ne s'agit pas d'un signal causal au temps de l'OB.

Les scripts GitHub ont été réellement récupérés via le connecteur, les arbres et
blobs sont consignés dans reference_sources_v4.json. Le README Kestrel avertit
que les versions sont des reconstructions ; les annonces de parité héritées des
commentaires ne sont pas des mesures de ce laboratoire. Les résultats d'autres
projets, notamment en R ou en réaction de prix, ne sont pas des couvertures HOD/LOD.

La reconstruction native du laboratoire utilise de vrais contrats non ajustés et
remet les états à zéro au roll. Elle n'est donc pas certifiée identique à B-ADJ.
La sélection des contrats et le dénominateur demeurent ceux de l'audit précédent.
Les limites sont conservées dans les manifests, les fiches et chaque rapport.

Sources :
- https://www.tradingview.com/chart/XnoIZcf0/
- https://github.com/NQjohn/indicators_TV
- https://github.com/NQjohn/Kestrel
- https://github.com/NQjohn/josh_hod_lod
- https://www.tradingview.com/pine-script-docs/concepts/repainting/
