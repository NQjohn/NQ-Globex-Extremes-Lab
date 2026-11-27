# I09 — horaires causaux par côté, objectif réellement futur

Proposition avant tout score. I08 gagne 54 joints complets mais perd deux joints futurs ; 49 de ses 74 joints sont mixtes. I07 montre aussi que 09:25 simultané limite la double anticipation. Hypothèse : apprendre des horaires séparés sur des séances closes, puis récompenser explicitement les deux premières occurrences futures, évite de favoriser les extrêmes déjà formés. Ce n'est ni une garantie de signal ni une solution démontrée.

## Horaires communs aux deux politiques

Au premier open Globex de chaque mois, utiliser les 252 dernières séances à cible connue, clôturées strictement avant cet open (minimum 120), depuis les métadonnées I02 disponibles dès 2017. Pour chaque côté, prendre le quantile 25 % inférieur (`method=lower`) du délai première occurrence 5m moins ouverture ; offset = max(60, floor(quantile/60)*60−60) secondes. Une seule convention, aucun choix de quantile ou d'heure sur les scores. Geler ces deux offsets pour le mois. Pour chaque séance, l'émission du côté tombe à la dernière fin de minute active du calendrier au plus tard à min(open+offset, clôture−30 minutes). Pas de slot admissible : abstention.

Les anciens snapshots conservent les horaires qui auraient été connus à LEUR mois ; aucun recalcul rétrospectif avec les horaires du mois courant. Historique 5m pour apprendre les horloges, cache minute existant depuis 2020 pour les snapshots : aucune extraction avant 2020. Les premières occurrences ne sont jamais une entrée du jour courant.

## Un contraste d'objectif, deux politiques

Chaque côté utilise seulement son préfixe minute disponible à son émission, contrat sélectionné et D20 de séances closes. Même validation de préfixe qu'I07, sans contrainte de proximité au prix. Le H émis ne peut dépendre de la disponibilité future du snapshot L, et réciproquement. Un signal au maximum par côté, horodaté et immuable ; au plus deux par séance.

Pool mensuel commun : 252 dernières séances connues closes, minimum 120, avec les deux snapshots historiques disponibles. Extensions EH=Hfinal−Hpréfixe à l'heure H et EL=Lpréfixe à l'heure L−Lfinal, normalisées par leur D20. Conserver les zéros. Paramètres non négatifs, tolérance par donneur 20/D20, même solveur modal N13 et même départage lexicographique H puis L.

**C** maximise le nombre de rectangles admissibles contenant les deux prix complets. **F** maximise le même nombre, mais un donneur ne rapporte une unité que si ses DEUX premières occurrences minute certifiées sont strictement après leurs émissions respectives. Passé ou horloge minute non certifiée : récompense zéro, sans renormaliser le dénominateur commun. La vérité future sert uniquement au label d'une séance déjà close. Aucun donneur éligible F ou pool insuffisant : repli commun annoncé vers les records observés, indépendamment pour chaque côté disponible.

Projection du côté courant : H=Hpréfixe+D20*aH, L=Lpréfixe−D20*aL ; validation finie/positive avant arrondi au tick 0,25, zones ±20. Si une projection du côté est invalide, les deux politiques copient le record connu pour CE côté. Aucun test sur le snapshot ultérieur pour réécrire une émission antérieure. Deux politiques seulement, pas de nouvelle architecture ni banque de résidus. Pas de probabilité calibrée revendiquée.

## Évaluation et abandon

2020 échauffement, 2021–2023 toutes les 775 séances au dénominateur ; inconnues/absences échouent. Comparaison principale F−C à mêmes horaires/donneurs : joint strict minute. Porte intermédiaire : gain ≥3 points et borne basse de l'IC95 apparié >0. Sinon fermer sans 2026 ni réglage. Rapporter joint de prix complet (objectif de mission inchangé), H/L, union, deux horloges, passé/mixte/futur, fréquences, replis, erreurs, distance à l'émission et délais. Une porte de 3 points n'est pas la cible de 50 % conjoint. Ancien I08 est un repère à autre horaire, pas le contrôle permettant d'attribuer l'effet de la perte.

Antécédents : I08 fournit le solveur et le contraste moyenne/modal ; N13 la géométrie continue ; N15 utilisait une extension future de scénarios comme proxy marginal, ici le label est la première occurrence historique réelle et le payoff conjoint ; I06 apprenait la continuation d'une capture complète monotone. Aucune nouveauté universelle revendiquée. La modification d'horaires est commune à C/F : ce lot n'isole pas à lui seul sa valeur contre 09:25.

Tests avant gel/fit : clocks uniquement labels clos et quantile déterministe ; end==cutoff exclu ; ancien snapshot non réécrit ; poison après chaque émission laissant son payload intact ; absence d'un côté ne supprimant pas l'autre ; récompense zéro hors futur avec dénominateur original ; ticks/largeur/départage et max deux signaux. Audit compact après calcul. Aucun prix 2026 à ce stade, aucune production ni publication GitHub.
