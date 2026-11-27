# N14 — somme des captures marginales, décision seule

Clarification John : utile de progresser sur HOD et/ou LOD, sans confondre cela
avec50% conjoint. N13 conservé sans re-sélection. Une nouvelle règle choisit
la paire qui maximise P(HdanszoneH)+P(LdanszoneL) sous H>=L et contraintes
physiques. C'est le nombre attendu de côtés capturés (0..2), PAS la probabilité
d'au moinsun, qui est somme−intersection. Aucune indépendance supposée.

Déduplication : rootjoint_product_bins multiplie des marginales pour fabriquer
une loi ; N14 ne fait PAS ce produit. Root043 optimise intersection, N13 aussi ;
N01/N02/N07/N10 modes conjoints. Rechercher le registre actuel ; ne pas
revendiquer nouveauté générale. La règle précise somme sous ordre, sur les mêmes
scénarios Q01 et tolérance40, n'a pas été identifiée dans ces antécédents.

Réutiliser EXACTEMENT cas Q01, prévisions HGB brutes, résidus réellement
préquentiels et252 derniers résidus. Reconstruire/rejouer Q01 sans nouveau fit
ni nouvelle source/feature.18h et00h indépendants, une paire fixe chacun ; ne
pas choisir un horaire par jour. Tous labels/sourceends<publication, append des
labels seulement après prévisions des deux horaires. Warmup/inconnu/fallback
et fréquence identiques au contrôle, aucune séance retirée.

Pour points appariés H/L physiques Q01, candidats de centres de chaque côté
issus des bornes d'inclusion±20 arrondies .25, comme maximum_rectangle ; ajouter
les bornes physiques Hpréfixe/Lpréfixe quand elles existent, puis filtrer Hcentre
>=Hpréfixe et Lcentre<=Lpréfixe. À18h aucun préfixe inventé. Calculer exactement
les masses marginales sur tous ces candidats. Pour chaque H croissant, prendre
le meilleur L<=H via maximum cumulatif. Maximiser somme ; égalités lexicographiques
plus petit H puis plus petit L. Pas de déplacement arbitraire de modes croisés.
Même largeur40/ticks.25 ; support/prévisions brutes et paires identiques Q01.
Un test brute force doit confirmer optimum/ties/ordre/bornes.

Deux nouvelles évaluations de la même règle (2horaires) : cumul40 après38,
pas une nouvelle estimation de densité. Comparateur Q01 exact. Sélection par
horaire sur SOMME des captures H+L de TOUTES775 séances2021–2023, priorité Q01
si égalité. Geler avant2024 réutilisé. Pas de choix H/L séparés ni assemblage
après2024. La règle peut perdre du joint : rapporter le compromis explicitement,
conserver un candidat marginal seulement en le nommant correctement.

Rapporter conjoint, H/L, au moinsun et aucun, fréquences, erreurs signées/absolues
avec effectifs/manquants ; première occurrence future/past/contacts distincts.
Contrastes appariés de chaque métrique et somme H+L ; IC blocs4semaines2000seed26011,
sans correction adaptativité. Somme de masses internes non calibrée ; C01 non
appliquée. Tests avant scores : optimum contre grille brute, modes croisés,
bords physiques, ticks et repli ; replay exact de toutes paires Q01, chrono
des résidus et poison courant/futur. Archive paires/donneurs/poids/sourceends.
Aucun réglage après scores, Kestrel/GC/R2/caps intacts, test final2025+fermé.
