# Références précisées par l'utilisateur — 2026-11-24

L'utilisateur désigne les indicateurs du layout/modèle 🧊 comme références du projet,
et ses dépôts GitHub comme documentation. Cette désignation fait autorité sur le choix
des références ; les remarques antérieures d'identité non certifiée visent la fidélité
aux originaux historiques, pas le droit d'étudier ses copies actuelles.

Consultations distantes réelles :

- https://github.com/NQjohn/Kestrel/blob/main/README.md ; blob c191678a50188bdae76c8011a05fcb3a506f5255.
- https://github.com/NQjohn/josh_hod_lod/blob/main/README.md ; blob 24546f590921ee7cee50c73e32bf0c8c9267d378.
- https://github.com/NQjohn/indicators_TV/blob/main/KESTREL.md ; blob e3f0dd134240851aa23a6b0d1adfda93ded520fe.
- https://github.com/NQjohn/indicators_TV/blob/main/quant_vwap ; blob 00c9d1e9714456ea2cfe9ece42039bd227864834.
- https://github.com/NQjohn/indicators_TV/blob/main/interactive_lit_ob_micro_zone.pine ; blob 9b92f279828bc8b1dedae480094025af59b8e3d9.
- https://github.com/NQjohn/josh_gpt/blob/main/README.md : documentation de recherche POI/MTF, pas un original certifié.

Le fichier quant_vwap confirme le titre et les formules lus dans l'éditeur. Snapshot
privé sous data/raw, exclu de Git ; empreinte de blob ci-dessus. Licence non affichée.
Inventaire distant des noms et blobs : github_inventory.json, sans URL de téléchargement signée.

Après navigation explicite vers https://www.tradingview.com/chart/XnoIZcf0/ et
application du bouton template 🧊, état observé : NQ1! 1m ; quant vwap, Separator,
PD/PW H/L, IMP, Refiner!, 15s, 5s. Les alias n'affichent pas littéralement Kestrel,
Josh_HOD_LOD ou LIT Sniper. Refiner! affiche Runtime error. Ne pas prétendre que les
quatre instances ont été pleinement identifiées par leur simple nom de légende.
Le layout 🪜 initialement rencontré et le template 🧊 sont distingués dans cet audit.

LIT candidat trouvé sur GitHub : Interactive LIT OB Micro-Zone & Sniper Limit Refiner [v6].
Ancre choisie manuellement, 1..5 bougies OB (défaut2), extension60, profil20 tranches,
calcul sur barstate.islast et dessins ancrés au passé. Son request.security 1m retourne
des variables qui ne sont ensuite pas utilisées dans le profil : le profil effectif
utilise hlc3/volume de la chart. Il peut échantillonner plusieurs bougies postérieures
à l'OB choisi ; ces niveaux ne sont pas disponibles au temps de l'OB. Ancre rétrospective
et survivance des dessins rendent une ablation naïve non causale. Ce candidat ne sera
pas substitué silencieusement au LIT Sniper demandé. Aucun ordre ni stop de ce fichier
n'est importé dans le laboratoire ; seules les caractéristiques statistiques sont étudiées.

Prochaine étape : associer les alias du template à leurs scripts/versions exacts et
exporter leurs séries point-in-time ; utiliser les codes de référence désignés, avec
leurs limites explicites de disponibilité historique.
