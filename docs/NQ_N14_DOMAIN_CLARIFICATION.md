# N14 — domaine exact et départage, avant code gelé et scores

Précision du pilote reçue pendant les tests synthétiques, avant tout prepare :
les DEUX axes emploient l'UNION des bornes d'inclusion arrondies des DEUX côtés
et des bornes physiques connues. Cela inclut les points H=L au départ d'un
plateau de L qui peuvent être intérieurs àun plateau H. Puis filtrage physique
et maximum cumulatif L<=H, égalités lexicographiques H puis L minimaux.
Test obligatoire contre grille complète de ticks indépendante sur petits cas,
dont plateaux croisés ; pas seulement contre les candidats du même helper.

Q01 reste reproduit àl'identique : son solveur conjoint a les candidats de
chaque axe séparés, puis clamp préfixe APRÈS optimisation. N14 impose les bornes
physiques AVANT optimisation et utilise l'union pour son départage exact sous
ordre. Scénarios/prévisions brutes/banque restent exactement identiques, mais
domaines candidats/départage/traitement physique ne doivent pas être déclarés
identiques au contrôle. Le contraste mesure cette règle de décision précise,
avec objectif somme et ces gardes, pas un effet abstrait de seulobjectif àtoutes
implémentations égales. Aucun troisième modèle/ablation ajouté après scores.

Ces précisions sont gelées dans un amendement séparé ; protocole initial et
aucune archive historique modifiés. Les premiers tests synthétiques ne sont
pas des expériences de prévision NQ ; compteur40 préannoncé inchangé.
