# S01 — premier essai de signaux rares après stagnation de record

Version nouvelle mission du 27 novembre, avant tout score S01. Hypothèse modeste : après un déplacement vers un nouveau record, une progression très faible malgré du volume inhabituel peut distinguer certains vrais extrêmes des faux retournements. OHLCV ne permet pas d'appeler cela flux acheteur/vendeur, footprint ou absorption prouvée.

## Données et normalisations

155 mêmes séances NQ outright du 2 janvier au 6 août 2026, calendrier/contrat minute I04, vérité finale Q01 inchangée ; 5 inconnues en échec. Volume normalisé par heure NY : médiane des médianes minute de cette heure sur les 20 dernières séances closes admissibles, minimum 10, exactement les normalisateurs I05 archivés. D20 = médiane des 20 ranges connus clos, dates de source disponibles strictement avant ouverture. Aucun volume courant final, aucune qualité finale courante comme filtre. Pas de nouvelles minutes extraites. Novembre MNQ incomplet exclu de ce test NQ et non fusionné.

## Une règle, un contrôle

Parcourir les minutes réellement closes en ordre ; casser définitivement le préfixe après premier trou/invalidité. Émission au plus tard clôture−30 minutes. Aucune interpolation de pause : les 26 closes nécessaires doivent être adjacents à 60 secondes.

Pour le H (symétrique L) à la minute i :

- D20 fini positif, au moins 25 transitions closes ; dernier record H strictement nouveau dans les cinq dernières minutes. Égaler un record ne réinitialise pas son temps.
- Le dernier nouveau record était disponible il y a au moins deux minutes et au plus quatre minutes ; donc aucune confirmation attribuée à l'heure de la mèche.
- Déplacement des closes entre i−25 et i−5 vers H au moins 0,10 D20 (L : signe inversé).
- Progression du record pendant les cinq dernières barres entre 0 et 0,02 D20 : Hcourant−Hobservé à i−5 ; symétrique bas.
- Close courant à distance au plus 10 points du record observé. Il s'agit d'une condition de CET essai, pas d'une limite universelle de prévision.

**G** publie au PREMIER candidat satisfaisant cette géométrie pour chaque côté. **V** publie au PREMIER candidat satisfaisant la même géométrie ET somme des volumes des cinq barres / somme de leurs médianes horaires connues ≥3. Aucun volume manquant remplacé par zéro ; V attend si normalisation absente. G et V sont des politiques autonomes, pas des événements choisis après clôture. Condition V modifie le timing/fréquence ; le contraste n'isole pas une causalité économique du volume.

Centre = **close courant disponible à l'émission**, au tick 0,25 ; jamais prix d'une mèche ancienne. Max un H et un L, deux total, immuables. Pas de remplacement après échec. Chaque candidat avant cap est journalisé pour dénombrer aussi les faux retournements, mais seuls les premiers signaux comptent dans la politique.

## Tolérances, gelées avant score

Primaire : signal ponctuel ±10 points, soit 20 total. Secondaire : zone ±20 (40 total), même centre et mêmes émissions, sans transformer une réussite large en réussite ponctuelle.

Comparaison de proportion EXPÉRIMENTALE : Dref = médiane des D20 archivés pour les séances 2020, finies positives, calculée sans labels 2026. S(t)=D20(t)/Dref ; demi-largeurs 10*S et 20*S arrondies au tick supérieur. Écriture explicite valorisation/vol : P(t)/20000 × [(D20(t)/P(t))/(Dref/20000)] = D20(t)/Dref. L'effet de prix est déjà contenu dans la volatilité en points ; on ne remultiplie pas D20 par P. 20000 est seulement une unité de référence algébrique, pas une estimation de cours. Toute largeur réalisée est archivée ; variante exploratoire autorisée, **aucun changement de cap production**. Les résultats proportionnels ne peuvent sauver le critère primaire fixe.

## Mesures, arrêt et prospective

Rapporter pour G/V : nombre de signaux, précision ponctuelle et zones, faux signaux (inconnues incluses en échec), captures correctes et émissions par semaine sur TOUTES les semaines du calendrier étudié, semaines/jours sans signal, H/L/union/joint toutes séances, erreurs avec n en points/ticks/bps/D20, émissions/délais/distances. Un événement correct = côté correctement annoncé, pas forcément une journée distincte.

Anticipation stricte si première minute finale commence APRÈS émission. Détection proche : première minute commence au plus cinq minutes AVANT émission, frontière d'émission incluse ; confirmation tardive : délai supérieur à cinq minutes. Sans grille minute certifiée, statut temporel inconnu, pas succès strict. Conserver aussi l'horloge 5m commune pour continuité et son ambiguïté. Ni timing proche ni contact futur ne vaut capture du vrai prix final.

Un seul test sans fit, deux politiques G/V ; aucun balayage de volume, durée, distance, échelle ou seuil après scores. Porte exploratoire : précision ponctuelle V ≥60 %, au moins un événement ponctuel correct par semaine en moyenne (porte intermédiaire inférieure au souhait 2–3), et avantage de précision sur G dont IC95 bootstrap par semaines entièrement rééchantillonnées a borne basse >0. Sinon fermer cette règle sans retuning ; fréquences ou succès de zones ne remplacent pas cette porte. Si G/V émettent zéro, précision indéfinie et porte échouée. Jan–août reste développement réutilisé ; aucune preuve indépendante n'est revendiquée, même si la porte passe.

Bootstrap fixé : 2000 tirages de semaines entières avec remise, graine 271127, percentiles 2,5/97,5. Une réplication sans signal pour une politique n'a pas de différence de précision définie ; rapporter le nombre de réplications définies. Moins de 100 définies : IC indisponible et porte échouée. Il ne s'agit pas de chercher un seuil de confiance par événement.

Préparer une collecte future uniquement avec contrat NQ identifié, timestamps événement/fin de barre ET received_at réels, calendrier produit et état signal conservé. Réception tardive = pas de publication antidatée ; journaux append-only. Aucun adaptateur live raccordé à ce stade. Un futur lot réellement non vu devra être défini avant d'en lire les résultats.

Tests indispensables avant gel : symétrie, cap/immutabilité, signal au close et non mèche, poison de la suite laissant les anciens signaux identiques, trous/pauses, normalisateurs indisponibles, volume estimé jamais delta, tolérances totales et formule d'échelle sans double comptage. Gel code/protocole/inputs avant score, audit compact après. Pas de trades, pas de push.
