# S02 : retest en temps volume contre temps régulier

Avant tout score S02. Données NQZ2026 minute nouvellement exportées, seul noyau ordinaire du2au25nov2026 (18dates). Thanksgiving26 et27partiel non admissibles faute de calendrier produit résolu ; pas de retrait lié aux résultats. Cinq premières séances complètes (2–6nov) servent uniquement aux normalisateurs ; évaluation13séances du9au25nov, trois semaines dont une partielle. Taille trop faible pour valider une fiabilité élevée : premier test de réfutation uniquement, aucune preuve prospective/indépendante revendiquée.

À l'ouverture de chaque séance, D5 = médiane des ranges des cinq séances précédentes complètes du MÊME contrat, et Q = médiane de leurs volumes totaux /100 ; leurs closes doivent précéder l'ouverture. Aucun total courant. Prix/volume d'une minute connus seulement à sa fin, hypothèse de disponibilité et non reçu historique. Un trou/incohérence rompt le préfixe, aucune interpolation ou reprise. Arrêt des émissions clôture−30min.

Deux horloges et une même machine : **T** étape toutes les14minutes actives closes (ceil1380/100) ; **V** étape dès que le volume cumulé depuis le dernier franchissement atteint Q. Sur dépassement, garder le résidu moduloQ ; une minute ne fournit AU PLUS qu'une étape, jamais des prix intraminute inventés. Les horloges et leurs fréquences effectives sont rapportées, pas supposées identiques.

Pour H, symétriquement L :
1. À une étape, si close à≤10points du H observé, armer une référence A=Hobservé.
2. Si une minute suivante observe H>A+10, invalider l'état ; L inverse. Le nouvel état peut être armé à une prochaine étape, jamais rétroactivement.
3. À une étape postérieure, close≤A−0,05D5 confirme un repli ; mémoriser l'état «repli confirmé». La simple mèche ne suffit pas.
4. À une AUTRE étape encore postérieure, close revient dans[A−10,A+10] sans dépassement invalidant : publier H au **close courant**. Pour L, repli=close≥A+0,05D5, retour dans[A−10,A+10]. Aucun choix de jambe par sa vérité finale. Ne pas enchaîner deux transitions dans une même étape.

Maximum un H et un L par Globex, deux total ; premier signal qualifiant immuable. Un côté déjà émis ne se réarme pas. Avant émission, états et traces ne lisent jamais la cible du jour ; toutes les minutes affectent records/invalidation, seules les étapes affectent armement/repli/retest. Pas de proximité de prix d'une mèche ancienne à la place du prix émis.

Tolérances FIXES pour ce test : signal±10, zone±20, ticks0,25. Pas d'échelle variable supplémentaire ; l'autorisation d'étudier une proportion n'impose pas de la changer à chaque lot. Même mesure temporelle que S01 : première minute strictement future, détection dans les cinq minutes, confirmation ultérieure. Rapporter aussi avance/retard, distance courante, erreurspoints/ticks/bps/D5, H/L/union/joint sur TOUTESles13dates, signaux corrects et émissions/semaine, semaines vides, précision et faux signaux. Compter séparément les étapes/états avant cap et les vraies publications.

Abandon préannoncé : fermer V si précision ponctuelle<60 %, ou moins de3événements ponctuels corrects (un/semaine), ou précision ne dépassant pas celle deT ; zéro signal = précision indéfinie et échec. Si ces conditions sont toutes franchies, seulement candidat exploratoire à élargir sur une période gelée, jamais fiabilité confirmée sur trois semaines. IC descriptifs Wilson, pas intervalle étroit fabriqué par bootstrap sur trois blocs. Aucun réglage Q/100,14min,repli5 %,tolérance ou warmup après lecture. Deuxpolitiques, zérofit.

Tests avant gel : clockvolume conserve résidu mais n'invente pas plusieurs étapes par minute, symétrieH/L, transition ultérieure stricte, invalidationparbarreentrel'étape, pasderéécritureaprèsémission, poisonfutur, trous, normalisationclose. Même source et géométrie pourT/V. Le résultat doit revenir au prix réel d'émission et être conservé même nul. R2/alertes/capsproductionintacts, pas de trade ni push.
