# Diagnostic préenregistré : survie d'une barrière autour du prix courant

27 novembre 2026, branche parallèle demandée par John. Ce texte précède tout score de cette expérience. Données déjà réutilisées : NQ minute 2025 pour l'initialisation puis 155 séances2janvier–6août2026 ; cinq cibles inconnues restent en échec. Aucun nouvel accès, pas de données agresseurs et aucune écriture dans Kestrel. Sources privées anciennes lues seulement.

## Mécanisme et antécédents

Pour un prix publié C égal au close disponible, si le record observé H est ≤C+10, capturer le HOD à±10 équivaut exactement à ce que le maximum du SEGMENT FUTUR reste≤C+10. Même logique L avec minimum≥C−10. Cette identité permet de distinguer faux retournement et extrême sans annoncer une ancienne mèche200pointsderrière.

Tester une information précise : **la dispersion minute récente peut redimensionner l'enveloppe du segment restant**, au-delà de sa seule heure. I05 avait neuf résumés dont D20 mais pas cette distribution de maxima restants par horaire/volatilité locale. I07 régressait des extensions en log à09:25 ; I08/N15 optimisaient d'autres pertes/supports. Root v8 Brownien/t4 et N12 ponts sont des antécédents de loi du trajet : aucune nouveauté universelle revendiquée. Ici pas de loi Brownienne postulée, pas de support d'anciens prix, pas de H1/H4 ou de volume imposé. Le contraste est une mise à l'échelle causale d'EXCURSIONS futures historiques, pas un nouveau classifieur/perte S01/S02.

## Un contraste borné

À chaque close minute jusqu'à clôture−30min, si le prix courant est à≤10points du record du côté et que les61derniers closes sont disponibles et adjacents, le côté est candidat. sigma = sqrt(moyenne des60delta_close²), en points par incrément d'une minute (pas une vitesse points/minute), plancher0,25. Ni transition à travers pause ni saut de contrat. Un trou de préfixe casse la séance sans reprise.

Banque :60dernières séances à vérité connue, grille minute complète, déjà closes avant ouverture courante. Chaque donneur utilise SON propre sigma calculé à SA publication, jamais un normalisateur réestimé sur l'avenir. Correspondance de requête : même nombre de minutes actives restant au calendrier et même heure NY de clôture ; minimum40donneurs par requête. Les demi-séances sans support suffisant restent sans score, pas retirées.

Donneur à la fin de sa minute i : U=max(0,max(high des barres STRICTEMENT suivantes)−close_i), D=max(0,close_i−min(low suivantes)). Ces labels ne deviennent accessibles qu'après clôture du donneur.

**T, témoin temps seul** : score fraction des U_d≤10 (ou D_d≤10). **V, volatilité locale** : score fraction des U_d/sigma_d≤10/sigma_courant (ou D symétrique). Mêmes donneurs et calendrier ; seule mise à l'échelle varie. Ce sont des fréquences empiriques hors temps, pas probabilités live certifiées. Seuil unique0,80 préfixé, pas de grille ni seuil abaissé après score. Premier franchissement par côté, maxunH/unL, deux total, prix courant au tick0,25, immuables. Abstention permise, pas de remplacement.

Tolérances fixes : signal±10, zone±20 secondaire, pas de proportion additionnelle dans ce lot. Captures de zones ne sauvent pas le score ponctuel.

## Diagnostic et décision

Toutes les occasions proches des records sont comptées, y compris faux retournements et jours sans signal. Décomposition préfixée18–00/00–08/08–12/12–17NY : prévalence de vrais prix finaux, scoresT/V, erreurs ; aucune tranche gagnante sélectionnée. Brier/logloss à poids total1parjour/côté sur les mêmes occasions scorables, et séparation de la reconnaissance future/passée. Ce tableau est diagnostic, jamais une sélection oracle d'événements.

Politiques : précision des signaux avec IC95Wilson descriptif et contrastes parsemaines, vrais/faux, corrects/semaine sur les32semaines (bornes partielles conservées), toutes155séances H/L/union/joint et abstentions. Timing minute : first_bar_start>émission strict ; frontière égale séparée ; 0–5min aprèsbarstart proche ; au-delà tardif. Distance du centre au prix courant doit être0, avance/retard et tempsjusqu'àclôture explicites.

Ne qualifier exploitable que si précision ponctuelle V a borneWilson95 basse>0,50 ET au moinsunboncôtéparsemaine enmoyenne ; cela reste exploratoire sans période indépendante. Sinon pas de promotion ni réglage ultérieur dans cette famille. Un Brier meilleur seul n'est pas un indicateur utile. Zéro signal : précision indéfinie, information insuffisante. L'absence de gain ne prouve pas une impossibilité générale.

Tests avant calcul : identitébarrière/capture, suffixe excluant la barre d'émission, sigma sanstrou, donneurclos uniquement, poisonfutur conservant lesémissions, cap2 et prixcourant. Enregistrer les hashes code/protocole/sources avant score. Données et journaux privés sous data/databento ; seuls agrégats et métadonnées publiables dans ce namespace. Parent coordonne commits/push.
